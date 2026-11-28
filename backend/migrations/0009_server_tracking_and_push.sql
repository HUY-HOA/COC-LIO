-- Server-side COC tracking and Firebase Cloud Messaging device registry.
CREATE TABLE IF NOT EXISTS tracked_targets (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  target_type TEXT NOT NULL CHECK (target_type IN ('player', 'clan')),
  tag TEXT NOT NULL,
  display_name TEXT NOT NULL DEFAULT '',
  snapshot_json TEXT NOT NULL DEFAULT '{}',
  created_at INTEGER NOT NULL,
  last_checked_at INTEGER NOT NULL DEFAULT 0,
  next_check_at INTEGER NOT NULL DEFAULT 0,
  lock_until INTEGER NOT NULL DEFAULT 0,
  UNIQUE(user_id, target_type, tag)
);

CREATE INDEX IF NOT EXISTS idx_tracked_targets_due
ON tracked_targets(next_check_at, lock_until, created_at);

CREATE INDEX IF NOT EXISTS idx_tracked_targets_user
ON tracked_targets(user_id, created_at DESC);

CREATE TABLE IF NOT EXISTS push_devices (
  token TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  platform TEXT NOT NULL DEFAULT 'android' CHECK (platform IN ('android')),
  device_label TEXT NOT NULL DEFAULT '',
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL,
  last_seen_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_push_devices_user
ON push_devices(user_id);
