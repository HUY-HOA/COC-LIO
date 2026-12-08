#!/usr/bin/env python3
"""Decode standalone Supercell SCTX ASTC textures into PNG for the offline pack.

This intentionally supports only the ASTC texture formats used by the official
Clash of Clans hero-skin icon files. It parses the size-prefixed FlatBuffer
header and mip-map records, honours the SCTX Zstandard/padding flags, and
rejects unknown formats or ambiguous dimensions rather than guessing.
"""

from __future__ import annotations

import io
import struct

import texture2ddecoder
import zstandard
from PIL import Image


ASTC_BLOCKS = {
    186: (4, 4), 187: (5, 4), 188: (5, 5), 189: (6, 5), 190: (6, 6),
    192: (8, 5), 193: (8, 6), 194: (8, 8), 195: (10, 5), 196: (10, 6),
    197: (10, 8), 198: (10, 10), 199: (12, 10), 200: (12, 12),
    204: (4, 4), 205: (5, 4), 206: (5, 5), 207: (6, 5), 208: (6, 6),
    210: (8, 5), 211: (8, 6), 212: (8, 8), 213: (10, 5), 214: (10, 6),
    215: (10, 8), 216: (10, 10), 217: (12, 10), 218: (12, 12),
}

MAX_TEXTURE_BYTES = 32 * 1024 * 1024
MAX_DIMENSION = 4096


def _u16(data: bytes, offset: int) -> int:
    if offset < 0 or offset + 2 > len(data):
        raise ValueError("SCTX field exceeds buffer bounds (u16)")
    return struct.unpack_from("<H", data, offset)[0]


def _u32(data: bytes, offset: int) -> int:
    if offset < 0 or offset + 4 > len(data):
        raise ValueError("SCTX field exceeds buffer bounds (u32)")
    return struct.unpack_from("<I", data, offset)[0]


def _i32(data: bytes, offset: int) -> int:
    if offset < 0 or offset + 4 > len(data):
        raise ValueError("SCTX field exceeds buffer bounds (i32)")
    return struct.unpack_from("<i", data, offset)[0]


def _table_field(data: bytes, field_index: int, fmt: str, default=None):
    """Read one scalar field from a FlatBuffers table by schema field index."""
    if len(data) < 8:
        raise ValueError("FlatBuffer table is truncated")
    table = _u32(data, 0)
    if table + 4 > len(data):
        raise ValueError("FlatBuffer root table offset is invalid")
    vtable = table - _i32(data, table)
    vtable_size = _u16(data, vtable)
    entry = vtable + 4 + field_index * 2
    if entry + 2 > vtable + vtable_size:
        return default
    relative = _u16(data, entry)
    if relative == 0:
        return default
    size = struct.calcsize(fmt)
    return struct.unpack_from(fmt, data, table + relative)[0] if table + relative + size <= len(data) else default


def _read_size_prefixed_record(data: bytes, offset: int, label: str) -> tuple[bytes, int]:
    size = _u32(data, offset)
    start = offset + 4
    end = start + size
    if size < 8 or end > len(data):
        raise ValueError(f"Invalid {label} size-prefixed FlatBuffer")
    return data[start:end], end


