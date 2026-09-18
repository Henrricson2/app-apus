import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
APP_DIR = ROOT_DIR / 'app'
# APUS_DATA_DIR permite apuntar a otra carpeta de datos (pruebas, despliegues).
DATA_DIR = Path(os.environ.get('APUS_DATA_DIR') or ROOT_DIR / 'data')
DB_PATH = DATA_DIR / 'app.db'
SCHEMA_PATH = ROOT_DIR / 'database_schema.sql'
IMPORTS_DIR = DATA_DIR / 'imports'
EXPORTS_DIR = DATA_DIR / 'exports'
BACKUPS_DIR = DATA_DIR / 'backups'

# Seguridad de autenticación
SESSION_COOKIE = 'session'
SESSION_DAYS = 8
# Activar con APUS_COOKIE_SECURE=1 cuando la aplicación se sirva por HTTPS.
COOKIE_SECURE = os.environ.get('APUS_COOKIE_SECURE', '') == '1'
MIN_PASSWORD_LENGTH = 10
MAX_PASSWORD_LENGTH = 200
MAX_LOGIN_FAILURES = 5
LOGIN_LOCK_SECONDS = 15 * 60
MAX_BODY_BYTES = 20 * 1024 * 1024
