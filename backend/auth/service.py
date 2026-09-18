import base64
import hashlib
import hmac
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from ..database import connect

SESSION_DAYS = 8


def now():
    return datetime.now(timezone.utc).isoformat()


def hash_password(password, salt=None):
    if not isinstance(password, str) or len(password) < 10:
        raise ValueError('La contraseña debe tener al menos 10 caracteres.')
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 310_000)
    return 'pbkdf2_sha256$310000$' + base64.b64encode(salt).decode() + '$' + base64.b64encode(digest).decode()


def verify_password(password, stored):
    try:
        algorithm, iterations, salt, digest = stored.split('$')
        if algorithm != 'pbkdf2_sha256':
            return False
        candidate = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), base64.b64decode(salt), int(iterations))
        return hmac.compare_digest(candidate, base64.b64decode(digest))
    except (ValueError, TypeError):
        return False


def serialize_user(row):
    return {'id': row['id'], 'name': row['name'], 'email': row['email'], 'role': row['role_code'], 'active': bool(row['active'])}


def get_user_by_email(email):
    with connect() as connection:
        return connection.execute('''SELECT u.*, r.code AS role_code FROM users u JOIN roles r ON r.id = u.role_id
            WHERE lower(u.email) = lower(?)''', (email.strip(),)).fetchone()


def create_user(name, email, password, role, active=True):
    if role not in ('admin', 'budget', 'prices'):
        raise ValueError('Rol invalido.')
    if not name.strip() or '@' not in email:
        raise ValueError('Nombre y correo válido son obligatorios.')
    with connect() as connection:
        role_id = connection.execute('SELECT id FROM roles WHERE code = ?', (role,)).fetchone()['id']
        user_id = str(uuid.uuid4())
        timestamp = now()
        connection.execute('''INSERT INTO users(id, name, email, password_hash, role_id, active, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', (user_id, name.strip(), email.strip().lower(), hash_password(password), role_id, int(bool(active)), timestamp, timestamp))
    return user_id


def authenticate(email, password):
    user = get_user_by_email(email)
    if not user or not user['active'] or not verify_password(password, user['password_hash']):
        return None
    token = secrets.token_urlsafe(48)
    expires_at = (datetime.now(timezone.utc) + timedelta(days=SESSION_DAYS)).isoformat()
    with connect() as connection:
        connection.execute('DELETE FROM user_sessions WHERE expires_at <= ?', (now(),))
        connection.execute('INSERT INTO user_sessions(token_hash, user_id, expires_at, created_at) VALUES (?, ?, ?, ?)', (hashlib.sha256(token.encode()).hexdigest(), user['id'], expires_at, now()))
    return token, serialize_user(user)


def current_user(token):
    if not token:
        return None
    with connect() as connection:
        row = connection.execute('''SELECT u.*, r.code AS role_code FROM user_sessions s
            JOIN users u ON u.id = s.user_id JOIN roles r ON r.id = u.role_id
            WHERE s.token_hash = ? AND s.expires_at > ? AND u.active = 1''', (hashlib.sha256(token.encode()).hexdigest(), now())).fetchone()
    return serialize_user(row) if row else None


def logout(token):
    if token:
        with connect() as connection:
            connection.execute('DELETE FROM user_sessions WHERE token_hash = ?', (hashlib.sha256(token.encode()).hexdigest(),))


def list_users():
    with connect() as connection:
        rows = connection.execute('SELECT u.*, r.code AS role_code FROM users u JOIN roles r ON r.id = u.role_id ORDER BY u.name').fetchall()
    return [serialize_user(row) for row in rows]


def update_user(user_id, name=None, role=None, active=None, password=None):
    changes, values = [], []
    if name is not None:
        changes.append('name = ?'); values.append(name.strip())
    if role is not None:
        if role not in ('admin', 'budget', 'prices'):
            raise ValueError('Rol invalido.')
        changes.append('role_id = (SELECT id FROM roles WHERE code = ?)'); values.append(role)
    if active is not None:
        changes.append('active = ?'); values.append(int(bool(active)))
    if password:
        changes.append('password_hash = ?'); values.append(hash_password(password))
    if not changes:
        return
    changes.append('updated_at = ?'); values.append(now())
    values.append(user_id)
    with connect() as connection:
        if connection.execute(f"UPDATE users SET {', '.join(changes)} WHERE id = ?", values).rowcount != 1:
            raise ValueError('Usuario no encontrado.')