def decode_official_sctx_icon(payload: bytes) -> bytes:
    """Decode one official .sctx skin-icon payload to a validated PNG byte string."""
    if len(payload) < 32:
        raise ValueError("SCTX file is too small")

    # SupercellTexture writes a size-prefixed Header FlatBuffer first.
    header, cursor = _read_size_prefixed_record(payload, 0, "SCTX header")
    if header[4:8] != b"SCTX":
        raise ValueError("SCTX Header FlatBuffer identifier is missing")

    pixel_type = _table_field(header, 1, "<I")
    width = _table_field(header, 2, "<H")
    height = _table_field(header, 3, "<H")
    levels_count = _table_field(header, 4, "<B", 1)
    flags = _table_field(header, 6, "<I", 0)
    texture_length = _table_field(header, 7, "<i")

    if not isinstance(pixel_type, int) or pixel_type not in ASTC_BLOCKS:
        raise ValueError(f"Unsupported SCTX pixel type: {pixel_type!r}")
    if not isinstance(width, int) or not isinstance(height, int):
        raise ValueError("SCTX dimensions are missing")
    if not (1 <= width <= MAX_DIMENSION and 1 <= height <= MAX_DIMENSION):
        raise ValueError(f"Unreasonable SCTX dimensions: {width}x{height}")
    if not isinstance(levels_count, int) or not 1 <= levels_count <= 16:
        raise ValueError(f"Invalid SCTX mip-map count: {levels_count!r}")
    if not isinstance(texture_length, int) or not 1 <= texture_length <= MAX_TEXTURE_BYTES:
        raise ValueError(f"Invalid SCTX texture length: {texture_length!r}")

    # Mip-map records are also size-prefixed FlatBuffers, inside a length block.
    mipmaps_length = _u32(payload, cursor)
    mipmaps_start = cursor + 4
    mipmaps_end = mipmaps_start + mipmaps_length
    if mipmaps_end > len(payload):
        raise ValueError("SCTX mip-map block exceeds file size")

    mipmaps = []
    mip_cursor = mipmaps_start
    for _ in range(levels_count):
        mip, mip_cursor = _read_size_prefixed_record(payload, mip_cursor, "SCTX mip-map")
        mip_width = _table_field(mip, 0, "<H")
        mip_height = _table_field(mip, 1, "<H")
        mip_offset = _table_field(mip, 2, "<I", 0)
        if not isinstance(mip_width, int) or not isinstance(mip_height, int):
            raise ValueError("SCTX mip-map dimensions are missing")
        if not isinstance(mip_offset, int):
            raise ValueError("SCTX mip-map offset is invalid")
        mipmaps.append((mip_width, mip_height, mip_offset))

    if mip_cursor > mipmaps_end or any(payload[mip_cursor:mipmaps_end]):
        raise ValueError("SCTX mip-map records do not match their declared block length")
    if not mipmaps:
        raise ValueError("SCTX has no mip-map records")
    if mipmaps[0][0:2] != (width, height):
        raise ValueError(
            f"SCTX header/mip-map size mismatch: {width}x{height} vs "
            f"{mipmaps[0][0]}x{mipmaps[0][1]}"
        )

    # TextureFlags are bit flags: use_compression = bit 0, use_padding = bit 3.
    data_offset = mipmaps_end
    if flags & (1 << 3):
        data_offset = (data_offset + 15) & ~15
    if data_offset > len(payload):
        raise ValueError("SCTX texture data offset exceeds file size")

    stored_data = payload[data_offset:]
    if flags & (1 << 0):
        try:
            texture_data = zstandard.ZstdDecompressor().decompress(
                stored_data, max_output_size=MAX_TEXTURE_BYTES
            )
        except Exception as exc:
            raise ValueError(f"Could not decompress SCTX Zstandard payload: {exc}") from exc
    else:
        texture_data = stored_data

    if len(texture_data) != texture_length:
        raise ValueError(
            f"SCTX texture length mismatch: expected {texture_length}, got {len(texture_data)}"
        )

    block_width, block_height = ASTC_BLOCKS[pixel_type]
    mip_width, mip_height, mip_offset = mipmaps[0]
    if mip_offset < 0 or mip_offset >= len(texture_data):
        raise ValueError("SCTX base mip-map offset is outside the texture data")
    astc_length = (
        ((mip_width + block_width - 1) // block_width)
        * ((mip_height + block_height - 1) // block_height)
        * 16
    )
    astc_data = texture_data[mip_offset:mip_offset + astc_length]
    if len(astc_data) != astc_length:
        raise ValueError("SCTX base mip-map ASTC payload is truncated")

    try:
        # texture2ddecoder returns BGRA byte order; Pillow converts it to RGBA.
        bgra = texture2ddecoder.decode_astc(
            astc_data, mip_width, mip_height, block_width, block_height
        )
        if len(bgra) != mip_width * mip_height * 4:
            raise ValueError("ASTC decoder returned an unexpected pixel buffer size")
        image = Image.frombytes("RGBA", (mip_width, mip_height), bgra, "raw", "BGRA")
        output = io.BytesIO()
        image.save(output, format="PNG", optimize=True)
        png = output.getvalue()
        check = Image.open(io.BytesIO(png))
        check.load()
        if check.size != (width, height):
            raise ValueError("Decoded SCTX icon dimensions changed unexpectedly")
        return png
    except Exception as exc:
        raise ValueError(f"ASTC texture decode failed: {exc}") from exc
