"""Acceso a datos de autenticación: roles, permisos, usuarios y sesiones (solo SQL)."""
from ..database import now_iso
from .permissions import ADMIN_ROLE, DEFAULT_ROLES, PERMISSIONS


# --- Roles y permisos ---------------------------------------------------------

def seed_roles_and_permissions(connection):
    """Crea roles y permisos base sin pisar cambios hechos después en la base.

    - Un permiso nuevo se asigna a los roles que lo incluyen por defecto (una sola vez).
    - Un rol nuevo recibe todos sus permisos por defecto.
    - El rol administrador conserva siempre todos los permisos (evita quedar bloqueado).
    """
    known_permissions = {row['code'] for row in connection.execute('SELECT code FROM permissions')}
    known_roles = {row['code'] for row in connection.execute('SELECT code FROM roles')}
    for code, description in PERMISSIONS.items():
        connection.execute('INSERT OR IGNORE INTO permissions(code, description) VALUES (?, ?)', (code, description))
        connection.execute('UPDATE permissions SET description = ? WHERE code = ?', (description, code))
    for role_code, definition in DEFAULT_ROLES.items():
        connection.execute('INSERT OR IGNORE INTO roles(code, name) VALUES (?, ?)', (role_code, definition['name']))
    for role_code, definition in DEFAULT_ROLES.items():
        for permission in definition['permissions']:
            if role_code not in known_roles or permission not in known_permissions:
                _grant(connection, role_code, permission)
    connection.execute('''INSERT OR IGNORE INTO role_permissions(role_id, permission_id)
        SELECT r.id, p.id FROM roles r, permissions p WHERE r.code = ?''', (ADMIN_ROLE,))


def _grant(connection, role_code, permission_code):
    connection.execute('''INSERT OR IGNORE INTO role_permissions(role_id, permission_id)
        SELECT r.id, p.id FROM roles r, permissions p WHERE r.code = ? AND p.code = ?''', (role_code, permission_code))


def adopt_orphan_budgets(connection):
    """Presupuestos anteriores al sistema de usuarios pasan al administrador más antiguo."""
    admin = connection.execute('''SELECT u.id FROM users u JOIN roles r ON r.id = u.role_id
        WHERE r.code = ? AND u.active = 1 ORDER BY u.created_at LIMIT 1''', (ADMIN_ROLE,)).fetchone()
    if admin:
        connection.execute('UPDATE budgets SET created_by = ? WHERE created_by IS NULL', (admin['id'],))


def role_permissions(connection, role_id):
    rows = connection.execute('''SELECT p.code FROM role_permissions rp JOIN permissions p ON p.id = rp.permission_id
        WHERE rp.role_id = ? ORDER BY p.code''', (role_id,)).fetchall()
    return [row['code'] for row in rows]


def list_roles(connection):
    roles = connection.execute('SELECT id, code, name FROM roles ORDER BY id').fetchall()
    return [{'id': role['id'], 'code': role['code'], 'name': role['name'], 'permissions': role_permissions(connection, role['id'])} for role in roles]


def list_permissions(connection):
    return [dict(row) for row in connection.execute('SELECT code, description FROM permissions ORDER BY code')]


def get_role_by_code(connection, code):
    return connection.execute('SELECT id, code, name FROM roles WHERE code = ?', (code,)).fetchone()


# --- Usuarios -----------------------------------------------------------------

USER_SELECT = '''SELECT u.*, r.code AS role_code, r.name AS role_name FROM users u JOIN roles r ON r.id = u.role_id'''


def find_user_by_email(connection, email):
    return connection.execute(USER_SELECT + ' WHERE lower(u.email) = lower(?)', (email.strip(),)).fetchone()


def find_user_by_id(connection, user_id):
    return connection.execute(USER_SELECT + ' WHERE u.id = ?', (user_id,)).fetchone()


def list_users(connection):
    return connection.execute(USER_SELECT + ' ORDER BY lower(u.name), u.email').fetchall()


def insert_user(connection, user_id, name, email, password_hash, role_id, active, stamp):
    connection.execute('''INSERT INTO users(id, name, email, password_hash, role_id, active, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', (user_id, name, email, password_hash, role_id, int(bool(active)), stamp, stamp))


def update_user_row(connection, user_id, changes):
    """`changes` es {columna: valor}; las columnas las define service.py, nunca el cliente."""
    assignments = ', '.join(f'{column} = ?' for column in changes)
    connection.execute(f'UPDATE users SET {assignments}, updated_at = ? WHERE id = ?', (*changes.values(), now_iso(), user_id))


def count_active_admins(connection, excluding_user_id=None):
    row = connection.execute('''SELECT count(*) AS total FROM users u JOIN roles r ON r.id = u.role_id
        WHERE r.code = ? AND u.active = 1 AND u.id <> ?''', (ADMIN_ROLE, excluding_user_id or '')).fetchone()
    return row['total']


def count_users(connection):
    return connection.execute('SELECT count(*) AS total FROM users').fetchone()['total']


# --- Sesiones -----------------------------------------------------------------

def insert_session(connection, token_hash, user_id, expires_at, created_at):
    connection.execute('INSERT INTO user_sessions(token_hash, user_id, expires_at, created_at) VALUES (?, ?, ?, ?)',
                       (token_hash, user_id, expires_at, created_at))


def purge_expired_sessions(connection, moment):
    connection.execute('DELETE FROM user_sessions WHERE expires_at <= ?', (moment,))


def find_session_user(connection, token_hash, moment):
    return connection.execute(USER_SELECT + ''' JOIN user_sessions s ON s.user_id = u.id
        WHERE s.token_hash = ? AND s.expires_at > ? AND u.active = 1''', (token_hash, moment)).fetchone()


def delete_session(connection, token_hash):
    connection.execute('DELETE FROM user_sessions WHERE token_hash = ?', (token_hash,))


def delete_user_sessions(connection, user_id, keep_token_hash=None):
    connection.execute('DELETE FROM user_sessions WHERE user_id = ? AND token_hash <> ?', (user_id, keep_token_hash or ''))
