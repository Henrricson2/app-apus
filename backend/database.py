import sqlite3
from datetime import datetime, timezone

from .catalogs import RESOURCE_TABLES
from .config import DB_PATH, SCHEMA_PATH, DATA_DIR, IMPORTS_DIR, EXPORTS_DIR, BACKUPS_DIR


def connect():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys = ON')
    return connection


def table_exists(connection, name):
    return connection.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (name,)).fetchone() is not None


def migrate_legacy_resources(connection):
    """Migra el catálogo único histórico hacia los cuatro catálogos actuales."""
    if not table_exists(connection, 'resources'):
        return

    connection.execute('DROP INDEX IF EXISTS idx_apu_items_activity')
    connection.execute('DROP INDEX IF EXISTS idx_apu_items_resource')
    connection.execute('ALTER TABLE apu_items RENAME TO apu_items_legacy')
    connection.execute('''CREATE TABLE apu_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        activity_id TEXT NOT NULL REFERENCES activities(id) ON DELETE CASCADE,
        resource_type TEXT NOT NULL CHECK(resource_type IN ('materials', 'labor', 'equipment', 'transport')),
        resource_id TEXT NOT NULL,
        quantity REAL NOT NULL CHECK(quantity >= 0),
        performance REAL,
        UNIQUE(activity_id, resource_type, resource_id),
        CHECK(performance IS NULL OR performance > 0)
    )''')
    connection.execute('CREATE INDEX idx_apu_items_activity ON apu_items(activity_id)')
    connection.execute('CREATE INDEX idx_apu_items_resource ON apu_items(resource_type, resource_id)')

    rows = connection.execute('''SELECT r.*, u.code AS unit_code
        FROM resources r JOIN units u ON u.id = r.unit_id''').fetchall()
    for row in rows:
        resource_type = row['resource_type']
        table = RESOURCE_TABLES[resource_type]
        price = row['price'] if row['price'] is not None else (row['rate'] or 0)
        values = {'id': row['id'], 'code': row['code'], 'name': row['name'], 'category': row['category'],
                  'unit': row['unit_code'], 'price': price, 'status': row['status'], 'updated': row['updated'],
                  'extra_json': row['extra_json']}
        if resource_type == 'materials':
            values.update(technical_specification=row['spec'], brand=row['brand'], supplier=row['supplier'], region=row['region'])
            columns = ('id', 'code', 'name', 'category', 'unit', 'technical_specification', 'brand', 'price', 'supplier', 'region', 'status', 'updated', 'extra_json')
        elif resource_type == 'transport':
            values.update(capacity=row['capacity'], route=row['route'])
            columns = ('id', 'code', 'name', 'category', 'unit', 'price', 'capacity', 'route', 'status', 'updated', 'extra_json')
        else:
            columns = ('id', 'code', 'name', 'category', 'unit', 'price', 'status', 'updated', 'extra_json')
        connection.execute(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join('?' for _ in columns)})", tuple(values[column] for column in columns))

    connection.execute('''INSERT INTO apu_items(id, activity_id, resource_type, resource_id, quantity, performance)
        SELECT ai.id, ai.activity_id, r.resource_type, ai.resource_id, ai.quantity, ai.performance
        FROM apu_items_legacy ai JOIN resources r ON r.id = ai.resource_id''')
    connection.execute('DROP TABLE apu_items_legacy')
    connection.execute('DROP TABLE resources')
    connection.execute('DROP TABLE units')
    connection.execute('DROP TABLE resource_types')


def init_database():
    for directory in (DATA_DIR, IMPORTS_DIR, EXPORTS_DIR, BACKUPS_DIR):
        directory.mkdir(parents=True, exist_ok=True)
    with connect() as connection:
        connection.executescript(SCHEMA_PATH.read_text(encoding='utf-8'))
        migrate_legacy_resources(connection)
        budget_columns = {row['name'] for row in connection.execute('PRAGMA table_info(budgets)')}
        if 'created_by' not in budget_columns:
            connection.execute('ALTER TABLE budgets ADD COLUMN created_by TEXT REFERENCES users(id)')
        if 'created_at' not in budget_columns:
            connection.execute("ALTER TABLE budgets ADD COLUMN created_at TEXT NOT NULL DEFAULT ''")
        if 'updated_at' not in budget_columns:
            connection.execute("ALTER TABLE budgets ADD COLUMN updated_at TEXT NOT NULL DEFAULT ''")
        connection.execute("INSERT OR IGNORE INTO roles(code, name) VALUES ('admin', 'Administrador')")
        connection.execute("INSERT OR IGNORE INTO roles(code, name) VALUES ('budget', 'Usuario de presupuestos')")
        connection.execute("INSERT OR IGNORE INTO roles(code, name) VALUES ('prices', 'Usuario de precios')")
