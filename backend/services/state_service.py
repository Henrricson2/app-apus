"""Lectura y persistencia del estado de la aplicación, filtrados por permisos.

Lectura
    read_state(actor) devuelve solo lo que el rol puede ver: catálogos, APU y los
    presupuestos permitidos (todos o solo los propios).

Escritura
    El cliente envía `base` (el estado que recibió del servidor) y `state` (el estado
    tras sus cambios). El servidor calcula qué cambió realmente, autoriza CADA cambio
    con los permisos del usuario autenticado y lo aplica en una sola transacción.
    Así un usuario nunca puede tocar lo que no ve ni lo que su rol no permite,
    aunque manipule la petición, y dos usuarios que editan a la vez no se pisan.
"""
import json
import math
import re
import sqlite3
from collections import namedtuple
from datetime import datetime

from ..auth.permissions import can
from ..catalogs import RESOURCE_TABLES, RESOURCE_TYPES
from ..database import connect, now_iso
from ..errors import ConflictError, ForbiddenError, ValidationError
from . import budget_service
from .resource_service import resource_exists

PERFORMANCE_RESOURCE_TYPES = {'labor', 'equipment', 'transport'}
ACTIVITY_SECTIONS = ('substations', 'lines')
SECTIONS = (*RESOURCE_TYPES, *ACTIVITY_SECTIONS, 'budgets')
META_KEYS = {'ownerId', 'ownerName', 'createdAt', 'updatedAt', 'priceSnapshot'}   # los asigna el servidor
# En estos estados el presupuesto queda congelado: conserva la foto de precios tomada al
# entrar en ellos y solo se puede cambiar su estado (o su marca de plantilla).
FROZEN_STATUSES = {'Aprobado', 'Enviado', 'Cerrado'}
FROZEN_EDITABLE = {'status', 'is_template'}
PRICE_ONLY_FIELDS = {'price', 'updated', 'status'}
PRICE_ONLY_STATUSES = {'Activo', 'Revisar precio'}
_REMOVED = object()

Operation = namedtuple('Operation', 'kind section id base item')


# --- Definición de columnas ------------------------------------------------------

BASE_COLUMNS = ('code', 'name', 'category', 'unit', 'price', 'status', 'updated')
EXTRA_COLUMNS = {
    'materials': ('technical_specification', 'brand', 'supplier', 'region'),
    'labor': (),
    'equipment': (),
    'transport': ('capacity', 'route'),
}
CLIENT_ALIASES = {'technical_specification': 'spec'}
FIXED_UNITS = {'labor': 'jornal', 'transport': 'viaje'}
ACTIVITY_COLUMNS = ('code', 'name', 'category', 'unit', 'family', 'version', 'status', 'updated')
BUDGET_COLUMNS = ('code', 'name', 'type', 'location', 'date', 'status', 'admin', 'contingency', 'profit', 'tax', 'is_template')
BUDGET_NUMBERS = ('admin', 'contingency', 'profit', 'tax')


def _resource_columns(resource_type):
    return BASE_COLUMNS + EXTRA_COLUMNS[resource_type]


def _client_keys(resource_type):
    return {'id', 'price', 'rate'} | {CLIENT_ALIASES.get(column, column) for column in _resource_columns(resource_type)}


# --- Lectura --------------------------------------------------------------------------

def read_state(actor):
    state = {section: [] for section in SECTIONS}
    with connect() as connection:
        if can(actor, 'catalog:read'):
            for resource_type in RESOURCE_TYPES:
                state[resource_type] = _read_resources(connection, resource_type)
        if can(actor, 'apu:read'):
            _read_activities(connection, state)
        state['budgets'] = budget_service.list_budgets(connection, actor)
    return state


def _read_resources(connection, resource_type):
    table, columns = RESOURCE_TABLES[resource_type], _resource_columns(resource_type)
    items = []
    for row in connection.execute(f'SELECT id, {", ".join(columns)}, extra_json FROM {table} ORDER BY code'):
        item = {'id': row['id']}
        for column in columns:
            if row[column] is not None:
                item[CLIENT_ALIASES.get(column, column)] = row[column]
        if resource_type != 'materials':
            item['rate'] = item.pop('price')      # convención del cliente: tarifa = "rate"
        item.update(json.loads(row['extra_json'] or '{}'))
        items.append(item)
    return items


