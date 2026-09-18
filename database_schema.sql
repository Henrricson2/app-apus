PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS resource_types (
  code TEXT PRIMARY KEY,
  label TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS units (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  resource_type TEXT NOT NULL REFERENCES resource_types(code),
  code TEXT NOT NULL,
  label TEXT NOT NULL,
  UNIQUE(resource_type, code)
);

CREATE TABLE IF NOT EXISTS resources (
  id TEXT PRIMARY KEY,
  resource_type TEXT NOT NULL REFERENCES resource_types(code),
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  unit_id INTEGER NOT NULL REFERENCES units(id),
  price REAL,
  rate REAL,
  spec TEXT,
  brand TEXT,
  supplier TEXT,
  region TEXT,
  capacity TEXT,
  mode TEXT,
  route TEXT,
  status TEXT NOT NULL DEFAULT 'Activo',
  updated TEXT NOT NULL,
  extra_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_resources_type_name ON resources(resource_type, name);
CREATE INDEX IF NOT EXISTS idx_resources_type_code ON resources(resource_type, code);

CREATE TABLE IF NOT EXISTS activities (
  id TEXT PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  unit TEXT NOT NULL,
  family TEXT NOT NULL,
  version INTEGER NOT NULL DEFAULT 1,
  status TEXT NOT NULL,
  updated TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS apu_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  activity_id TEXT NOT NULL REFERENCES activities(id) ON DELETE CASCADE,
  resource_id TEXT NOT NULL REFERENCES resources(id),
  quantity REAL NOT NULL CHECK(quantity >= 0),
  performance REAL,
  UNIQUE(activity_id, resource_id),
  CHECK(performance IS NULL OR performance > 0)
);
CREATE INDEX IF NOT EXISTS idx_apu_items_activity ON apu_items(activity_id);
CREATE INDEX IF NOT EXISTS idx_apu_items_resource ON apu_items(resource_id);

CREATE TABLE IF NOT EXISTS budgets (
  id TEXT PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  type TEXT NOT NULL,
  location TEXT NOT NULL,
  date TEXT NOT NULL,
  status TEXT NOT NULL,
  admin REAL NOT NULL DEFAULT 0,
  contingency REAL NOT NULL DEFAULT 0,
  profit REAL NOT NULL DEFAULT 0,
  tax REAL NOT NULL DEFAULT 0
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
