from ..catalogs import RESOURCE_TABLES, RESOURCE_TYPES
from ..database import connect


def search_resources(resource_type, term=''):
    """Busca en el catálogo solicitado sin duplicar datos en el cliente."""
    if resource_type not in RESOURCE_TYPES:
        raise ValueError('Tipo de recurso invalido.')
    table = RESOURCE_TABLES[resource_type]
    searchable = {
        'materials': "coalesce(technical_specification, '')",
        'labor': "''",
        'equipment': "''",
        'transport': "coalesce(capacity, '') || ' ' || coalesce(route, '')",
    }[resource_type]
    with connect() as connection:
        rows = connection.execute(f'''SELECT id, code, name, category, unit, status
            FROM {table}
            WHERE status <> 'Inactivo'
            AND (? = '' OR lower(code || ' ' || name || ' ' || category || ' ' || {searchable}) LIKE ?)
            ORDER BY code LIMIT 100''', (term.strip().lower(), f'%{term.strip().lower()}%')).fetchall()
    return [dict(row) for row in rows]


def resource_exists(connection, resource_type, resource_id):
    table = RESOURCE_TABLES.get(resource_type)
    if not table:
        return False
    return connection.execute(f'SELECT 1 FROM {table} WHERE id = ?', (resource_id,)).fetchone() is not None
