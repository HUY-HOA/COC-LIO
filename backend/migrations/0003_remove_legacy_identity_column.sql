-- Replace the legacy identity column without discarding users, active sessions, or audit history.
-- Rebuild dependent tables so their foreign keys point at the replacement users table.
PRAGMA defer_foreign_keys = ON;

CREATE TABLE users_new (
  id TEXT PRIMARY KEY,
  google_sub TEXT NOT NULL UNIQUE,
  email TEXT NOT NULL COLLATE NOCASE UNIQUE,
  email_verified INTEGER NOT NULL DEFAULT 0 CHECK (email_verified IN (0, 1)),
  display_name TEXT NOT NULL DEFAULT '',
  preferred_name TEXT NOT NULL DEFAULT '',
  photo_url TEXT NOT NULL DEFAULT '',
  role TEXT NOT NULL DEFAULT 'CUSTOMER' CHECK (role IN ('OWNER', 'CUSTOMER')),
  status TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'DISABLED')),
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL,
  last_login_at INTEGER,
  first_opened_at INTEGER,
  last_opened_at INTEGER,
  sign_in_count INTEGER NOT NULL DEFAULT 0,
  app_open_count INTEGER NOT NULL DEFAULT 0,
  required_consent_version INTEGER NOT NULL DEFAULT 0,
  required_consent_at INTEGER,
  device_info_json TEXT NOT NULL DEFAULT '{}',
  last_sign_in_details_json TEXT NOT NULL DEFAULT '{}'
);

INSERT INTO users_new (
  id, google_sub, email, email_verified, display_name, preferred_name, photo_url,
  role, status, created_at, updated_at, last_login_at, first_opened_at, last_opened_at,
  sign_in_count, app_open_count, required_consent_version, required_consent_at,
  device_info_json, last_sign_in_details_json
)
SELECT
  id, google_sub, email, email_verified, display_name, preferred_name, photo_url,
  role, status, created_at, updated_at, last_login_at, first_opened_at, last_opened_at,
  sign_in_count, app_open_count, required_consent_version, required_consent_at,
  device_info_json, last_sign_in_details_json
FROM users;

CREATE TABLE sessions_new (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users_new(id) ON DELETE CASCADE,
  token_hash TEXT NOT NULL UNIQUE,
  created_at INTEGER NOT NULL,
  expires_at INTEGER NOT NULL,
  last_seen_at INTEGER NOT NULL,
  revoked_at INTEGER,
  device_label TEXT
);
INSERT INTO sessions_new SELECT * FROM sessions;

CREATE TABLE audit_logs_new (
  id TEXT PRIMARY KEY,
  actor_user_id TEXT REFERENCES users_new(id),
  action TEXT NOT NULL,
  target_user_id TEXT,
  created_at INTEGER NOT NULL,
  metadata_json TEXT NOT NULL DEFAULT '{}'
);
INSERT INTO audit_logs_new SELECT * FROM audit_logs;

DROP TABLE sessions;
DROP TABLE audit_logs;
DROP TABLE users;

ALTER TABLE users_new RENAME TO users;
ALTER TABLE sessions_new RENAME TO sessions;
ALTER TABLE audit_logs_new RENAME TO audit_logs;

CREATE INDEX IF NOT EXISTS idx_users_role_status ON users(role, status);
CREATE INDEX IF NOT EXISTS idx_users_last_login ON users(last_login_at DESC);
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_single_owner ON users(role) WHERE role = 'OWNER';
CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_expiry ON sessions(expires_at);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_logs(created_at DESC);
