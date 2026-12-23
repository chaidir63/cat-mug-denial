#!/usr/bin/env python3
"""make.fun entry 'Who, Me? Coffee Paw Prints Lead to the Innocent Cat'.

Verifies the bundled 1024x1024 entry.png (signature, dimensions, sha256)
and copies it to the output directory.
"""

import hashlib
import os
import struct
import sys

EXPECTED_SHA256 = "7150cab6e69b2c92ff51a2fd0e125b4b4a1bbcccdde4fa6cf4d40cfe98f7592e"
MAX_SIZE = 1048576
EXPECTED_W, EXPECTED_H = 1024, 1024

# 8-byte PNG magic bytes
PNG_SIGNATURE = bytes([137, 80, 78, 71, 13, 10, 26, 10])


def main() -> None:
    # Locate entry.png next to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(script_dir, "entry.png")

    if not os.path.isfile(src):
        print("ERROR: entry.png not found next to main.py", file=sys.stderr)
        sys.exit(1)

    # 1. Check file size <= 1 MiB
    size = os.path.getsize(src)
    if size > MAX_SIZE:
        print(f"ERROR: file size {size} exceeds {MAX_SIZE} byte limit", file=sys.stderr)
        sys.exit(1)

    # 2. Read entire file and verify SHA-256
    with open(src, "rb") as fh:
        data = fh.read()

    sha = hashlib.sha256(data).hexdigest()
    if sha != EXPECTED_SHA256:
        print(f"ERROR: sha256 mismatch — got {sha}", file=sys.stderr)
        sys.exit(1)

    # 3. Verify PNG signature (8 bytes)
    if data[:8] != PNG_SIGNATURE:
        print("ERROR: invalid PNG signature", file=sys.stderr)
        sys.exit(1)

    # 4. Parse first chunk to extract IHDR width and height
    # Chunk layout: 4 bytes length (big-endian uint32)
    #               4 bytes type (ASCII)
    #               N bytes data
    #               4 bytes CRC
    if len(data) < 25:
        print("ERROR: file too short for IHDR chunk", file=sys.stderr)
        sys.exit(1)

    chunk_length = struct.unpack(">I", data[8:12])[0]
    chunk_type = data[12:16]

    if chunk_type != b"IHDR":
        print("ERROR: first chunk is not IHDR", file=sys.stderr)
        sys.exit(1)

    if chunk_length < 8:
        print("ERROR: IHDR chunk too short", file=sys.stderr)
        sys.exit(1)

    ihdr_data = data[16:16 + chunk_length]
    width, height = struct.unpack(">II", ihdr_data[:8])

    if width != EXPECTED_W or height != EXPECTED_H:
        print(f"ERROR: IHDR dimensions {width}x{height} != {EXPECTED_W}x{EXPECTED_H}", file=sys.stderr)
        sys.exit(1)

    # 5. Determine output directory
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)

    # 6. Copy byte-for-byte
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as fh:
        fh.write(data)

    print(f"Copied entry.png ({size} bytes) to {dst}")


if __name__ == "__main__":
    main()