def _activity_item(connection, activity):
    item = {key: activity[key] for key in ('id', *ACTIVITY_COLUMNS)}
    item['resources'] = []
    for resource in connection.execute('SELECT quantity, performance, resource_id, resource_type FROM apu_items WHERE activity_id = ? ORDER BY id', (activity['id'],)):
        entry = {'type': resource['resource_type'], 'id': resource['resource_id'], 'qty': resource['quantity']}
        entry['applyPerformance'] = resource['resource_type'] in PERFORMANCE_RESOURCE_TYPES
        entry['performance'] = (resource['performance'] or 1) if entry['applyPerformance'] else None
        item['resources'].append(entry)
    return item


def _read_activities(connection, state):
    for activity in connection.execute('SELECT * FROM activities ORDER BY code').fetchall():
        target = 'lines' if activity['code'].startswith('LIN-') else 'substations'
        state[target].append(_activity_item(connection, activity))


# --- Foto de precios (presupuestos congelados) -------------------------------------------

def build_price_snapshot(connection, budget_id):
    """APU y recursos que usa el presupuesto, con sus precios de este momento."""
    snapshot = {'takenAt': now_iso(), **{section: [] for section in (*RESOURCE_TYPES, *ACTIVITY_SECTIONS)}}
    wanted = {resource_type: set() for resource_type in RESOURCE_TYPES}
    for line in connection.execute('SELECT DISTINCT activity_id, activity_kind FROM budget_items WHERE budget_id = ?', (budget_id,)).fetchall():
        activity = connection.execute('SELECT * FROM activities WHERE id = ?', (line['activity_id'],)).fetchone()
        if activity is None or line['activity_kind'] not in ACTIVITY_SECTIONS:
            continue
        item = _activity_item(connection, activity)
        snapshot[line['activity_kind']].append(item)
        for resource in item['resources']:
            if resource['type'] in wanted:
                wanted[resource['type']].add(resource['id'])
    for resource_type, ids in wanted.items():
        if ids:
            snapshot[resource_type] = [item for item in _read_resources(connection, resource_type) if item['id'] in ids]
    return snapshot


def _store_price_snapshot(connection, budget_id):
    snapshot = build_price_snapshot(connection, budget_id)
    connection.execute('UPDATE budgets SET price_snapshot_json = ? WHERE id = ?', (json.dumps(snapshot, ensure_ascii=False), budget_id))


def snapshot_frozen_budgets(connection):
    """Congela con los precios actuales los presupuestos aprobados que aún no tienen foto (migración)."""
    placeholders = ', '.join('?' * len(FROZEN_STATUSES))
    for row in connection.execute(f'SELECT id FROM budgets WHERE price_snapshot_json IS NULL AND status IN ({placeholders})', tuple(FROZEN_STATUSES)).fetchall():
        _store_price_snapshot(connection, row['id'])


def _stored_budget_lines(connection, budget_id):
    return sorted((row['activity_kind'], row['activity_id'], row['quantity'])
                  for row in connection.execute('SELECT activity_kind, activity_id, quantity FROM budget_items WHERE budget_id = ?', (budget_id,)))


# --- Escritura: cálculo de cambios ---------------------------------------------------

def save_state(actor, base, state):
    """Aplica los cambios de `state` respecto de `base`, autorizados para `actor`."""
    if not isinstance(state, dict):
        raise ValidationError('Estado inválido.')
    operations = _collect_operations(base if isinstance(base, dict) else {}, state)
    adjustments, indirect = {}, {}
    if not operations:
        return {'ok': True, 'adjustments': adjustments}
    try:
        with connect() as connection:
            connection.execute('BEGIN IMMEDIATE')
            for operation in operations:
                _apply(connection, actor, operation, adjustments, indirect)
            _flush_indirect_history(connection, actor, indirect)
    except sqlite3.IntegrityError as error:
        if 'UNIQUE' in str(error):
            raise ConflictError('Ya existe un registro con ese código. Recarga la página e inténtalo de nuevo.') from None
        raise ValidationError('Los datos enviados no son válidos.') from None
    return {'ok': True, 'adjustments': adjustments}


