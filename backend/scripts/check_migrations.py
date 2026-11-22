from pathlib import Path
import sqlite3

root = Path(__file__).resolve().parents[1]
migrations = sorted((root / "migrations").glob("*.sql"))
if not migrations:
    raise SystemExit("No SQL migrations found.")

connection = sqlite3.connect(":memory:")
connection.execute("PRAGMA foreign_keys = ON")
for migration in migrations:
    connection.executescript(migration.read_text(encoding="utf-8"))

tables = {
    row[0]
    for row in connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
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
    raise SystemExit("Legacy provider identity column must be removed.")

connection.execute(
    "INSERT INTO users (id, google_sub, email, role, status, created_at, updated_at) "
    "VALUES ('owner-sub', 'owner-sub', 'owner@example.com', 'OWNER', 'ACTIVE', 1, 1)"
)
try:
    connection.execute(
        "INSERT INTO users (id, google_sub, email, role, status, created_at, updated_at) "
        "VALUES ('owner-sub-2', 'owner-sub-2', 'other@example.com', 'OWNER', 'ACTIVE', 1, 1)"
    )
except sqlite3.IntegrityError:
    pass
else:
    raise SystemExit("The database must enforce a single OWNER account.")

print("D1 migrations validated: single owner, users, auth_challenges, sessions, audit_logs.")
