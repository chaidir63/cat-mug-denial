"""Who, Me? Coffee Paw Prints Lead to the Innocent Cat.

One square picture for the make.fun bounty "The Cat Clearly Did Not
Knock Over That Mug". The picture ships in this repository as
entry.png (1024x1024): a chubby orange tabby sitting primly on a
kitchen floor, wide innocent eyes up at the camera, beside a red
coffee mug knocked on its side with coffee spilled across the wood.
A tiny trail of coffee paw prints leads from the puddle straight to
the cat's neatly placed front paws, one of them faintly stained.

This program copies that fixed picture to /output/entry.png.
Standard library only, no network, no randomness: the output is
byte-identical on every run, and the copy is verified against the
gate (whole PNG, 1024x1024, at most 1 MiB) before exiting.
"""
import hashlib
import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")
MAX_BYTES = 1_048_576  # 1 MiB gate cap
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_SHA256 = "7150cab6e69b2c92ff51a2fd0e125b4b4a1bbcccdde4fa6cf4d40cfe98f7592e"


def check_png(path):
    """Return (width, height, byte size); raise if the gate would fail."""
    with open(path, "rb") as handle:
        head = handle.read(24)
    if len(head) < 24 or head[:8] != PNG_MAGIC:
        raise SystemExit("entry.png is not a whole PNG")
    width, height = struct.unpack(">II", head[16:24])
    size = os.path.getsize(path)
    if (width, height) != (1024, 1024):
        raise SystemExit(f"entry.png is {width}x{height}, gate wants 1024x1024")
    if size > MAX_BYTES:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB gate cap")
    with open(path, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit("entry.png digest drifted from the audited picture")
    return width, height, size


def main():
    width, height, size = check_png(SOURCE)
    # The grader hands us /output; MAKEFUN_OUTPUT_DIR only redirects
    # local test runs so they never touch the real output mount.
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    out_width, out_height, out_size = check_png(OUTPUT)
    assert (out_width, out_height, out_size) == (width, height, size), (
        "copied picture differs from the audited source"
    )
    print(f"entry.png: {width}x{height}, {size} bytes, within the 1 MiB cap")


if __name__ == "__main__":
    main()