def _index(items):
    if items is None:
        return {}
    if not isinstance(items, list):
        raise ValidationError('Estado inválido.')
    indexed = {}
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get('id'), str) or not item['id']:
            raise ValidationError('Cada registro debe tener un identificador.')
        indexed[item['id']] = item
    return indexed


def _fingerprint(item):
    return json.dumps({key: value for key, value in item.items() if key not in META_KEYS}, sort_keys=True, default=str)


def _collect_operations(base, state):
    """Lista ordenada de operaciones: primero altas/cambios (catálogos → APU → presupuestos), luego bajas."""
    upserts, deletes = [], []
    for section in SECTIONS:
        before, after = _index(base.get(section)), _index(state.get(section))
        for item_id, item in after.items():
            if item_id not in before:
                upserts.append(Operation('create', section, item_id, None, item))
            elif _fingerprint(before[item_id]) != _fingerprint(item):
                upserts.append(Operation('update', section, item_id, before[item_id], item))
        for item_id, item in before.items():
            if item_id not in after:
                deletes.append(Operation('delete', section, item_id, item, None))
    return upserts + deletes[::-1]


# --- Escritura: aplicación con autorización -----------------------------------------

def _require(actor, permission, subject):
    if not can(actor, permission):
        raise ForbiddenError(f'No tienes permiso para modificar {subject}.')


def _apply(connection, actor, operation, adjustments, indirect):
    if operation.section in RESOURCE_TYPES:
        _apply_resource(connection, actor, operation, indirect)
    elif operation.section in ACTIVITY_SECTIONS:
        _apply_activity(connection, actor, operation, indirect)
    else:
        _apply_budget(connection, actor, operation, adjustments)


def _text(item, key, required=False):
    value = item.get(key)
    value = '' if value is None else str(value)
    if required and not value.strip():
        raise ValidationError(f'El campo "{key}" es obligatorio.')
    return value


def _optional_text(value):
    return None if value is None else str(value)


def _number(value, label):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f'El valor de {label} no es un número válido.') from None
    if math.isnan(number) or math.isinf(number) or number < 0:
        raise ValidationError(f'El valor de {label} debe ser un número mayor o igual a cero.')
    return number


# Catálogos ---------------------------------------------------------------------------

def _resource_values(resource_type, item):
    """Convierte un registro del cliente en ({columna: valor}, {extra}) sin perder atributos."""
    price_key, other_key = ('price', 'rate') if resource_type == 'materials' else ('rate', 'price')
    columns = {
        'code': _text(item, 'code', True), 'name': _text(item, 'name', True), 'category': _text(item, 'category'),
        'unit': FIXED_UNITS.get(resource_type) or _text(item, 'unit') or 'und',
        'price': _number(item.get(price_key, item.get(other_key, 0)), 'precio'),
        'status': _text(item, 'status') or 'Activo', 'updated': _text(item, 'updated'),
    }
    for column in EXTRA_COLUMNS[resource_type]:
        columns[column] = _optional_text(item.get(CLIENT_ALIASES.get(column, column)))
    known = _client_keys(resource_type)
    return columns, {key: value for key, value in item.items() if key not in known}


def _stored_resource_values(resource_type, row):
    columns = {column: row[column] for column in _resource_columns(resource_type)}
    return columns, json.loads(row['extra_json'] or '{}')


