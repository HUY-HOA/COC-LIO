#!/usr/bin/env python3
"""Create a temporary SC v6-to-v5-header compatibility view without changing payload bytes."""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path

ZSTD_MAGIC = bytes.fromhex("28b52ffd")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()

    source = Path(args.input)
    raw = source.read_bytes()
    if len(raw) < 16 or raw[:2] != b"SC":
        raise RuntimeError("Source is not a valid SC container.")

    version = struct.unpack_from("<I", raw, 2)[0]
    if version == 5:
        output_bytes = raw
        report = {
            "source_file": str(source),
            "source_version": 5,
            "compatibility_action": "copied_unchanged",
            "source_sha256": hashlib.sha256(raw).hexdigest(),
            "parser_input_sha256": hashlib.sha256(output_bytes).hexdigest(),
            "payload_bytes_identical": True,
        }
    elif version == 6:
        reserved = raw[6:8]
        if reserved != b"\x00\x00":
            raise RuntimeError(
                f"SC v6 header extension bytes are not the known zero-value form: {reserved.hex()}"
            )
        fd_size = struct.unpack_from("<I", raw, 8)[0]
        descriptor_start = 12
        payload_start = descriptor_start + fd_size
        if fd_size < 8 or payload_start >= len(raw):
            raise RuntimeError(
                f"Invalid SC v6 FileDescriptor size {fd_size} for {len(raw)}-byte file."
            )
        root_offset = struct.unpack_from("<I", raw, descriptor_start)[0]
        if root_offset < 4 or root_offset >= fd_size:
            raise RuntimeError(f"Invalid FlatBuffer root offset: {root_offset}")
        if raw[payload_start:payload_start + 4] != ZSTD_MAGIC:
            raise RuntimeError(
                "SC v6 payload does not begin with the expected Zstandard frame; refusing header normalization."
            )

        descriptor = raw[descriptor_start:payload_start]
        payload = raw[payload_start:]
        output_bytes = b"SC" + struct.pack("<I", 5) + struct.pack("<I", fd_size) + descriptor + payload
        # The original FlatBuffer and compressed inner payload are retained byte-for-byte.
        normalized = Path(args.output)
        normalized.parent.mkdir(parents=True, exist_ok=True)
        normalized.write_bytes(output_bytes)
        if output_bytes[10:10 + fd_size] != descriptor:
            raise RuntimeError("FileDescriptor changed during compatibility preparation.")
        if output_bytes[10 + fd_size:] != payload:
            raise RuntimeError("Compressed payload changed during compatibility preparation.")

        report = {
            "source_file": str(source),
            "source_version": 6,
            "source_sha1": hashlib.sha1(raw).hexdigest(),
            "source_sha256": hashlib.sha256(raw).hexdigest(),
            "header_extension_hex": reserved.hex(),
            "file_descriptor_offset_source": descriptor_start,
            "file_descriptor_size": fd_size,
            "file_descriptor_sha256": hashlib.sha256(descriptor).hexdigest(),
            "flatbuffer_root_offset": root_offset,
            "compressed_payload_offset_source": payload_start,
            "compressed_payload_size": len(payload),
            "compressed_payload_magic": raw[payload_start:payload_start + 4].hex(),
            "compatibility_action": "temporary_header_repack_only_for_sc5_parser_probe",
            "parser_input_version_field": 5,
            "parser_input_sha256": hashlib.sha256(output_bytes).hexdigest(),
            "payload_bytes_identical": output_bytes[10 + fd_size:] == payload,
            "source_file_modified": False,
            "warning": (
                "This is not a full SC v6 conversion. It is an isolated parser-compatibility probe: "
                "the original SC v6 file remains unchanged; the FlatBuffer descriptor and Zstandard "
                "payload are copied unchanged. Successful rendering is still required before relying on it."
            ),
        }
    else:
        raise RuntimeError(f"Unsupported SC version {version}; no format conversion attempted.")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(output_bytes)
    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(args.report).write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
