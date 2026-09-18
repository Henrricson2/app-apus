import json
import os
import sqlite3
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
APP_ROOT = os.path.join(ROOT, 'app')
DB_PATH = os.path.join(ROOT, 'presupuesto_henrricson.db')
SCHEMA_PATH = os.path.join(ROOT, 'database_schema.sql')

RESOURCE_TYPES = {
    'materials': 'Materiales',
    'labor': 'Mano de obra',
    'equipment': 'Equipos y herramientas',
    'transport': 'Transporte',
}
DEFAULT_UNITS = {
    'materials': [('und', 'Unidad'), ('m', 'Metro'), ('m2', 'Metro cuadrado'), ('m3', 'Metro cubico'), ('kg', 'Kilogramo'), ('lote', 'Lote')],
    'labor': [('jornal', 'Jornal')],
    'equipment': [('hora', 'Hora'), ('dia', 'Dia')],
    'transport': [('viaje', 'Viaje')],
}


def connect():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys = ON')
    return connection


def init_db():
    with connect() as connection:
        connection.executescript(open(SCHEMA_PATH, encoding='utf-8').read())
        for code, label in RESOURCE_TYPES.items():
            connection.execute('INSERT OR IGNORE INTO resource_types(code, label) VALUES (?, ?)', (code, label))
            for unit, unit_label in DEFAULT_UNITS[code]:
                connection.execute('INSERT OR IGNORE INTO units(resource_type, code, label) VALUES (?, ?, ?)', (code, unit, unit_label))


def unit_id(connection, resource_type, code):
    row = connection.execute('SELECT id FROM units WHERE resource_type = ? AND code = ?', (resource_type, code)).fetchone()
    if row:
        return row['id']
    connection.execute('INSERT INTO units(resource_type, code, label) VALUES (?, ?, ?)', (resource_type, code, code))
    return connection.execute('SELECT last_insert_rowid()').fetchone()[0]