def _apply_resource(connection, actor, operation, indirect):
    resource_type, item_id = operation.section, operation.id
    table = RESOURCE_TABLES[resource_type]
    current = connection.execute(f'SELECT * FROM {table} WHERE id = ?', (item_id,)).fetchone()

    if operation.kind == 'delete':
        _require(actor, 'catalog:write', 'los catálogos')
        if current:
            _note_resource_change(connection, indirect, resource_type, current, [{'change': 'deleted'}])
            connection.execute(f'DELETE FROM {table} WHERE id = ?', (item_id,))
            connection.execute('DELETE FROM apu_items WHERE resource_type = ? AND resource_id = ?', (resource_type, item_id))
        return

    columns, extra = _resource_values(resource_type, operation.item)
    if current is None:
        if operation.kind == 'update':
            raise ConflictError('El registro ya no existe. Recarga la página.')
        _require(actor, 'catalog:write', 'los catálogos')
        _ensure_unique_code(connection, resource_type, columns['code'], item_id)
        names = ', '.join(('id', *columns, 'extra_json'))
        connection.execute(f'INSERT INTO {table} ({names}) VALUES ({", ".join("?" * (len(columns) + 2))})',
                           (item_id, *columns.values(), json.dumps(extra, ensure_ascii=False)))
        return

    # Actualización campo a campo: solo se aplica lo que este usuario realmente cambió.
    if operation.kind == 'update':
        reference_columns, reference_extra = _resource_values(resource_type, operation.base)
    else:                       # alta repetida de un registro existente: se compara contra la base de datos
        reference_columns, reference_extra = _stored_resource_values(resource_type, current)
    changed = {column: value for column, value in columns.items() if reference_columns.get(column) != value}
    changed_extra = {key: extra.get(key, _REMOVED) for key in {*extra, *reference_extra} if extra.get(key, _REMOVED) != reference_extra.get(key, _REMOVED)}
    if not changed and not changed_extra:
        return
    _authorize_resource_update(actor, changed, changed_extra, current)
    if 'code' in changed:
        _ensure_unique_code(connection, resource_type, changed['code'], item_id)
    if changed:
        connection.execute(f'UPDATE {table} SET {", ".join(f"{column} = ?" for column in changed)} WHERE id = ?', (*changed.values(), item_id))
        field_changes = [{'change': 'field', 'field': column, 'from': current[column], 'to': value}
                         for column, value in changed.items() if column in TRACKED_RESOURCE_FIELDS and current[column] != value]
        if field_changes:
            _note_resource_change(connection, indirect, resource_type, current, field_changes)
    if changed_extra:
        stored = json.loads(current['extra_json'] or '{}')
        for key, value in changed_extra.items():
            if value is _REMOVED:
                stored.pop(key, None)
            else:
                stored[key] = value
        connection.execute(f'UPDATE {table} SET extra_json = ? WHERE id = ?', (json.dumps(stored, ensure_ascii=False), item_id))


def _ensure_unique_code(connection, resource_type, code, item_id):
    """El código es único por catálogo, sin distinguir mayúsculas ni espacios al inicio/final."""
    table = RESOURCE_TABLES[resource_type]
    clean = str(code).strip()
    if not clean:
        raise ValidationError('El código es obligatorio.')
    duplicate = connection.execute(f'SELECT code, name FROM {table} WHERE lower(trim(code)) = lower(?) AND id <> ?', (clean, item_id)).fetchone()
    if duplicate:
        raise ConflictError(f'El código "{clean}" ya existe en {RESOURCE_TYPES[resource_type]} ({duplicate["name"]}). No se guardó ningún cambio.')


def _authorize_resource_update(actor, changed, changed_extra, current):
    if can(actor, 'catalog:write'):
        return
    if can(actor, 'catalog:price:write') and not changed_extra and set(changed) <= PRICE_ONLY_FIELDS:
        new_status = changed.get('status')
        if new_status is not None and (new_status not in PRICE_ONLY_STATUSES or current['status'] not in PRICE_ONLY_STATUSES):
            raise ForbiddenError('Solo puedes marcar un recurso como "Activo" o "Revisar precio".')
        return
    if can(actor, 'catalog:price:write'):
        raise ForbiddenError('Solo puedes actualizar precios y tarifas.')
    raise ForbiddenError('No tienes permiso para modificar los catálogos.')


