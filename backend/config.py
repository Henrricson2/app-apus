from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
APP_DIR = ROOT_DIR / 'app'
DATA_DIR = ROOT_DIR / 'data'
DB_PATH = DATA_DIR / 'app.db'
SCHEMA_PATH = ROOT_DIR / 'database_schema.sql'
IMPORTS_DIR = DATA_DIR / 'imports'
EXPORTS_DIR = DATA_DIR / 'exports'
BACKUPS_DIR = DATA_DIR / 'backups'
