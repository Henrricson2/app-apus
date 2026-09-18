import json

from ..catalogs import RESOURCE_TABLES, RESOURCE_TYPES
from ..database import connect
from .resource_service import resource_exists

PERFORMANCE_RESOURCE_TYPES = {'labor', 'equipment', 'transport'}


def replace_state(payload):
    """Persiste un estado completo de manera transaccional."""
    with connect() as connection:
        connection.execute('DELETE FROM budget_items')
        connection.execute('DELETE FROM budgets')
        connection.execute('DELETE FROM apu_items')
        connection.execute('DELETE FROM activities')
        for table in RESOURCE_TABLES.values():
            connection.execute(f'DELETE FROM {table}')

        for resource_type in RESOURCE_TYPES:
            for item in payload.get(resource_type, []):
                _insert_resource(connection, resource_type, item)
        for kind in ('substations', 'lines'):
            for activity in payload.get(kind, []):
                _insert_activity(connection, activity)
        for budget in payload.get('budgets', []):
            _insert_budget(connection, budget)


def _insert_resource(connection, resource_type, item):
    table = RESOURCE_TABLES[resource_type]
    unit = 'jornal' if resource_type == 'labor' else 'viaje' if resource_type == 'transport' else item.get('unit', 'und')
    known = {'id', 'code', 'name', 'category', 'unit', 'price', 'rate', 'spec', 'brand', 'supplier', 'region', 'capacity', 'mode', 'route', 'status', 'updated'}
    price = item.get('price') if item.get('price') is not None else item.get('rate', 0)
    values = {'id': item['id'], 'code': item['code'], 'name': item['name'], 'category': item.get('category', ''),
              'unit': unit, 'price': price, 'status': item.get('status', 'Activo'), 'updated': item.get('updated', ''),
              'extra_json': json.dumps({key: value for key, value in item.items() if key not in known}, ensure_ascii=False)}
    if resource_type == 'materials':
        values.update(technical_specification=item.get('spec'), brand=item.get('brand'), supplier=item.get('supplier'), region=item.get('region'))
        columns = ('id', 'code', 'name', 'category', 'unit', 'technical_specification', 'brand', 'price', 'supplier', 'region', 'status', 'updated', 'extra_json')
    elif resource_type == 'transport':
        values.update(capacity=item.get('capacity'), route=item.get('route'))
        columns = ('id', 'code', 'name', 'category', 'unit', 'price', 'capacity', 'route', 'status', 'updated', 'extra_json')
    else:
        columns = ('id', 'code', 'name', 'category', 'unit', 'price', 'status', 'updated', 'extra_json')
    connection.execute(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join('?' for _ in columns)})", tuple(values[column] for column in columns))


def _insert_activity(connection, activity):
    connection.execute('''INSERT INTO activities (id, code, name, category, unit, family, version, status, updated)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', (activity['id'], activity['code'], activity['name'], activity.get('category', ''),
        activity.get('unit', 'und'), activity.get('family', ''), activity.get('version', 1), activity.get('status', 'Borrador'), activity.get('updated', '')))
    for item in activity.get('resources', []):
        resource_type = item.get('type')
        if not resource_exists(connection, resource_type, item['id']):
            continue
        performance = item.get('performance') if resource_type in PERFORMANCE_RESOURCE_TYPES else None
        if performance is None and resource_type in PERFORMANCE_RESOURCE_TYPES:
            performance = 1
        connection.execute('''INSERT INTO apu_items(activity_id, resource_type, resource_id, quantity, performance)
            VALUES (?, ?, ?, ?, ?)''', (activity['id'], resource_type, item['id'], item.get('qty', 0), performance))


def _insert_budget(connection, budget):
    connection.execute('''INSERT INTO budgets (id, code, name, type, location, date, status, admin, contingency, profit, tax)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', (budget['id'], budget['code'], budget['name'], budget.get('type', ''),
        budget.get('location', ''), budget.get('date', ''), budget.get('status', 'Borrador'), budget.get('admin', 0),
        budget.get('contingency', 0), budget.get('profit', 0), budget.get('tax', 0)))
    for item in budget.get('lines', []):
        connection.execute('''INSERT INTO budget_items(budget_id, activity_id, activity_kind, quantity)
            VALUES (?, ?, ?, ?)''', (budget['id'], item['activityId'], item['kind'], item.get('qty', 0)))


def read_state():
    result = {key: [] for key in (*RESOURCE_TYPES, 'substations', 'lines', 'budgets')}
    resource_queries = {
        'materials': '''SELECT id, code, name, category, unit, price, technical_specification AS spec, brand, supplier, region, NULL AS capacity, NULL AS mode, NULL AS route, status, updated, extra_json FROM materials ORDER BY code''',
        'labor': '''SELECT id, code, name, category, unit, price, NULL AS spec, NULL AS brand, NULL AS supplier, NULL AS region, NULL AS capacity, NULL AS mode, NULL AS route, status, updated, extra_json FROM labor ORDER BY code''',
        'equipment': '''SELECT id, code, name, category, unit, price, NULL AS spec, NULL AS brand, NULL AS supplier, NULL AS region, NULL AS capacity, NULL AS mode, NULL AS route, status, updated, extra_json FROM equipment_tools ORDER BY code''',
        'transport': '''SELECT id, code, name, category, unit, price, NULL AS spec, NULL AS brand, NULL AS supplier, NULL AS region, capacity, NULL AS mode, route, status, updated, extra_json FROM transport ORDER BY code''',
    }
    with connect() as connection:
        for resource_type, query in resource_queries.items():
            for row in connection.execute(query).fetchall():
                item = {key: row[key] for key in ('id', 'code', 'name', 'category', 'unit', 'price', 'spec', 'brand', 'supplier', 'region', 'capacity', 'mode', 'route', 'status', 'updated') if row[key] is not None}
                item.update(json.loads(row['extra_json'] or '{}'))
                result[resource_type].append(item)
        for activity in connection.execute('SELECT * FROM activities ORDER BY code').fetchall():
            target = 'lines' if activity['code'].startswith('LIN-') else 'substations'
            item = {key: activity[key] for key in ('id', 'code', 'name', 'category', 'unit', 'family', 'version', 'status', 'updated')}
            item['resources'] = []
            for resource in connection.execute('SELECT quantity, performance, resource_id, resource_type FROM apu_items WHERE activity_id = ? ORDER BY id', (activity['id'],)).fetchall():
                entry = {'type': resource['resource_type'], 'id': resource['resource_id'], 'qty': resource['quantity']}
                entry['applyPerformance'] = resource['resource_type'] in PERFORMANCE_RESOURCE_TYPES
                entry['performance'] = resource['performance'] or 1 if entry['applyPerformance'] else None
                item['resources'].append(entry)
            result[target].append(item)
        for budget in connection.execute('SELECT * FROM budgets ORDER BY code').fetchall():
            item = {key: budget[key] for key in ('id', 'code', 'name', 'type', 'location', 'date', 'status', 'admin', 'contingency', 'profit', 'tax')}
            item['lines'] = [dict(row) for row in connection.execute('SELECT activity_kind AS kind, activity_id AS activityId, quantity AS qty FROM budget_items WHERE budget_id = ? ORDER BY id', (budget['id'],)).fetchall()]
            result['budgets'].append(item)
    return result