# APU ------------------------------------------------------------------------------------

def _activity_values(item):
    columns = {'code': _text(item, 'code', True), 'name': _text(item, 'name', True), 'category': _text(item, 'category'),
               'unit': _text(item, 'unit') or 'und', 'family': _text(item, 'family'),
               'status': _text(item, 'status') or 'Borrador', 'updated': _text(item, 'updated')}
    try:
        columns['version'] = max(1, int(item.get('version') or 1))
    except (TypeError, ValueError):
        raise ValidationError('La versión del APU no es válida.') from None
    resources = item.get('resources', [])
    if not isinstance(resources, list):
        raise ValidationError('Los recursos del APU no son válidos.')
    entries = []
    for resource in resources:
        if not isinstance(resource, dict) or not isinstance(resource.get('id'), str):
            raise ValidationError('Recurso de APU inválido.')
        resource_type = resource.get('type')
        performance = None
        if resource_type in PERFORMANCE_RESOURCE_TYPES:
            performance = _number(resource.get('performance') or 1, 'rendimiento')
            if performance <= 0:
                raise ValidationError('El rendimiento debe ser mayor que cero.')
        entries.append((resource_type, resource['id'], _number(resource.get('qty', 0), 'cantidad'), performance))
    return columns, entries


def _apply_activity(connection, actor, operation, indirect):
    item_id = operation.id
    current = connection.execute('SELECT * FROM activities WHERE id = ?', (item_id,)).fetchone()
    _require(actor, 'apu:write', 'los APU')

    if operation.kind == 'delete':
        if current:
            if connection.execute('SELECT 1 FROM budget_items WHERE activity_id = ? LIMIT 1', (item_id,)).fetchone():
                raise ConflictError('No se puede eliminar un APU que está en uso en algún presupuesto.')
            connection.execute('DELETE FROM activities WHERE id = ?', (item_id,))
        return

    columns, entries = _activity_values(operation.item)
    if current is None:
        if operation.kind == 'update':
            raise ConflictError('El APU ya no existe. Recarga la página.')
        names = ', '.join(('id', *columns))
        connection.execute(f'INSERT INTO activities ({names}) VALUES ({", ".join("?" * (len(columns) + 1))})', (item_id, *columns.values()))
        _replace_apu_items(connection, item_id, entries)
        return

    if operation.kind == 'update':
        reference_columns, reference_entries = _activity_values(operation.base)
    else:
        reference_columns = {column: current[column] for column in columns}
        reference_entries = None
    changed = {column: value for column, value in columns.items() if reference_columns.get(column) != value}
    _note_activity_change(connection, indirect, current, changed, entries if reference_entries is None or reference_entries != entries else None)
    if changed:
        connection.execute(f'UPDATE activities SET {", ".join(f"{column} = ?" for column in changed)} WHERE id = ?', (*changed.values(), item_id))
    if reference_entries is None or reference_entries != entries:
        _replace_apu_items(connection, item_id, entries)


def _replace_apu_items(connection, activity_id, entries):
    connection.execute('DELETE FROM apu_items WHERE activity_id = ?', (activity_id,))
    seen = set()
    for resource_type, resource_id, quantity, performance in entries:
        if (resource_type, resource_id) in seen or not resource_exists(connection, resource_type, resource_id):
            continue
        seen.add((resource_type, resource_id))
        connection.execute('INSERT INTO apu_items(activity_id, resource_type, resource_id, quantity, performance) VALUES (?, ?, ?, ?, ?)',
                           (activity_id, resource_type, resource_id, quantity, performance))


# Presupuestos -------------------------------------------------------------------------------

