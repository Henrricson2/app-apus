"""Reglas de negocio de autenticación y administración de usuarios."""
import base64
import hashlib
import hmac
import re
import secrets
import sqlite3
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone

from .. import config
from ..database import connect
from ..errors import AuthenticationError, ConflictError, NotFoundError, TooManyAttemptsError, ValidationError
from . import models
from .permissions import ADMIN_ROLE

PBKDF2_ITERATIONS = 310_000
EMAIL_PATTERN = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


def _now():
    return datetime.now(timezone.utc).isoformat()


# --- Contraseñas --------------------------------------------------------------

def validate_password(password):
    if not isinstance(password, str) or len(password) < config.MIN_PASSWORD_LENGTH:
        raise ValidationError(f'La contraseña debe tener al menos {config.MIN_PASSWORD_LENGTH} caracteres.')
    if len(password) > config.MAX_PASSWORD_LENGTH:
        raise ValidationError('La contraseña es demasiado larga.')


def hash_password(password, salt=None):
    validate_password(password)
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, PBKDF2_ITERATIONS)
    return f'pbkdf2_sha256${PBKDF2_ITERATIONS}${base64.b64encode(salt).decode()}${base64.b64encode(digest).decode()}'


def verify_password(password, stored):
    try:
        algorithm, iterations, salt, digest = stored.split('$')
        if algorithm != 'pbkdf2_sha256' or not isinstance(password, str) or len(password) > config.MAX_PASSWORD_LENGTH:
            return False
        candidate = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), base64.b64decode(salt), int(iterations))
        return hmac.compare_digest(candidate, base64.b64decode(digest))
    except (ValueError, TypeError, AttributeError):
        return False


_dummy_hash = None


def _burn_password_time(password):
    """Iguala el tiempo de respuesta cuando el correo no existe (evita enumerar usuarios)."""
    global _dummy_hash
    if _dummy_hash is None:
        _dummy_hash = hash_password('contraseña-de-relleno-no-valida')
    verify_password(password if isinstance(password, str) else '', _dummy_hash)


# --- Límite de intentos de acceso ----------------------------------------------

class LoginThrottle:
    """Bloquea temporalmente tras varios intentos fallidos (en memoria, por proceso)."""

    def __init__(self, limit, window_seconds):
        self.limit = limit
        self.window = window_seconds
        self._failures = {}
        self._lock = threading.Lock()

    def _recent(self, key, moment):
        recent = [stamp for stamp in self._failures.get(key, []) if moment - stamp < self.window]
        self._failures[key] = recent
        return recent

    def check(self, *keys_and_limits):
        moment = time.monotonic()
        with self._lock:
            for key, limit in keys_and_limits:
                recent = self._recent(key, moment)
                if len(recent) >= limit:
                    retry = max(1, int(self.window - (moment - recent[0])))
                    raise TooManyAttemptsError('Demasiados intentos fallidos. Espera unos minutos e inténtalo de nuevo.',
                                               headers={'Retry-After': str(retry)})

    def fail(self, *keys):
        moment = time.monotonic()
        with self._lock:
            for key in keys:
                self._recent(key, moment).append(moment)

    def reset(self, *keys):
        with self._lock:
            for key in keys:
                self._failures.pop(key, None)


login_throttle = LoginThrottle(config.MAX_LOGIN_FAILURES, config.LOGIN_LOCK_SECONDS)


# --- Serialización -------------------------------------------------------------

def serialize_user(row, permissions=None):
    user = {'id': row['id'], 'name': row['name'], 'email': row['email'], 'role': row['role_code'],
            'roleName': row['role_name'], 'active': bool(row['active']),
            'createdAt': row['created_at'], 'updatedAt': row['updated_at']}
    if permissions is not None:
        user['permissions'] = permissions
    return user


def _hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


# --- Sesiones ------------------------------------------------------------------

def authenticate(email, password, client_ip=''):
    """Devuelve (token de sesión, usuario) o None si las credenciales no son válidas."""
    email = email.strip().lower() if isinstance(email, str) else ''
    ip_key = ('ip', client_ip)
    pair_key = ('pair', client_ip, email)
    login_throttle.check((pair_key, config.MAX_LOGIN_FAILURES), (ip_key, config.MAX_LOGIN_FAILURES * 4))
    with connect() as connection:
        user = models.find_user_by_email(connection, email) if email else None
        valid = bool(user) and verify_password(password, user['password_hash'])
        if not user:
            _burn_password_time(password)
        if not valid or not user['active']:
            login_throttle.fail(pair_key, ip_key)
            return None
        token = secrets.token_urlsafe(48)
        expires_at = (datetime.now(timezone.utc) + timedelta(days=config.SESSION_DAYS)).isoformat()
        models.purge_expired_sessions(connection, _now())
        models.insert_session(connection, _hash_token(token), user['id'], expires_at, _now())
        actor = serialize_user(user, models.role_permissions(connection, user['role_id']))
    login_throttle.reset(pair_key)
    return token, actor


