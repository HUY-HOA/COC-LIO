#!/usr/bin/env python3
"""Package the verified Supercell mechanics atlas as a compact Android asset."""
from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import json
import re
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atlas", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--chunk-size", type=int, default=12000)
    args = parser.parse_args()

    if args.chunk_size < 1024 or args.chunk_size > 48000:
        parser.error("--chunk-size must be between 1024 and 48000 characters")

    atlas = json.loads(Path(args.atlas).read_text(encoding="utf-8"))
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))

    version = str(manifest.get("version", "")).strip()
    fingerprint = str(manifest.get("sha", "")).strip().lower()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise RuntimeError(f"Invalid Supercell manifest version: {version!r}")
    if not re.fullmatch(r"[0-9a-f]{40}", fingerprint):
        raise RuntimeError("Invalid Supercell manifest fingerprint")
    if atlas.get("fingerprint") != fingerprint:
        raise RuntimeError("Atlas fingerprint does not match the official manifest")

    entities = atlas.get("entities")
    if not isinstance(entities, list) or len(entities) < 9000:
        raise RuntimeError(
            f"Mechanics atlas unexpectedly small: {len(entities) if isinstance(entities, list) else 'invalid'}"
        )
    if int(atlas.get("candidate_field_count", 0)) < 800:
        raise RuntimeError("Expanded mechanics field coverage is missing")

    records = []
    field_value_count = 0
    for entity in entities:
        mechanics = entity.get("mechanics") or {}
        if not mechanics:
            continue
        ids = entity.get("ids") or {}
        records.append({
            "t": entity.get("table", ""),
            "n": entity.get("name", ""),
            "g": ids.get("GlobalID", ""),
            "i": ids.get("TID", ""),
            "lf": entity.get("level_field") or "",
            "l": "" if entity.get("level") is None else str(entity.get("level")),
            "r": int(entity.get("source_row", -1)),
            "m": mechanics,
            "k": entity.get("links") or {},
            "d": entity.get("derived") or {},
        })
        field_value_count += len(mechanics)

    if len(records) != len(entities):
        raise RuntimeError(f"Some atlas records have no mechanics fields: {len(records)}/{len(entities)}")
    if field_value_count < 100000:
        raise RuntimeError(f"Mechanics field-value count unexpectedly low: {field_value_count}")

    field_metadata = atlas.get("field_metadata")
    if not isinstance(field_metadata, list) or len(field_metadata) < 800:
        raise RuntimeError("Official mechanics field metadata is incomplete")
    linked_record_count = sum(any(bool(value) for value in record["k"].values()) for record in records)
    derived_record_count = sum(bool(record["d"]) for record in records)
    payload = {
        "version": version,
        "fingerprint": fingerprint,
        "source": atlas.get("source", "Supercell official Clash of Clans game asset CDN"),
        "record_count": len(records),
        "mechanics_field_value_count": field_value_count,
        "linked_record_count": linked_record_count,
        "derived_record_count": derived_record_count,
        "field_metadata": field_metadata,
        "records": records,
    }
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    compressed = gzip.compress(raw, compresslevel=9, mtime=0)
    encoded = base64.b64encode(compressed).decode("ascii")
    round_trip = json.loads(gzip.decompress(base64.b64decode(encoded)))
    if round_trip.get("record_count") != len(records):
        raise RuntimeError("Android mechanics payload failed its record-count round trip")
    round_trip_records = round_trip.get("records", [])
    if len(round_trip_records) != len(records):
        raise RuntimeError("Android mechanics payload lost records during compression")
    if sum(len(record.get("m") or {}) for record in round_trip_records) != field_value_count:
        raise RuntimeError("Android mechanics payload lost raw field values")
    if not all(isinstance(record.get("k"), dict) and isinstance(record.get("d"), dict) for record in round_trip_records):
        raise RuntimeError("Android mechanics payload lost linked or derived mechanics data")
    actual_link_count = sum(any(bool(value) for value in (record.get("k") or {}).values()) for record in round_trip_records)
    actual_derived_count = sum(bool(record.get("d")) for record in round_trip_records)
    if actual_link_count != linked_record_count or actual_derived_count != derived_record_count:
        raise RuntimeError("Android mechanics payload changed relationship or derived-record counts during compression")

    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    pattern = re.compile(r"mechanics-v\d+\.\d+\.\d+\.part-\d{2}\.b64")
    for stale in output.iterdir():
        if stale.is_file() and pattern.fullmatch(stale.name):
            stale.unlink()

    chunks = [encoded[index:index + args.chunk_size] for index in range(0, len(encoded), args.chunk_size)]
    if len(chunks) > 99:
        raise RuntimeError(f"Too many Android asset parts: {len(chunks)}")
    for index, chunk in enumerate(chunks):
        destination = output / f"mechanics-v{version}.part-{index:02d}.b64"
        destination.write_text(chunk + "\n", encoding="ascii")

    print(json.dumps({
        "version": version,
        "fingerprint": fingerprint,
        "record_count": len(records),
        "mechanics_field_value_count": field_value_count,
        "field_metadata_count": len(field_metadata),
        "linked_record_count": linked_record_count,
        "derived_record_count": derived_record_count,
        "json_bytes": len(raw),
        "gzip_bytes": len(compressed),
        "gzip_sha256": hashlib.sha256(compressed).hexdigest(),
        "base64_characters": len(encoded),
        "chunk_size": args.chunk_size,
        "chunk_count": len(chunks),
        "output_dir": str(output),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