def _budget_values(item):
    columns = {'code': _text(item, 'code', True), 'name': _text(item, 'name', True), 'type': _text(item, 'type'),
               'location': _text(item, 'location'), 'date': _text(item, 'date'), 'status': _text(item, 'status') or 'Borrador'}
    for key in BUDGET_NUMBERS:
        columns[key] = _number(item.get(key, 0), key)
    columns['is_template'] = 1 if item.get('isTemplate') is True else 0
    lines = {}
    if not isinstance(item.get('lines', []), list):
        raise ValidationError('Las líneas del presupuesto no son válidas.')
    for line in item.get('lines', []):
        if not isinstance(line, dict) or line.get('kind') not in ACTIVITY_SECTIONS or not isinstance(line.get('activityId'), str):
            raise ValidationError('Línea de presupuesto inválida.')
        lines[(line['kind'], line['activityId'])] = _number(line.get('qty', 0), 'cantidad')
    return columns, sorted((kind, activity_id, qty) for (kind, activity_id), qty in lines.items())


def _apply_budget(connection, actor, operation, adjustments):
    item_id = operation.id
    current = connection.execute('SELECT * FROM budgets WHERE id = ?', (item_id,)).fetchone()

    if operation.kind == 'delete':
        if current:
            budget_service.authorize(actor, current['created_by'], 'delete')
            connection.execute('DELETE FROM budgets WHERE id = ?', (item_id,))
        return

    columns, lines = _budget_values(operation.item)
    stamp = now_iso()
    if current is None:
        if operation.kind == 'update':
            raise ConflictError('El presupuesto ya no existe. Recarga la página.')
        _require(actor, 'budgets:create', 'los presupuestos')
        owner_id = _creation_owner(connection, actor, operation.item)
        columns['code'] = _unique_budget_code(connection, columns['code'], item_id, adjustments)
        names = ', '.join(('id', *columns, 'created_by', 'created_at', 'updated_at', 'updated_by'))
        connection.execute(f'INSERT INTO budgets ({names}) VALUES ({", ".join("?" * (len(columns) + 5))})',
                           (item_id, *columns.values(), owner_id, stamp, stamp, actor['id']))
        _replace_budget_lines(connection, item_id, lines)
        changes = [{'type': 'created', 'code': columns['code'], 'name': columns['name'], 'status': columns['status'],
                    'lines': len(lines), 'isTemplate': bool(columns['is_template'])}]
        if columns['status'] in FROZEN_STATUSES:
            _store_price_snapshot(connection, item_id)
            changes.append({'type': 'prices', 'change': 'frozen'})
        _record_history(connection, actor, item_id, 'create', changes, stamp)
        return

    budget_service.authorize(actor, current['created_by'], 'update')
    if operation.kind == 'update':
        reference_columns, reference_lines = _budget_values(operation.base)
    else:
        reference_columns = {column: current[column] for column in columns}
        reference_lines = None
    # El código es la llave visible del presupuesto: no se modifica al editar.
    changed = {column: value for column, value in columns.items() if column != 'code' and reference_columns.get(column) != value}
    lines_changed = reference_lines is None or reference_lines != lines
    was_frozen, frozen_now = current['status'] in FROZEN_STATUSES, columns['status'] in FROZEN_STATUSES
    if was_frozen and frozen_now:
        if lines_changed and lines == _stored_budget_lines(connection, item_id):
            lines_changed = False
        if lines_changed or any(column not in FROZEN_EDITABLE for column in changed):
            raise ConflictError(f'El presupuesto está en estado "{current["status"]}" y sus precios están congelados. '
                                'Cámbialo a Borrador, Preliminar o En revision para modificarlo.')
    if not changed and not lines_changed:
        return
    changes = _field_changes(current, changed)
    if lines_changed:
        changes += _line_changes(connection, _stored_budget_lines(connection, item_id), lines)
    connection.execute(f'UPDATE budgets SET {", ".join(f"{column} = ?" for column in (*changed, "updated_at", "updated_by"))} WHERE id = ?',
                       (*changed.values(), stamp, actor['id'], item_id))
    if lines_changed:
        _replace_budget_lines(connection, item_id, lines)
    if not frozen_now:
        connection.execute('UPDATE budgets SET price_snapshot_json = NULL WHERE id = ?', (item_id,))
        if current['price_snapshot_json'] is not None:
            changes.append({'type': 'prices', 'change': 'unfrozen'})
    elif not was_frozen or current['price_snapshot_json'] is None:
        _store_price_snapshot(connection, item_id)
        changes.append({'type': 'prices', 'change': 'frozen'})
    if changes:
        _record_history(connection, actor, item_id, 'update', changes, stamp)