def current_user(token):
    """Usuario autenticado con sus permisos vigentes, o None (sesión inexistente, vencida o usuario inactivo)."""
    if not token:
        return None
    with connect() as connection:
        row = models.find_session_user(connection, _hash_token(token), _now())
        return serialize_user(row, models.role_permissions(connection, row['role_id'])) if row else None


def logout(token):
    if token:
        with connect() as connection:
            models.delete_session(connection, _hash_token(token))


# --- Administración de usuarios -------------------------------------------------

def _clean_name(name):
    name = name.strip() if isinstance(name, str) else ''
    if not name or len(name) > 120:
        raise ValidationError('El nombre es obligatorio (máximo 120 caracteres).')
    return name


def _clean_email(email):
    email = email.strip().lower() if isinstance(email, str) else ''
    if len(email) > 254 or not EMAIL_PATTERN.match(email):
        raise ValidationError('Ingresa un correo electrónico válido.')
    return email


def _clean_active(value):
    if not isinstance(value, bool):
        raise ValidationError('El estado del usuario debe ser Activo o Inactivo.')
    return value


def _role_id(connection, role_code):
    role = models.get_role_by_code(connection, role_code) if isinstance(role_code, str) else None
    if not role:
        raise ValidationError('El rol indicado no existe.')
    return role['id']


def create_user(name, email, password, role, active=True):
    name, email, active = _clean_name(name), _clean_email(email), _clean_active(active)
    password_hash = hash_password(password)
    user_id, stamp = str(uuid.uuid4()), _now()
    with connect() as connection:
        try:
            models.insert_user(connection, user_id, name, email, password_hash, _role_id(connection, role), active, stamp)
        except sqlite3.IntegrityError:
            raise ConflictError('Ya existe un usuario con ese correo electrónico.') from None
        return serialize_user(models.find_user_by_id(connection, user_id))


def list_users():
    with connect() as connection:
        return [serialize_user(row) for row in models.list_users(connection)]


def get_user(user_id):
    with connect() as connection:
        row = models.find_user_by_id(connection, user_id)
    if not row:
        raise NotFoundError('Usuario no encontrado.')
    return serialize_user(row)


def list_roles():
    with connect() as connection:
        return models.list_roles(connection)


def list_permissions():
    with connect() as connection:
        return models.list_permissions(connection)


def update_user(user_id, changes, acting_user_id=None):
    """Aplica cambios permitidos: name, email, role, active, password."""
    allowed = {'name', 'email', 'role', 'active', 'password'}
    unknown = set(changes) - allowed
    if unknown:
        raise ValidationError('Campos no permitidos: ' + ', '.join(sorted(unknown)))
    with connect() as connection:
        target = models.find_user_by_id(connection, user_id)
        if not target:
            raise NotFoundError('Usuario no encontrado.')
        columns, revoke_sessions = {}, False
        if 'name' in changes:
            columns['name'] = _clean_name(changes['name'])
        if 'email' in changes:
            columns['email'] = _clean_email(changes['email'])
        if 'password' in changes and changes['password'] not in (None, ''):
            columns['password_hash'] = hash_password(changes['password'])
            revoke_sessions = True
        if 'role' in changes and changes['role'] != target['role_code']:
            if user_id == acting_user_id:
                raise ValidationError('No puedes cambiar tu propio rol.')
            columns['role_id'] = _role_id(connection, changes['role'])
        if 'active' in changes and _clean_active(changes['active']) != bool(target['active']):
            if user_id == acting_user_id:
                raise ValidationError('No puedes desactivar tu propia cuenta.')
            columns['active'] = int(changes['active'])
            revoke_sessions = revoke_sessions or not columns['active']
        leaves_admin = ('role_id' in columns and target['role_code'] == ADMIN_ROLE) or columns.get('active') == 0
        if leaves_admin and target['role_code'] == ADMIN_ROLE and target['active'] and models.count_active_admins(connection, user_id) == 0:
            raise ValidationError('Debe existir al menos un administrador activo.')
        if not columns:
            return serialize_user(target)
        try:
            models.update_user_row(connection, user_id, columns)
        except sqlite3.IntegrityError:
            raise ConflictError('Ya existe un usuario con ese correo electrónico.') from None
        if revoke_sessions:
            models.delete_user_sessions(connection, user_id)
        return serialize_user(models.find_user_by_id(connection, user_id))


def change_own_password(actor, current_password, new_password, keep_token=None):
    validate_password(new_password)
    with connect() as connection:
        row = models.find_user_by_id(connection, actor['id'])
        if not row or not verify_password(current_password, row['password_hash']):
            raise AuthenticationError('La contraseña actual no es correcta.')
        models.update_user_row(connection, actor['id'], {'password_hash': hash_password(new_password)})
        models.delete_user_sessions(connection, actor['id'], _hash_token(keep_token) if keep_token else None)


def needs_first_admin():
    with connect() as connection:
        return models.count_active_admins(connection) == 0
