PRAGMA foreign_keys = ON;

-- Autenticación y autorización -------------------------------------------------
-- ROL 1 ─── N USUARIOS 1 ─── N PRESUPUESTOS
-- ROLES N ─── N PERMISOS (role_permissions): agregar un rol o un permiso es
-- insertar filas; no requiere cambiar el código de las pantallas.
CREATE TABLE IF NOT EXISTS roles (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS permissions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT NOT NULL UNIQUE,
  description TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS role_permissions (
  role_id INTEGER NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
  permission_id INTEGER NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
  PRIMARY KEY (role_id, permission_id)
);

CREATE TABLE IF NOT EXISTS users (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE COLLATE NOCASE,
  password_hash TEXT NOT NULL,
  role_id INTEGER NOT NULL REFERENCES roles(id),
  active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0, 1)),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_sessions (
  token_hash TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  expires_at TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_user_sessions_user ON user_sessions(user_id);

-- Catalogos de recursos separados por su naturaleza.
CREATE TABLE IF NOT EXISTS materials (
  id TEXT PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  unit TEXT NOT NULL,
  technical_specification TEXT,
  brand TEXT,
  price REAL NOT NULL DEFAULT 0 CHECK(price >= 0),
  supplier TEXT,
  region TEXT,
  status TEXT NOT NULL DEFAULT 'Activo',
  updated TEXT NOT NULL DEFAULT '',
  extra_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_materials_name ON materials(name);
CREATE INDEX IF NOT EXISTS idx_materials_category ON materials(category);

CREATE TABLE IF NOT EXISTS labor (
  id TEXT PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  unit TEXT NOT NULL DEFAULT 'jornal',
  price REAL NOT NULL DEFAULT 0 CHECK(price >= 0),
  status TEXT NOT NULL DEFAULT 'Activo',
  updated TEXT NOT NULL DEFAULT '',
  extra_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_labor_name ON labor(name);
CREATE INDEX IF NOT EXISTS idx_labor_category ON labor(category);

CREATE TABLE IF NOT EXISTS equipment_tools (
  id TEXT PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  unit TEXT NOT NULL,
  price REAL NOT NULL DEFAULT 0 CHECK(price >= 0),
  status TEXT NOT NULL DEFAULT 'Activo',
  updated TEXT NOT NULL DEFAULT '',
  extra_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_equipment_tools_name ON equipment_tools(name);
CREATE INDEX IF NOT EXISTS idx_equipment_tools_category ON equipment_tools(category);

CREATE TABLE IF NOT EXISTS transport (
  id TEXT PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  unit TEXT NOT NULL DEFAULT 'viaje',
  price REAL NOT NULL DEFAULT 0 CHECK(price >= 0),
  capacity TEXT,
  route TEXT,
  status TEXT NOT NULL DEFAULT 'Activo',
  updated TEXT NOT NULL DEFAULT '',
  extra_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_transport_name ON transport(name);
CREATE INDEX IF NOT EXISTS idx_transport_category ON transport(category);

CREATE TABLE IF NOT EXISTS activities (
  id TEXT PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  unit TEXT NOT NULL,
  family TEXT NOT NULL,
  version INTEGER NOT NULL DEFAULT 1 CHECK(version > 0),
  status TEXT NOT NULL,
  updated TEXT NOT NULL
);

-- resource_type + resource_id identifica un recurso de una de las cuatro tablas.
CREATE TABLE IF NOT EXISTS apu_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  activity_id TEXT NOT NULL REFERENCES activities(id) ON DELETE CASCADE,
  resource_type TEXT NOT NULL CHECK(resource_type IN ('materials', 'labor', 'equipment', 'transport')),
  resource_id TEXT NOT NULL,
  quantity REAL NOT NULL CHECK(quantity >= 0),
  performance REAL,
  UNIQUE(activity_id, resource_type, resource_id),
  CHECK(performance IS NULL OR performance > 0)
);
CREATE INDEX IF NOT EXISTS idx_apu_items_activity ON apu_items(activity_id);
CREATE INDEX IF NOT EXISTS idx_apu_items_resource ON apu_items(resource_type, resource_id);

-- Cada presupuesto pertenece al usuario que lo creó (created_by). El backend
-- filtra por esta columna: un usuario sin permiso "budgets:read:any" solo ve los suyos.
CREATE TABLE IF NOT EXISTS budgets (
  id TEXT PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  type TEXT NOT NULL,
  location TEXT NOT NULL,
  date TEXT NOT NULL,
  status TEXT NOT NULL,
  admin REAL NOT NULL DEFAULT 0 CHECK(admin >= 0),
  contingency REAL NOT NULL DEFAULT 0 CHECK(contingency >= 0),
  profit REAL NOT NULL DEFAULT 0 CHECK(profit >= 0),
  tax REAL NOT NULL DEFAULT 0 CHECK(tax >= 0),
  is_template INTEGER NOT NULL DEFAULT 0 CHECK(is_template IN (0, 1)),
  price_snapshot_json TEXT,
  created_by TEXT REFERENCES users(id),
  created_at TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL DEFAULT '',
  updated_by TEXT REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS budget_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  budget_id TEXT NOT NULL REFERENCES budgets(id) ON DELETE CASCADE,
  activity_id TEXT NOT NULL REFERENCES activities(id),
  activity_kind TEXT NOT NULL CHECK(activity_kind IN ('lines', 'substations')),
  quantity REAL NOT NULL CHECK(quantity >= 0),
  UNIQUE(budget_id, activity_id, activity_kind)
);
CREATE INDEX IF NOT EXISTS idx_budget_items_budget ON budget_items(budget_id);

-- Historial de cambios de cada presupuesto: quién cambió qué y cuándo.
-- changes_json es una lista de cambios (campos, APUs, cantidades, congelamiento de precios).
-- user_name guarda el nombre del usuario en ese momento, por si luego se renombra o desactiva.
CREATE TABLE IF NOT EXISTS budget_history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  budget_id TEXT NOT NULL REFERENCES budgets(id) ON DELETE CASCADE,
  changed_at TEXT NOT NULL,
  user_id TEXT,
  user_name TEXT NOT NULL DEFAULT '',
  action TEXT NOT NULL CHECK(action IN ('create', 'update')),
  changes_json TEXT NOT NULL DEFAULT '[]'
);
CREATE INDEX IF NOT EXISTS idx_budget_history_budget ON budget_history(budget_id, id);