# Historial de cambios ------------------------------------------------------------------------

# Cambios de catálogo que se anotan en los presupuestos que usan el recurso.
TRACKED_RESOURCE_FIELDS = ('price', 'name', 'unit', 'status')
TRACKED_ACTIVITY_FIELDS = ('name', 'unit', 'status')


def _affected_budgets(connection, activity_ids):
    """Presupuestos NO congelados que usan alguno de esos APU (a los congelados no les afectan los cambios)."""
    activity_ids = list(activity_ids)
    if not activity_ids:
        return []
    marks = ', '.join('?' * len(activity_ids))
    frozen = ', '.join('?' * len(FROZEN_STATUSES))
    return [row['id'] for row in connection.execute(
        f'''SELECT DISTINCT b.id FROM budgets b JOIN budget_items bi ON bi.budget_id = b.id
            WHERE bi.activity_id IN ({marks}) AND b.status NOT IN ({frozen})''', (*activity_ids, *FROZEN_STATUSES))]


def _note_resource_change(connection, indirect, resource_type, current, field_changes):
    activities = connection.execute('''SELECT a.id, a.code, a.name FROM apu_items ai JOIN activities a ON a.id = ai.activity_id
                                       WHERE ai.resource_type = ? AND ai.resource_id = ? ORDER BY a.code''', (resource_type, current['id'])).fetchall()
    used_by = {row['id']: row['code'] for row in activities}
    for budget_id in _affected_budgets(connection, used_by):
        apus = [code for activity_id, code in used_by.items() if connection.execute(
            'SELECT 1 FROM budget_items WHERE budget_id = ? AND activity_id = ?', (budget_id, activity_id)).fetchone()]
        for change in field_changes:
            indirect.setdefault(budget_id, []).append({'type': 'catalog', 'resourceType': resource_type, 'resourceId': current['id'],
                                                       'code': current['code'], 'name': current['name'], 'unit': current['unit'], 'apus': apus, **change})


def _resource_label(connection, resource_type, resource_id):
    if resource_type not in RESOURCE_TABLES:
        return {'code': '', 'name': resource_id, 'unit': ''}
    row = connection.execute(f'SELECT code, name, unit FROM {RESOURCE_TABLES[resource_type]} WHERE id = ?', (resource_id,)).fetchone()
    return {'code': row['code'], 'name': row['name'], 'unit': row['unit']} if row else {'code': '', 'name': 'Recurso eliminado', 'unit': ''}


def _note_activity_change(connection, indirect, current, changed, new_entries):
    budgets = _affected_budgets(connection, [current['id']])
    if not budgets:
        return
    base = {'type': 'apu', 'activityId': current['id'], 'code': current['code'], 'name': current['name']}
    changes = [{**base, 'change': 'field', 'field': column, 'from': current[column], 'to': value}
               for column, value in changed.items() if column in TRACKED_ACTIVITY_FIELDS and current[column] != value]
    if new_entries is not None:
        old = {(row['resource_type'], row['resource_id']): (row['quantity'], row['performance']) for row in connection.execute(
            'SELECT resource_type, resource_id, quantity, performance FROM apu_items WHERE activity_id = ?', (current['id'],))}
        new = {(resource_type, resource_id): (quantity, performance) for resource_type, resource_id, quantity, performance in new_entries
               if resource_exists(connection, resource_type, resource_id)}
        for key in sorted({*old, *new}):
            before, after = old.get(key), new.get(key)
            if before == after:
                continue
            change = 'resource-added' if before is None else 'resource-removed' if after is None else 'resource-quantity'
            changes.append({**base, 'change': change, 'resourceType': key[0], 'resource': _resource_label(connection, *key),
                            'from': before[0] if before else None, 'to': after[0] if after else None,
                            'performanceFrom': before[1] if before else None, 'performanceTo': after[1] if after else None})
    for budget_id in budgets:
        indirect.setdefault(budget_id, []).extend(changes)


