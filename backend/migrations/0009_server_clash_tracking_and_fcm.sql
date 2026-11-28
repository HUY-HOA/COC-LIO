CREATE TABLE IF NOT EXISTS coc_tracking_targets (
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    kind TEXT NOT NULL CHECK (kind IN ('player', 'clan')),
    tag TEXT NOT NULL,
    display_name TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    PRIMARY KEY (user_id, kind, tag)
);

CREATE INDEX IF NOT EXISTS idx_coc_tracking_targets_tag
ON coc_tracking_targets (kind, tag);

CREATE TABLE IF NOT EXISTS coc_tracking_snapshots (
    kind TEXT NOT NULL CHECK (kind IN ('player', 'clan')),
    tag TEXT NOT NULL,
    snapshot_json TEXT,
    last_checked_at INTEGER,
    next_check_at INTEGER NOT NULL,
    last_error TEXT,
    lease_until INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (kind, tag)
);

CREATE INDEX IF NOT EXISTS idx_coc_tracking_snapshots_due
ON coc_tracking_snapshots (next_check_at ASC);

CREATE TABLE IF NOT EXISTS fcm_devices (
    token_hash TEXT PRIMARY KEY,
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token TEXT NOT NULL,
    platform TEXT NOT NULL DEFAULT 'android' CHECK (platform = 'android'),
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_fcm_devices_user
ON fcm_devices (user_id);
