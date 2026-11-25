-- Bound persistent sessions while preserving currently active users through the rollout.
-- New sessions receive a 90-day absolute lifetime; requests also enforce 30-day inactivity.
UPDATE sessions
SET expires_at = CAST(strftime('%s', 'now') AS INTEGER) + 90 * 24 * 60 * 60,
    last_seen_at = CAST(strftime('%s', 'now') AS INTEGER)
WHERE revoked_at IS NULL;
