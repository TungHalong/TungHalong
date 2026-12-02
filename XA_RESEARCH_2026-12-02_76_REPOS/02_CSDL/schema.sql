PRAGMA foreign_keys=ON;
CREATE TABLE categories (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE
);
CREATE TABLE repositories (
  id INTEGER PRIMARY KEY,
  category_id INTEGER NOT NULL REFERENCES categories(id),
  full_name TEXT NOT NULL,
  url TEXT NOT NULL UNIQUE COLLATE NOCASE,
  research_purpose TEXT NOT NULL DEFAULT '',
  repository_status TEXT NOT NULL,
  license_status TEXT NOT NULL,
  license_spdx TEXT,
  source_code_copied INTEGER NOT NULL DEFAULT 0 CHECK (source_code_copied IN (0,1)),
  source_conversation TEXT NOT NULL,
  checked_at TEXT,
  notes TEXT NOT NULL DEFAULT ''
);
CREATE INDEX idx_repositories_category ON repositories(category_id);
CREATE INDEX idx_repositories_name ON repositories(full_name);
CREATE TABLE research_notes (
  id INTEGER PRIMARY KEY,
  repository_id INTEGER NOT NULL REFERENCES repositories(id),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  note TEXT NOT NULL
);
