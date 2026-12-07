#!/usr/bin/env python3
"""Validate the bundled offline mechanics catalogue against the verified Supercell snapshot."""
from __future__ import annotations

import base64
import gzip
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ASSET_DIR = ROOT / "app/src/main/assets/supercell-mechanics"
SNAPSHOT_PATH = ROOT / "docs/COC_CURRENT_VERIFIED_SUPERCELL_SNAPSHOT.json"
PART_PATTERN = re.compile(r"mechanics-v(\d+\.\d+\.\d+)\.part-(\d{2})\.b64")


def fail(message: str) -> None:
    raise SystemExit("ERROR: " + message)


def main() -> int:
    snapshot = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    expected_version = str(snapshot.get("asset_version", "")).strip()
    expected_fingerprint = str(snapshot.get("fingerprint", "")).strip().lower()
    if snapshot.get("verification") != "PASS":
        fail("the pinned Supercell snapshot is not marked PASS")
    if not re.fullmatch(r"\d+\.\d+\.\d+", expected_version):
        fail("invalid version in the verified Supercell snapshot")
    if not re.fullmatch(r"[0-9a-f]{40}", expected_fingerprint):
        fail("invalid fingerprint in the verified Supercell snapshot")

    parts = sorted(
        (path for path in ASSET_DIR.iterdir() if PART_PATTERN.fullmatch(path.name)),
        key=lambda path: path.name,
    )
    if not parts:
        fail("no bundled Supercell mechanics asset parts were found")
    if len(parts) > 99:
        fail(f"unexpected number of asset parts: {len(parts)}")

    matches = [PART_PATTERN.fullmatch(path.name) for path in parts]
    versions = {match.group(1) for match in matches if match}
    indexes = [int(match.group(2)) for match in matches if match]
    if versions != {expected_version}:
        fail(f"asset part versions {sorted(versions)} do not match {expected_version}")
    if indexes != list(range(len(parts))):
        fail("asset parts are missing or not sequential from part-00")

    encoded = "".join(path.read_text(encoding="ascii").strip() for path in parts)
    try:
        compressed = base64.b64decode(encoded, validate=True)
        payload = json.loads(gzip.decompress(compressed))
    except (ValueError, OSError, json.JSONDecodeError) as error:
        fail(f"asset payload cannot be decoded: {error}")

    if payload.get("version") != expected_version:
        fail("payload version does not match the verified Supercell snapshot")
    if str(payload.get("fingerprint", "")).lower() != expected_fingerprint:
        fail("payload fingerprint does not match the verified Supercell snapshot")
    records = payload.get("records")
    if not isinstance(records, list) or len(records) < 9000:
        fail("mechanics record inventory is missing or unexpectedly small")
    if payload.get("record_count") != len(records):
        fail("payload record_count does not match the records array")

    field_value_count = 0
    attack_speed_count = 0
    linked_record_count = 0
    derived_record_count = 0
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            fail(f"record {index} is not an object")
        mechanics = record.get("m")
        links = record.get("k")
        derived = record.get("d")
        if not isinstance(mechanics, dict) or not mechanics:
            fail(f"record {index} has no mechanics fields")
        if not isinstance(links, dict) or not isinstance(derived, dict):
            fail(f"record {index} is missing linked or derived data")
        if not all(isinstance(key, str) and isinstance(value, str) for key, value in mechanics.items()):
            fail(f"record {index} does not preserve mechanics as raw strings")
        field_value_count += len(mechanics)
        attack_speed_count += sum(key in {"AttackSpeed", "AltAttackSpeed"} for key in mechanics)
        linked_record_count += any(bool(value) for value in links.values())
        derived_record_count += bool(derived)

    if field_value_count < 100000:
        fail(f"raw mechanics field-value count is unexpectedly small: {field_value_count}")
    if payload.get("mechanics_field_value_count") != field_value_count:
        fail("payload mechanics_field_value_count does not match the actual raw fields")
    if attack_speed_count < 1000:
        fail(f"AttackSpeed/AltAttackSpeed coverage is unexpectedly small: {attack_speed_count}")
    if payload.get("linked_record_count") != linked_record_count:
        fail("payload linked_record_count does not match the linked records")
    if payload.get("derived_record_count") != derived_record_count:
        fail("payload derived_record_count does not match the derived records")
    if linked_record_count == 0 or derived_record_count == 0:
        fail("the bundle contains no linked references or derived mechanics")
    field_metadata = payload.get("field_metadata")
    if not isinstance(field_metadata, list) or len(field_metadata) < 800:
        fail("official field metadata is missing or incomplete")
    metadata_keys = {
        (item.get("table"), item.get("field"))
        for item in field_metadata
        if isinstance(item, dict)
    }
    if len(metadata_keys) != len(field_metadata):
        fail("field metadata contains duplicate or malformed table/field entries")

    print(
        "Bundled Supercell mechanics validation passed: "
        f"version={expected_version}, records={len(records)}, "
        f"raw_values={field_value_count}, attack_speed_values={attack_speed_count}, "
        f"linked_records={linked_record_count}, derived_records={derived_record_count}, "
        f"field_metadata={len(field_metadata)}, asset_parts={len(parts)}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
