#!/usr/bin/env python3
"""Reject Firebase runtime and deployment configuration; Cloudflare is the app backend."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
FORBIDDEN_PATHS = [
    "firebase.json",
    ".firebaserc",
    "firestore.rules",
    ".github/workflows/deploy-firestore-rules.yml",
    ".github/workflows/export-coc-firebase-profiles.yml",
    "backend/migration/export-firebase-users.mjs",
    "functions",
    "storage.rules",
    "docs/APP_CHECK_SETUP.md",
    "app/google-services.json",
]
PATTERNS = [
    re.compile(r"com\.google\.firebase:(?:firebase-auth|firebase-firestore|firebase-analytics|firebase-crashlytics|firebase-perf|firebase-database|firebase-storage|firebase-functions)(?::|$)", re.IGNORECASE),
    re.compile(r"com\.google\.gms\.google-services", re.IGNORECASE),
    re.compile(r"Firebase(?:Auth|Firestore|Analytics|Crashlytics|Performance|Database|Storage|Functions)", re.IGNORECASE),
    re.compile(r"firebase-admin|firebase-tools", re.IGNORECASE),
    re.compile(r"FIREBASE_SERVICE_ACCOUNT|firebase deploy|firestore\.rules", re.IGNORECASE),

]
SCAN_TARGETS = [
    ROOT / "app/src/main/java",
    ROOT / "app/src/main/AndroidManifest.xml",
    ROOT / "app/build.gradle.kts",
    ROOT / "build.gradle.kts",
    ROOT / ".github/workflows",
    ROOT / "backend/src",
    ROOT / "backend/package.json",
    ROOT / "backend/wrangler.jsonc",
]
TEXT_SUFFIXES = {".kt", ".java", ".xml", ".kts", ".gradle", ".yml", ".yaml", ".js", ".mjs", ".json", ".jsonc", ".toml"}

errors = []
for relative in FORBIDDEN_PATHS:
    if (ROOT / relative).exists():
        errors.append(f"Legacy Firebase path still exists: {relative}")

for target in SCAN_TARGETS:
    files = [target] if target.is_file() else (
        path for path in target.rglob("*") if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES
    ) if target.exists() else []
    for path in files:
        try:
            content = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for pattern in PATTERNS:
            if pattern.search(content):
                errors.append(f"Firebase runtime/config reference in {path.relative_to(ROOT)}: {pattern.pattern}")
                break

if errors:
    print("Cloudflare-only validation failed:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)

print("Cloudflare-only validation passed: FCM Messaging is allowed; Firebase Auth, Firestore, Analytics, Crashlytics and Google Services plugin are not.")
