ALTER TABLE users ADD COLUMN monitoring_consent_version INTEGER NOT NULL DEFAULT 0;
ALTER TABLE users ADD COLUMN monitoring_consent_at INTEGER;
CREATE INDEX IF NOT EXISTS idx_users_monitoring_consent
ON users(monitoring_consent_version, status);