def replace_state(payload):
    with connect() as connection:
        connection.execute('DELETE FROM budget_items')
        connection.execute('DELETE FROM budgets')
        connection.execute('DELETE FROM apu_items')
        connection.execute('DELETE FROM activities')
        connection.execute('DELETE FROM resources')

        for resource_type in RESOURCE_TYPES:
            for item in payload.get(resource_type, []):
                unit = 'jornal' if resource_type == 'labor' else 'viaje' if resource_type == 'transport' else item.get('unit', 'und')
                resource_unit_id = unit_id(connection, resource_type, unit)
                known = {'id', 'code', 'name', 'category', 'unit', 'price', 'rate', 'spec', 'brand', 'supplier', 'region', 'capacity', 'mode', 'route', 'status', 'updated'}
                extra = {key: value for key, value in item.items() if key not in known}
                connection.execute('''INSERT INTO resources
                    (id, resource_type, code, name, category, unit_id, price, rate, spec, brand, supplier, region, capacity, mode, route, status, updated, extra_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', (
                    item['id'], resource_type, item['code'], item['name'], item.get('category', ''), resource_unit_id,
                    item.get('price'), item.get('rate'), item.get('spec'), item.get('brand'), item.get('supplier'),
                    item.get('region'), item.get('capacity'), item.get('mode'), item.get('route'), item.get('status', 'Activo'),
                    item.get('updated', ''), json.dumps(extra, ensure_ascii=False)
                ))

        for kind in ('substations', 'lines'):
            for activity in payload.get(kind, []):
                connection.execute('''INSERT INTO activities
                    (id, code, name, category, unit, family, version, status, updated)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', (
                    activity['id'], activity['code'], activity['name'], activity.get('category', ''), activity.get('unit', 'und'),
                    activity.get('family', ''), activity.get('version', 1), activity.get('status', 'Borrador'), activity.get('updated', '')
                ))
                for item in activity.get('resources', []):
                    resource = connection.execute('SELECT resource_type FROM resources WHERE id = ?', (item['id'],)).fetchone()
                    if not resource:
                        continue
                    performance = item.get('performance') if resource['resource_type'] in ('labor', 'equipment', 'transport') else None
                    if performance is None and resource['resource_type'] in ('labor', 'equipment', 'transport'):
                        performance = 1
                    connection.execute('''INSERT INTO apu_items(activity_id, resource_id, quantity, performance)
                        VALUES (?, ?, ?, ?)''', (activity['id'], item['id'], item.get('qty', 0), performance))

        for budget in payload.get('budgets', []):
            connection.execute('''INSERT INTO budgets
                (id, code, name, type, location, date, status, admin, contingency, profit, tax)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', (
                budget['id'], budget['code'], budget['name'], budget.get('type', ''), budget.get('location', ''),
                budget.get('date', ''), budget.get('status', 'Borrador'), budget.get('admin', 0), budget.get('contingency', 0),
                budget.get('profit', 0), budget.get('tax', 0)
            ))
            for item in budget.get('lines', []):
                connection.execute('''INSERT INTO budget_items(budget_id, activity_id, activity_kind, quantity)
                    VALUES (?, ?, ?, ?)''', (budget['id'], item['activityId'], item['kind'], item.get('qty', 0)))


def read_state():
    result = {key: [] for key in (*RESOURCE_TYPES, 'substations', 'lines', 'budgets')}
    with connect() as connection:
        rows = connection.execute('''SELECT r.*, u.code AS unit_code
            FROM resources r JOIN units u ON u.id = r.unit_id ORDER BY r.resource_type, r.code''').fetchall()
        for row in rows:
            item = {key: row[key] for key in ('id', 'code', 'name', 'category', 'price', 'rate', 'spec', 'brand', 'supplier', 'region', 'capacity', 'mode', 'route', 'status', 'updated') if row[key] is not None}
            item['unit'] = row['unit_code']
            item.update(json.loads(row['extra_json'] or '{}'))
            result[row['resource_type']].append(item)

        activities = connection.execute('SELECT * FROM activities ORDER BY code').fetchall()
        for activity in activities:
            target = 'lines' if activity['code'].startswith('LIN-') else 'substations'
            item = {key: activity[key] for key in ('id', 'code', 'name', 'category', 'unit', 'family', 'version', 'status', 'updated')}
            item['resources'] = []
            resource_rows = connection.execute('''SELECT ai.quantity, ai.performance, r.id, r.resource_type
                FROM apu_items ai JOIN resources r ON r.id = ai.resource_id WHERE ai.activity_id = ? ORDER BY ai.id''', (activity['id'],)).fetchall()
            for resource in resource_rows:
                entry = {'type': resource['resource_type'], 'id': resource['id'], 'qty': resource['quantity']}
                if resource['resource_type'] in ('labor', 'equipment', 'transport'):
                    entry['applyPerformance'] = True
                    entry['performance'] = resource['performance'] or 1
                else:
                    entry['applyPerformance'] = False
                    entry['performance'] = None
                item['resources'].append(entry)
            result[target].append(item)

        for budget in connection.execute('SELECT * FROM budgets ORDER BY code').fetchall():
            item = {key: budget[key] for key in ('id', 'code', 'name', 'type', 'location', 'date', 'status', 'admin', 'contingency', 'profit', 'tax')}
            item['lines'] = [dict(row) for row in connection.execute('''SELECT activity_kind AS kind, activity_id AS activityId, quantity AS qty
                FROM budget_items WHERE budget_id = ? ORDER BY id''', (budget['id'],)).fetchall()]
            result['budgets'].append(item)
    return result


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=APP_ROOT, **kwargs)

    def send_json(self, status, value):
        body = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == '/api/resources':
            from urllib.parse import parse_qs
            query = parse_qs(parsed.query)
            resource_type = query.get('type', [''])[0]
            term = query.get('q', [''])[0].strip().lower()
            if resource_type not in RESOURCE_TYPES:
                self.send_json(400, {'error': 'Tipo de recurso invalido.'})
                return
            with connect() as connection:
                rows = connection.execute('''SELECT r.id, r.code, r.name, r.category, r.spec, r.capacity, r.route, r.status, u.code AS unit
                    FROM resources r JOIN units u ON u.id = r.unit_id
                    WHERE r.resource_type = ? AND r.status <> 'Inactivo'
                    AND (? = '' OR lower(r.code || ' ' || r.name || ' ' || r.category || ' ' || coalesce(r.spec, '') || ' ' || coalesce(r.capacity, '') || ' ' || coalesce(r.route, '')) LIKE ?)
                    ORDER BY r.code LIMIT 100''', (resource_type, term, f'%{term}%')).fetchall()
            self.send_json(200, [dict(row) for row in rows])
            return
        if parsed.path == '/api/state':
            self.send_json(200, read_state())
            return
        super().do_GET()

    def do_PUT(self):
        if urlparse(self.path).path != '/api/state':
            self.send_error(404)
            return
        length = int(self.headers.get('Content-Length', '0'))
        try:
            replace_state(json.loads(self.rfile.read(length)))
            self.send_json(200, {'ok': True})
        except Exception as error:
            self.send_json(400, {'ok': False, 'error': str(error)})


if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', '8765'))
    print(f'Presupuesto Henrricson ejecutandose en http://127.0.0.1:{port}/')
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
