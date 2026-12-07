#!/usr/bin/env python3
"""Download and SHA-1 verify the minimal official CSV inputs for a visual building sample."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXTRACTOR = ROOT / ".github/scripts/extract_official_supercell_data.py"
CDN = "https://game-assets.clashofclans.com"
REQUIRED_FILES = (
    "logic/buildings.csv",
    "logic/building_variants.csv",
    "logic/special_abilities.csv",
    "logic/skins.csv",
    "logic/heroes.csv",
    "logic/characters.csv",
    "logic/pets.csv",
    "logic/guardians.csv",
    "logic/capital_characters.csv",
    "logic/projectiles.csv",
    "logic/capital_projectiles.csv",
    "csv/animations.csv",
    "csv/particle_effects_3d.csv",
    "csv/3d.csv",
    "csv/3d_environment.csv",
)


def load_extractor():
    spec = importlib.util.spec_from_file_location("official_supercell_csv_extractor", EXTRACTOR)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the existing official Supercell CSV decoder.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fingerprint", required=True)
    parser.add_argument("--expected-version", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    fingerprint = args.fingerprint.strip().lower()
    if not re.fullmatch(r"[0-9a-f]{40}", fingerprint):
        parser.error("fingerprint must be a 40-character SHA-1")
    extractor = load_extractor()

    manifest_url = f"{CDN}/{fingerprint}/fingerprint.json"
    manifest_bytes = extractor.fetch(manifest_url)
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    if str(manifest.get("sha", "")).lower() != fingerprint:
        raise RuntimeError("Supercell fingerprint.json sha does not match the requested fingerprint.")
    actual_version = str(manifest.get("version", ""))
    if actual_version != args.expected_version:
        raise RuntimeError(
            f"Snapshot version mismatch: expected {args.expected_version}, got {actual_version}"
        )

    entries = {
        row.get("file"): row
        for row in manifest.get("files", [])
        if isinstance(row, dict) and isinstance(row.get("file"), str)
    }
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    (output / "fingerprint.json").write_bytes(manifest_bytes)
    raw_root = output / "raw"
    decoded_root = output / "decoded"
    raw_root.mkdir(parents=True, exist_ok=True)
    decoded_root.mkdir(parents=True, exist_ok=True)

    provenance = []
    for relative in REQUIRED_FILES:
        row = entries.get(relative)
        if row is None:
            raise RuntimeError(f"Required official CSV is absent from fingerprint manifest: {relative}")
        expected = str(row.get("sha", "")).lower()
        if not re.fullmatch(r"[0-9a-f]{40}", expected):
            raise RuntimeError(f"Invalid manifest SHA-1 for {relative}")

        url = f"{CDN}/{fingerprint}/{relative}"
        raw = extractor.fetch(url)
        actual = hashlib.sha1(raw).hexdigest()
        if actual != expected:
            raise RuntimeError(
                f"SHA-1 mismatch for {relative}: expected {expected}, got {actual}"
            )
        decoded = extractor.decode(raw)
        text = decoded.decode("utf-8-sig")

        raw_path = raw_root / (relative + ".bin")
        decoded_path = decoded_root / relative
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        decoded_path.parent.mkdir(parents=True, exist_ok=True)
        raw_path.write_bytes(raw)
        decoded_path.write_text(text, encoding="utf-8", newline="")

        provenance.append(
            {
                "file": relative,
                "url": url,
                "manifest_sha1": expected,
                "downloaded_sha1": actual,
                "sha1_verified": True,
                "raw_sha256": hashlib.sha256(raw).hexdigest(),
                "decoded_sha256": hashlib.sha256(decoded).hexdigest(),
                "raw_bytes": len(raw),
                "decoded_bytes": len(decoded),
            }
        )

    report = {
        "source": "Supercell official Clash of Clans CDN",
        "game_data_version": actual_version,
        "fingerprint": fingerprint,
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "files_verified": len(provenance),
        "files": provenance,
    }
    (output / "config-input-provenance.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
