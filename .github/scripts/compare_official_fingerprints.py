#!/usr/bin/env python3
"""Compare the user-uploaded APK fingerprint against the pinned official CDN snapshot."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def load(path: Path) -> tuple[dict, bytes]:
    raw = path.read_bytes()
    return json.loads(raw.decode("utf-8")), raw


def file_map(document: dict, label: str) -> dict[str, dict]:
    rows = document.get("files")
    if not isinstance(rows, list):
        raise ValueError(f"{label}: files is not a list")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("file"), str):
            raise ValueError(f"{label}: malformed file entry")
        name = row["file"]
        if name in result:
            raise ValueError(f"{label}: duplicate embedded path {name}")
        sha = row.get("sha")
        if not isinstance(sha, str) or len(sha) != 40:
            raise ValueError(f"{label}: invalid SHA-1 for {name}")
        result[name] = row
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--original", required=True)
    ap.add_argument("--cdn", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    original, original_bytes = load(Path(args.original))
    cdn, cdn_bytes = load(Path(args.cdn))
    original_sha = str(original.get("sha", "")).lower()
    cdn_sha = str(cdn.get("sha", "")).lower()
    if len(original_sha) != 40 or len(cdn_sha) != 40:
        raise RuntimeError("One or both fingerprint SHA fields are invalid")

    original_files = file_map(original, "original APK fingerprint")
    cdn_files = file_map(cdn, "official CDN fingerprint")
    original_paths, cdn_paths = set(original_files), set(cdn_files)
    missing_from_cdn = sorted(original_paths - cdn_paths)
    added_in_cdn = sorted(cdn_paths - original_paths)

    hash_differences = []
    full_record_differences = []
    for path in sorted(original_paths & cdn_paths):
        left, right = original_files[path], cdn_files[path]
        if left.get("sha", "").lower() != right.get("sha", "").lower():
            hash_differences.append({
                "file": path,
                "original_sha1": left.get("sha"),
                "cdn_sha1": right.get("sha"),
            })
        if left != right:
            full_record_differences.append(path)

    top_metadata_original = {k: v for k, v in original.items() if k not in {"version", "files"}}
    top_metadata_cdn = {k: v for k, v in cdn.items() if k not in {"version", "files"}}
    metadata_matches = top_metadata_original == top_metadata_cdn
    rows_exact = (
        original.get("files") == cdn.get("files")
        and not missing_from_cdn
        and not added_in_cdn
        and not hash_differences
    )
    fingerprint_sha_matches = original_sha == cdn_sha
    manifest_identical = rows_exact and metadata_matches and fingerprint_sha_matches

    report = {
        "schema_version": 1,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": {
            "original": str(Path(args.original)),
            "cdn": str(Path(args.cdn)),
        },
        "original_apk_snapshot": {
            "version": original.get("version"),
            "fingerprint_sha1": original_sha,
            "file_count": len(original_files),
            "defer_count": sum(row.get("defer") is True for row in original_files.values()),
            "raw_json_sha256": hashlib.sha256(original_bytes).hexdigest(),
        },
        "official_cdn_snapshot": {
            "version": cdn.get("version"),
            "fingerprint_sha1": cdn_sha,
            "file_count": len(cdn_files),
            "defer_count": sum(row.get("defer") is True for row in cdn_files.values()),
            "raw_json_sha256": hashlib.sha256(cdn_bytes).hexdigest(),
        },
        "comparison": {
            "fingerprint_sha1_matches": fingerprint_sha_matches,
            "path_sets_identical": not missing_from_cdn and not added_in_cdn,
            "file_record_lists_exactly_identical_including_order": original.get("files") == cdn.get("files"),
            "all_file_sha1_values_match": not hash_differences,
            "all_file_records_match_including_defer_flags": not full_record_differences,
            "top_level_metadata_matches_except_version_and_files": metadata_matches,
            "missing_from_cdn_count": len(missing_from_cdn),
            "added_in_cdn_count": len(added_in_cdn),
            "sha1_difference_count": len(hash_differences),
            "full_record_difference_count": len(full_record_differences),
            "missing_from_cdn_sample": missing_from_cdn[:25],
            "added_in_cdn_sample": added_in_cdn[:25],
            "sha1_differences_sample": hash_differences[:25],
            "full_record_differences_sample": full_record_differences[:25],
            "asset_manifest_identical": manifest_identical,
            "version_label_matches": original.get("version") == cdn.get("version"),
            "client_runtime_identity": "NOT_PROVEN",
            "conclusion": (
                "The complete asset fingerprint manifests are identical, but their version labels differ. "
                "This proves the listed asset paths, SHA-1 values and defer flags are the same; it does not "
                "prove the APK binaries, game runtime, server behavior or gameplay version are identical."
                if manifest_identical and original.get("version") != cdn.get("version")
                else "The snapshots are not fully identical; inspect the file-level differences before using the CDN snapshot."
            ),
        },
        "status": "PARTIAL" if manifest_identical else "UNRESOLVED",
    }

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    return 0 if manifest_identical else 1


if __name__ == "__main__":
    raise SystemExit(main())
