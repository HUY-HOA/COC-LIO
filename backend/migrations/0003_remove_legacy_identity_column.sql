-- The old provider identity was used only during the one-time account import.
-- Google OIDC sub is now the sole account identity; account profiles remain unchanged.
ALTER TABLE users DROP COLUMN legacy_firebase_uid;