def _flush_indirect_history(connection, actor, indirect):
    stamp = now_iso()
    for budget_id, changes in indirect.items():
        if changes and connection.execute('SELECT 1 FROM budgets WHERE id = ?', (budget_id,)).fetchone():
            _record_history(connection, actor, budget_id, 'update', changes, stamp)

def _record_history(connection, actor, budget_id, action, changes, stamp):
    connection.execute('INSERT INTO budget_history(budget_id, changed_at, user_id, user_name, action, changes_json) VALUES (?, ?, ?, ?, ?, ?)',
                       (budget_id, stamp, actor['id'], actor.get('name') or '', action, json.dumps(changes, ensure_ascii=False)))


def _field_changes(current, changed):
    """Cambios de campos frente a lo guardado en la base (no frente a lo que vio el cliente)."""
    changes = []
    for column, value in changed.items():
        before = current[column]
        if column == 'is_template':
            before, value = bool(before), bool(value)
        if before != value:
            changes.append({'type': 'field', 'field': 'isTemplate' if column == 'is_template' else column, 'from': before, 'to': value})
    return changes


def _line_changes(connection, old_lines, new_lines):
    """APU agregados, quitados o con otra cantidad."""
    before = {(kind, activity_id): qty for kind, activity_id, qty in old_lines}
    after = {(kind, activity_id): qty for kind, activity_id, qty in new_lines}
    changes = []
    for key in sorted({*before, *after}):
        old, new = before.get(key), after.get(key)
        if old == new:
            continue
        change = 'added' if old is None else 'removed' if new is None else 'quantity'
        activity = connection.execute('SELECT code, name, unit FROM activities WHERE id = ?', (key[1],)).fetchone()
        changes.append({'type': 'line', 'change': change, 'kind': key[0], 'activityId': key[1],
                        'code': activity['code'] if activity else '', 'name': activity['name'] if activity else 'APU eliminado',
                        'unit': activity['unit'] if activity else '', 'from': old, 'to': new})
    return changes


def _creation_owner(connection, actor, item):
    """Propietario de un presupuesto nuevo: quien lo crea. Solo un administrador puede indicar otro (restauraciones)."""
    requested = item.get('ownerId')
    if requested and requested != actor['id'] and can(actor, 'budgets:update:any'):
        if connection.execute('SELECT 1 FROM users WHERE id = ? AND active = 1', (requested,)).fetchone():
            return requested
    return actor['id']


def _replace_budget_lines(connection, budget_id, lines):
    connection.execute('DELETE FROM budget_items WHERE budget_id = ?', (budget_id,))
    for kind, activity_id, quantity in lines:
        if not connection.execute('SELECT 1 FROM activities WHERE id = ?', (activity_id,)).fetchone():
            raise ValidationError('El presupuesto usa un APU que no existe. Recarga la página.')
        connection.execute('INSERT INTO budget_items(budget_id, activity_id, activity_kind, quantity) VALUES (?, ?, ?, ?)',
                           (budget_id, activity_id, kind, quantity))


def _unique_budget_code(connection, code, budget_id, adjustments):
    """Si el código ya lo usa otro presupuesto (p. ej. de otro usuario), asigna el siguiente libre."""
    if not connection.execute('SELECT 1 FROM budgets WHERE code = ? AND id <> ?', (code, budget_id)).fetchone():
        return code
    match = re.match(r'^(.*?)(\d+)$', code)
    prefix, width = (match.group(1), len(match.group(2))) if match else (f'PP-{datetime.now().year}-', 3)
    highest = 0
    for row in connection.execute('SELECT code FROM budgets WHERE substr(code, 1, ?) = ?', (len(prefix), prefix)):
        suffix = row['code'][len(prefix):]
        if suffix.isdigit():
            highest = max(highest, int(suffix))
    new_code = f'{prefix}{highest + 1:0{width}d}'
    adjustments.setdefault('budgets', {})[budget_id] = new_code
    return new_code
