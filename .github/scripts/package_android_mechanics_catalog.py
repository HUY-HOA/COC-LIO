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
        })
        field_value_count += len(mechanics)

    if len(records) != len(entities):
        raise RuntimeError(f"Some atlas records have no mechanics fields: {len(records)}/{len(entities)}")
    if field_value_count < 100000:
        raise RuntimeError(f"Mechanics field-value count unexpectedly low: {field_value_count}")

    payload = {
        "version": version,
        "fingerprint": fingerprint,
        "source": atlas.get("source", "Supercell official Clash of Clans game asset CDN"),
        "records": records,
    }
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    compressed = gzip.compress(raw, compresslevel=9, mtime=0)
    encoded = base64.b64encode(compressed).decode("ascii")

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
