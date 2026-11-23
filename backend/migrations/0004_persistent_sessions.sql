-- Existing active COC-LIO sessions remain valid until logout or explicit revocation.
-- expires_at remains only as a schema-compatibility field, not an authorization deadline.
UPDATE sessions
SET expires_at = 253402300799
WHERE revoked_at IS NULL;
