from __future__ import annotations

import gzip
import importlib.util
import random
import struct
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("create_lio_delta.py")
SPEC = importlib.util.spec_from_file_location("create_lio_delta", MODULE_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Unable to load create_lio_delta.py")
DELTA = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(DELTA)


class DeltaGeneratorCompatibilityTest(unittest.TestCase):
    def test_literal_records_never_exceed_android_decoder_limit(self) -> None:
        with tempfile.TemporaryDirectory(prefix="lio-delta-test-") as directory:
            root = Path(directory)
            old_path = root / "old.apk"
            new_path = root / "new.apk"
            patch_path = root / "update.lio.gz"
            result_path = root / "rebuilt.apk"

            # Make the target unrelated to the source so the output contains
            # a long sequence of literal records, including a final partial chunk.
            old_path.write_bytes(b"\x00" * (512 * 1024))
            target = random.Random(20261127).randbytes(768 * 1024 + 731)
            new_path.write_bytes(target)

            DELTA.build_patch(old_path, new_path, patch_path)

            literal_lengths: list[int] = []
            with gzip.open(patch_path, "rb") as patch:
                self.assertEqual(patch.read(len(DELTA.MAGIC)), DELTA.MAGIC)
                declared_size = struct.unpack(">Q", patch.read(8))[0]
                self.assertEqual(declared_size, len(target))

                while True:
                    tag = patch.read(1)
                    self.assertEqual(len(tag), 1, "delta terminator is missing")
                    operation = tag[0]
                    if operation == DELTA.END:
                        break
                    if operation == DELTA.COPY:
                        record = patch.read(12)
                        self.assertEqual(len(record), 12)
                    elif operation == DELTA.DATA:
                        record = patch.read(4)
                        self.assertEqual(len(record), 4)
                        length = struct.unpack(">I", record)[0]
                        literal_lengths.append(length)
                        self.assertGreater(length, 0)
                        self.assertLessEqual(length, DELTA.MAX_DATA_RECORD_BYTES)
                        self.assertEqual(len(patch.read(length)), length)
                    else:
                        self.fail(f"unknown delta operation: {operation}")

                self.assertEqual(patch.read(1), b"", "trailing data after delta terminator")

            self.assertTrue(literal_lengths, "fixture should contain literal data")
            DELTA.apply_patch(old_path, patch_path, result_path)
            self.assertEqual(result_path.read_bytes(), target)
            self.assertEqual(DELTA.sha256(result_path), DELTA.sha256(new_path))


if __name__ == "__main__":
    unittest.main()
