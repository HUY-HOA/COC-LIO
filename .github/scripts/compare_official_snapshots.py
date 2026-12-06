#!/usr/bin/env python3
"""Compare two verified official Supercell Clash of Clans CSV snapshots."""
from __future__ import annotations
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

def load_jsonl(path: Path) -> dict:
    result = {}
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            ordinal = row.get("entity_row_ordinal")
            if ordinal is None:
                ordinal = row.get("source_row")
            key = (
                row.get("table") or "",
                row.get("section") or "",
                row.get("entity") or "",
                str(ordinal or "")
            )
            if key in result:
                raise RuntimeError(f"Duplicate record key: {key}")
            result[key] = row
    return result

def load_provenance(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    files = data.get("files", [])
    verified = {row["file"]: row for row in files if row.get("sha1_verified") is True}
    if len(files) < 100 or len(verified) != len(files) or data.get("failures"):
        raise RuntimeError(f"Snapshot is incomplete or has unverified CSVs: {len(verified)}/{len(files)}")
    return data, verified

def diff_records(old_records: dict, new_records: dict):
    added, removed, changed = [], [], []
    old_keys, new_keys = set(old_records), set(new_records)
    for key in sorted(new_keys - old_keys):
        row = new_records[key]
        added.append({
            "table": key[0], "section": key[1], "entity": key[2],
            "entity_row_ordinal": key[3], "source_row": row.get("source_row", "")
        })
    for key in sorted(old_keys - new_keys):
        row = old_records[key]
        removed.append({
            "table": key[0], "section": key[1], "entity": key[2],
            "entity_row_ordinal": key[3], "source_row": row.get("source_row", "")
        })
    for key in sorted(old_keys & new_keys):
        old_fields = old_records[key].get("effective_fields") or {}
        new_fields = new_records[key].get("effective_fields") or {}
        for field in sorted(set(old_fields) | set(new_fields)):
            old_value = old_fields.get(field, "")
            new_value = new_fields.get(field, "")
            if str(old_value) != str(new_value):
                changed.append({
                    "table": key[0], "section": key[1], "entity": key[2],
                    "entity_row_ordinal": key[3], "field": field,
                    "old_value": str(old_value), "new_value": str(new_value),
                    "change": "field_added" if field not in old_fields else (
                        "field_removed" if field not in new_fields else "value_changed"
                    )
                })
    return added, removed, changed

def diff_files(old_files: dict, new_files: dict):
    rows = []
    for filename in sorted(set(old_files) | set(new_files)):
        old = old_files.get(filename, {}).get("downloaded_sha1", "")
        new = new_files.get(filename, {}).get("downloaded_sha1", "")
        if not old:
            status = "file_added"
        elif not new:
            status = "file_removed_from_snapshot"
        elif old != new:
            status = "file_hash_changed"
        else:
            continue
        rows.append({"file": filename, "old_sha1": old, "new_sha1": new, "change": status})
    return rows

def write_csv(path: Path, rows: list[dict], columns: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

def self_test() -> int:
    old = {
        ("logic/a.csv", "", "Tower", "1"): {
            "table": "logic/a.csv", "entity": "Tower", "entity_row_ordinal": 1,
            "effective_fields": {"HP": "100", "DPS": "10"}
        }
    }
    new = {
        ("logic/a.csv", "", "Tower", "1"): {
            "table": "logic/a.csv", "entity": "Tower", "entity_row_ordinal": 1,
            "effective_fields": {"HP": "120", "DPS": "10", "Range": "5"}
        },
        ("logic/a.csv", "", "New Tower", "1"): {
            "table": "logic/a.csv", "entity": "New Tower", "entity_row_ordinal": 1,
            "effective_fields": {"HP": "200"}
        }
    }
    added, removed, changed = diff_records(old, new)
    assert len(added) == 1 and added[0]["entity"] == "New Tower"
    assert len(removed) == 0
    assert {(row["field"], row["change"]) for row in changed} == {
        ("HP", "value_changed"), ("Range", "field_added")
    }
    old_files = {"logic/a.csv": {"downloaded_sha1": "old"}, "logic/b.csv": {"downloaded_sha1": "gone"}}
    new_files = {"logic/a.csv": {"downloaded_sha1": "new"}, "logic/c.csv": {"downloaded_sha1": "added"}}
    file_diff = diff_files(old_files, new_files)
    assert {row["change"] for row in file_diff} == {"file_hash_changed", "file_removed_from_snapshot", "file_added"}
    print("Snapshot diff self-test passed: added/removed records, field changes and source-file hash changes.")
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--old-catalog-dir")
    parser.add_argument("--new-catalog-dir")
    parser.add_argument("--old-provenance")
    parser.add_argument("--new-provenance")
    parser.add_argument("--output-dir")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    required = (args.old_catalog_dir, args.new_catalog_dir, args.old_provenance, args.new_provenance, args.output_dir)
    if not all(required):
        parser.error("normal mode requires both catalog dirs, both provenance files and output dir")

    old_provenance, old_files = load_provenance(Path(args.old_provenance))
    new_provenance, new_files = load_provenance(Path(args.new_provenance))
    old_fingerprint = old_provenance.get("fingerprint")
    new_fingerprint = new_provenance.get("fingerprint")
    if not old_fingerprint or not new_fingerprint or old_fingerprint == new_fingerprint:
        raise RuntimeError("Old and new fingerprints must both exist and be different.")

    old_records = load_jsonl(Path(args.old_catalog_dir) / "all-config-records.jsonl")
    new_records = load_jsonl(Path(args.new_catalog_dir) / "all-config-records.jsonl")
    added, removed, changed = diff_records(old_records, new_records)
    file_changes = diff_files(old_files, new_files)
    counts = Counter(row["change"] for row in changed)
    file_counts = Counter(row["change"] for row in file_changes)

    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "snapshot-added-records.csv", added,
              ["table", "section", "entity", "entity_row_ordinal", "source_row"])
    write_csv(output / "snapshot-removed-records.csv", removed,
              ["table", "section", "entity", "entity_row_ordinal", "source_row"])
    write_csv(output / "snapshot-field-changes.csv", changed,
              ["table", "section", "entity", "entity_row_ordinal", "field", "old_value", "new_value", "change"])
    write_csv(output / "snapshot-source-file-changes.csv", file_changes,
              ["file", "old_sha1", "new_sha1", "change"])

    summary = {
        "old_fingerprint": old_fingerprint,
        "new_fingerprint": new_fingerprint,
        "old_verified_csv_count": len(old_files),
        "new_verified_csv_count": len(new_files),
        "old_record_count": len(old_records),
        "new_record_count": len(new_records),
        "added_record_count": len(added),
        "removed_record_count": len(removed),
        "changed_field_count": len(changed),
        "field_change_types": dict(counts),
        "source_file_change_count": len(file_changes),
        "source_file_change_types": dict(file_counts),
        "interpretation_policy": (
            "Diff describes changes between two SHA-1-verified CDN asset snapshots only. "
            "A missing asset row does not prove the entity was removed from live gameplay. "
            "entity_row_ordinal is source order within one entity block; inserted rows can shift later ordinals."
        )
    }
    (output / "snapshot-diff-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# Official Supercell snapshot comparison", "",
        f"- Old fingerprint: {old_fingerprint}",
        f"- New fingerprint: {new_fingerprint}",
        f"- Verified CSVs: old {len(old_files)}, new {len(new_files)}",
        f"- Record snapshots: old {len(old_records)}, new {len(new_records)}",
        f"- Added records: {len(added)}",
        f"- Removed records from the new asset snapshot: {len(removed)}",
        f"- Changed/added/removed field values: {len(changed)}",
        f"- CSV file hash changes/additions/removals: {len(file_changes)}", "",
        "## Output files", "",
        "- snapshot-source-file-changes.csv: official CSV files with changed SHA-1 or presence.",
        "- snapshot-field-changes.csv: per-entity, per-field raw-value differences.",
        "- snapshot-added-records.csv and snapshot-removed-records.csv: row-level presence changes.",
        "", "## Interpretation limits", "",
        "This compares official CDN configuration snapshots, not live server state or battle behavior.",
        "An asset missing from a later snapshot is not proof that its entity was removed from the game.",
        "Entity row ordinals are source-order keys; inserted rows may shift subsequent ordinals and should be reviewed alongside source CSV hashes.",
        ""
    ]
    (output / "REPORT_SNAPSHOT_DIFF.md").write_text("\n".join(lines), encoding="utf-8")
    print(
        f"Snapshot comparison: {old_fingerprint[:8]} -> {new_fingerprint[:8]}; "
        f"added={len(added)} removed={len(removed)} changed_fields={len(changed)} source_files={len(file_changes)}"
    )
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
