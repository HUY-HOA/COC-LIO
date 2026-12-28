from pathlib import Path
import json
import sqlite3

root = Path(__file__).resolve().parents[1]
migrations = sorted((root / "migrations").glob("*.sql"))
if len(migrations) < 3:
    raise SystemExit("Expected the complete D1 migration sequence.")

connection = sqlite3.connect(":memory:")
connection.execute("PRAGMA foreign_keys = ON")
connection.executescript(migrations[0].read_text(encoding="utf-8"))
connection.executescript(migrations[1].read_text(encoding="utf-8"))

# Seed representative rows before the table rebuild to prove it preserves account data.
connection.execute(
    "INSERT INTO users (id, google_sub, legacy_firebase_uid, email, role, status, created_at, updated_at) "
    "VALUES ('owner-sub', 'owner-sub', 'legacy-owner', 'owner@example.com', 'OWNER', 'ACTIVE', 1, 1)"
)
connection.execute(
    "INSERT INTO users (id, google_sub, legacy_firebase_uid, email, role, status, created_at, updated_at) "
    "VALUES ('customer-sub', 'customer-sub', 'legacy-customer', 'customer@example.com', 'CUSTOMER', 'ACTIVE', 1, 1)"
)
connection.execute(
    "UPDATE users SET device_info_json = ? WHERE id = 'customer-sub'",
    (json.dumps({
        "deviceManufacturer": "Google",
        "deviceModel": "Pixel",
        "androidVersion": "16",
        "appVersionName": "1.0.0",
        "deviceBrand": "Google",
        "deviceCodeName": "oriole",
        "supportedAbis": "arm64-v8a",
        "localeTag": "vi-VN",
        "timeZoneId": "Asia/Ho_Chi_Minh",
        "screenWidthPx": 1080,
        "screenHeightPx": 2400,
        "densityDpi": 420
    }),)
)
connection.execute(
    "INSERT INTO sessions (id, user_id, token_hash, created_at, expires_at, last_seen_at) "
    "VALUES ('session-1', 'customer-sub', 'token-hash', 1, 2, 1)"
)
connection.execute(
    "INSERT INTO audit_logs (id, actor_user_id, action, created_at) "
    "VALUES ('audit-1', 'owner-sub', 'test', 1)"
)

for migration in migrations[2:]:
    sql = migration.read_text(encoding="utf-8")
    connection.executescript("BEGIN;\n" + sql + "\nCOMMIT;")

tables = {
    row[0]
    for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
}
required = {"users", "auth_challenges", "sessions", "audit_logs"}
missing = required - tables
if missing:
    raise SystemExit("Missing D1 tables: " + ", ".join(sorted(missing)))

columns = {
    row[1]
    for row in connection.execute("PRAGMA table_info(users)").fetchall()
}
for column in ("google_sub", "role", "status", "required_consent_version"):
    if column not in columns:
        raise SystemExit("Missing users column: " + column)
if "legacy_firebase_uid" in columns:
    raise SystemExit("Legacy identity column must be removed.")

if connection.execute("SELECT COUNT(*) FROM users").fetchone()[0] != 2:
    raise SystemExit("D1 migration must preserve all account profiles.")
if connection.execute("SELECT role FROM users WHERE id='owner-sub'").fetchone() != ("OWNER",):
    raise SystemExit("D1 migration did not preserve the owner role.")
if connection.execute("SELECT COUNT(*) FROM sessions").fetchone()[0] != 1:
    raise SystemExit("D1 migration must preserve login sessions.")
if connection.execute("SELECT COUNT(*) FROM audit_logs").fetchone()[0] != 1:
    raise SystemExit("D1 migration must preserve account audit history.")
if connection.execute("PRAGMA foreign_key_check").fetchall():
    raise SystemExit("D1 migration left broken foreign-key references.")

stored_device_info = json.loads(
    connection.execute("SELECT device_info_json FROM users WHERE id='customer-sub'").fetchone()[0]
)
expected_device_info = {
    "deviceManufacturer": "Google",
    "deviceModel": "Pixel",
    "androidVersion": "16",
    "appVersionName": "1.0.0",
}
if stored_device_info != expected_device_info:
    raise SystemExit("Device metadata migration did not remove fields outside the privacy policy.")

try:
    connection.execute(
        "INSERT INTO users (id, google_sub, email, role, status, created_at, updated_at) "
        "VALUES ('owner-sub-2', 'owner-sub-2', 'other@example.com', 'OWNER', 'ACTIVE', 1, 1)"
    )
except sqlite3.IntegrityError:
    pass
else:
    raise SystemExit("The database must enforce a single OWNER account.")

print("D1 migrations validated: legacy identity removed; device metadata minimized; profiles, sessions and audit history preserved; single OWNER enforced.")
