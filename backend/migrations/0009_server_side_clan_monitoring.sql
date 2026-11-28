PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS push_tokens (
  token TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_push_tokens_user ON push_tokens(user_id);

CREATE TABLE IF NOT EXISTS clan_watchlist (
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  clan_tag TEXT NOT NULL,
  clan_name TEXT NOT NULL DEFAULT '',
  created_at INTEGER NOT NULL,
  PRIMARY KEY (user_id, clan_tag)
);
CREATE INDEX IF NOT EXISTS idx_clan_watchlist_tag ON clan_watchlist(clan_tag, user_id);

CREATE TABLE IF NOT EXISTS clan_monitor_state (
  clan_tag TEXT PRIMARY KEY,
  clan_name TEXT NOT NULL DEFAULT '',
  snapshot_json TEXT NOT NULL,
  last_checked_at INTEGER NOT NULL,
  next_check_at INTEGER NOT NULL,
  failure_count INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_clan_monitor_due ON clan_monitor_state(next_check_at);

CREATE TABLE IF NOT EXISTS push_outbox (
  id TEXT PRIMARY KEY,
  notification_id TEXT NOT NULL,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  token TEXT NOT NULL,
  title TEXT NOT NULL,
  body TEXT NOT NULL,
  data_json TEXT NOT NULL DEFAULT '{}',
  attempts INTEGER NOT NULL DEFAULT 0,
  next_attempt_at INTEGER NOT NULL,
  created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_push_outbox_due ON push_outbox(next_attempt_at, created_at);

CREATE TABLE IF NOT EXISTS monitor_locks (
  name TEXT PRIMARY KEY,
  lease_until INTEGER NOT NULL DEFAULT 0,
  updated_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS clan_change_events (
  id TEXT PRIMARY KEY,
  clan_tag TEXT NOT NULL,
  clan_name TEXT NOT NULL DEFAULT '',
  changes_json TEXT NOT NULL,
  snapshot_json TEXT NOT NULL,
  created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_clan_change_events_tag_created
ON clan_change_events(clan_tag, created_at DESC);

CREATE TABLE IF NOT EXISTS player_watchlist (
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  player_tag TEXT NOT NULL,
  player_name TEXT NOT NULL DEFAULT '',
  created_at INTEGER NOT NULL,
  PRIMARY KEY (user_id, player_tag)
);
CREATE INDEX IF NOT EXISTS idx_player_watchlist_tag ON player_watchlist(player_tag, user_id);

CREATE TABLE IF NOT EXISTS player_monitor_state (
  player_tag TEXT PRIMARY KEY,
  player_name TEXT NOT NULL DEFAULT '',
  snapshot_json TEXT NOT NULL,
  last_checked_at INTEGER NOT NULL,
  next_check_at INTEGER NOT NULL,
  failure_count INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_player_monitor_due ON player_monitor_state(next_check_at);
