import sqlite3
from datetime import datetime, timezone

from .catalogs import RESOURCE_TABLES
from .config import DB_PATH, SCHEMA_PATH, DATA_DIR, IMPORTS_DIR, EXPORTS_DIR, BACKUPS_DIR


class _Connection(sqlite3.Connection):
    """`with connect() as c:` confirma o revierte la transacción y cierra la conexión."""

    def __exit__(self, *exc_info):
        try:
            return super().__exit__(*exc_info)
        finally:
            self.close()


def connect():
    connection = sqlite3.connect(DB_PATH, timeout=15, factory=_Connection)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys = ON')
    return connection


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def backup_database(label):
    """Copia consistente de la base antes de una migración; devuelve la ruta o None."""
    if not DB_PATH.exists() or DB_PATH.stat().st_size == 0:
        return None
    BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    target = BACKUPS_DIR / f"app.{label}-{datetime.now().strftime('%Y%m%d-%H%M%S')}.db"
    source = sqlite3.connect(DB_PATH)
    destination = sqlite3.connect(target)
    try:
        source.backup(destination)
    finally:
        destination.close()
        source.close()
    return target


def _needs_auth_migration():
    """True si la base existente requiere migrar (propiedad de presupuestos o catálogo histórico)."""
    if not DB_PATH.exists() or DB_PATH.stat().st_size == 0:
        return False
    connection = sqlite3.connect(DB_PATH)
    try:
        if connection.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'resources'").fetchone():
            return True
        columns = {row[1] for row in connection.execute('PRAGMA table_info(budgets)')}
        return bool(columns) and not {'created_by', 'created_at', 'updated_at', 'updated_by'} <= columns
    finally:
        connection.close()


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
    if _needs_auth_migration():
        backup_database('pre-usuarios')
    with connect() as connection:
        connection.executescript(SCHEMA_PATH.read_text(encoding='utf-8'))
        migrate_legacy_resources(connection)
        _migrate_budget_ownership(connection)
        # Import diferido: auth.service depende de este módulo.
        from .auth.models import seed_roles_and_permissions, adopt_orphan_budgets
        seed_roles_and_permissions(connection)
        adopt_orphan_budgets(connection)
        from .services.state_service import snapshot_frozen_budgets
        snapshot_frozen_budgets(connection)


def _migrate_budget_ownership(connection):
    columns = {row['name'] for row in connection.execute('PRAGMA table_info(budgets)')}
    if 'created_by' not in columns:
        connection.execute('ALTER TABLE budgets ADD COLUMN created_by TEXT REFERENCES users(id)')
    if 'created_at' not in columns:
        connection.execute("ALTER TABLE budgets ADD COLUMN created_at TEXT NOT NULL DEFAULT ''")
    if 'updated_at' not in columns:
        connection.execute("ALTER TABLE budgets ADD COLUMN updated_at TEXT NOT NULL DEFAULT ''")
    if 'updated_by' not in columns:
        connection.execute('ALTER TABLE budgets ADD COLUMN updated_by TEXT REFERENCES users(id)')
    if 'is_template' not in columns:
        # Cualquier proyecto puede marcarse como plantilla para crear otros a partir de él.
        connection.execute('ALTER TABLE budgets ADD COLUMN is_template INTEGER NOT NULL DEFAULT 0')
    if 'price_snapshot_json' not in columns:
        # Foto de precios de los presupuestos Aprobado / Enviado / Cerrado.
        connection.execute('ALTER TABLE budgets ADD COLUMN price_snapshot_json TEXT')
    connection.execute('CREATE INDEX IF NOT EXISTS idx_budgets_created_by ON budgets(created_by)')
    stamp = now_iso()
    connection.execute("UPDATE budgets SET created_at = ? WHERE created_at = ''", (stamp,))
    connection.execute("UPDATE budgets SET updated_at = created_at WHERE updated_at = ''")
