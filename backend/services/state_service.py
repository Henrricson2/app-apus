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
META_KEYS = {'ownerId', 'ownerName', 'createdAt', 'updatedAt'}   # los asigna el servidor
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
BUDGET_COLUMNS = ('code', 'name', 'type', 'location', 'date', 'status', 'admin', 'contingency', 'profit', 'tax')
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


def _read_activities(connection, state):
    for activity in connection.execute('SELECT * FROM activities ORDER BY code').fetchall():
        target = 'lines' if activity['code'].startswith('LIN-') else 'substations'
        item = {key: activity[key] for key in ('id', *ACTIVITY_COLUMNS)}
        item['resources'] = []
        for resource in connection.execute('SELECT quantity, performance, resource_id, resource_type FROM apu_items WHERE activity_id = ? ORDER BY id', (activity['id'],)):
            entry = {'type': resource['resource_type'], 'id': resource['resource_id'], 'qty': resource['quantity']}
            entry['applyPerformance'] = resource['resource_type'] in PERFORMANCE_RESOURCE_TYPES
            entry['performance'] = (resource['performance'] or 1) if entry['applyPerformance'] else None
            item['resources'].append(entry)
        state[target].append(item)


# --- Escritura: cálculo de cambios ---------------------------------------------------

def save_state(actor, base, state):
    """Aplica los cambios de `state` respecto de `base`, autorizados para `actor`."""
    if not isinstance(state, dict):
        raise ValidationError('Estado inválido.')
    operations = _collect_operations(base if isinstance(base, dict) else {}, state)
    adjustments = {}
    if not operations:
        return {'ok': True, 'adjustments': adjustments}
    try:
        with connect() as connection:
            connection.execute('BEGIN IMMEDIATE')
            for operation in operations:
                _apply(connection, actor, operation, adjustments)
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


def _apply(connection, actor, operation, adjustments):
    if operation.section in RESOURCE_TYPES:
        _apply_resource(connection, actor, operation)
    elif operation.section in ACTIVITY_SECTIONS:
        _apply_activity(connection, actor, operation)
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


def _apply_resource(connection, actor, operation):
    resource_type, item_id = operation.section, operation.id
    table = RESOURCE_TABLES[resource_type]
    current = connection.execute(f'SELECT * FROM {table} WHERE id = ?', (item_id,)).fetchone()

    if operation.kind == 'delete':
        _require(actor, 'catalog:write', 'los catálogos')
        if current:
            connection.execute(f'DELETE FROM {table} WHERE id = ?', (item_id,))
            connection.execute('DELETE FROM apu_items WHERE resource_type = ? AND resource_id = ?', (resource_type, item_id))
        return

    columns, extra = _resource_values(resource_type, operation.item)
    if current is None:
        if operation.kind == 'update':
            raise ConflictError('El registro ya no existe. Recarga la página.')
        _require(actor, 'catalog:write', 'los catálogos')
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
    if changed:
        connection.execute(f'UPDATE {table} SET {", ".join(f"{column} = ?" for column in changed)} WHERE id = ?', (*changed.values(), item_id))
    if changed_extra:
        stored = json.loads(current['extra_json'] or '{}')
        for key, value in changed_extra.items():
            if value is _REMOVED:
                stored.pop(key, None)
            else:
                stored[key] = value
        connection.execute(f'UPDATE {table} SET extra_json = ? WHERE id = ?', (json.dumps(stored, ensure_ascii=False), item_id))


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


def _apply_activity(connection, actor, operation):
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
    if not changed and not lines_changed:
        return
    connection.execute(f'UPDATE budgets SET {", ".join(f"{column} = ?" for column in (*changed, "updated_at", "updated_by"))} WHERE id = ?',
                       (*changed.values(), stamp, actor['id'], item_id))
    if lines_changed:
        _replace_budget_lines(connection, item_id, lines)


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
