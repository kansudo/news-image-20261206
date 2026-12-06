#!/usr/bin/env python3
"""news-image-20261206 entry program.

The front page for Sunday 6 December 2026 is drawn in advance by
draw_image.py and shipped in this repository as image.png. This program
simply places that finished page where the grader expects it:
$MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png when the variable
is not set).

It does no network access and reads nothing outside this repository.
After copying it checks the result twice over: the bytes written must
match the bundled file exactly, and the file must satisfy the gate
limits (a whole PNG, at most 1 MiB, 1024 by 1024 pixels).
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def png_dimensions(data):
    """Return (width, height) from a PNG's IHDR chunk, or None."""
    if len(data) < 33 or data[:8] != PNG_SIGNATURE:
        return None
    chunk_len, chunk_type = struct.unpack(">I4s", data[8:16])
    if chunk_type != b"IHDR" or chunk_len != 13:
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def png_is_whole(data):
    """True when the file ends with a complete IEND chunk."""
    return len(data) >= 20 and data[-12:] == b"\x00\x00\x00\x00IEND\xaeB`\x82"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "image.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(source):
        fail(f"bundled image not found: {source}")
    with open(source, "rb") as handle:
        original = handle.read()

    if len(original) > MAX_BYTES:
        fail(f"bundled image is {len(original)} bytes, over the 1 MiB limit")
    size = png_dimensions(original)
    if size is None:
        fail("bundled image is not a well-formed PNG")
    if not png_is_whole(original):
        fail("bundled image is truncated: no complete IEND chunk")
    if size != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail(f"bundled image is {size[0]}x{size[1]}, expected "
             f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, target)

    with open(target, "rb") as handle:
        written = handle.read()
    if written != original:
        fail("written file differs from the bundled image")
    digest = hashlib.sha256(written).hexdigest()
    print(f"wrote {target} ({len(written)} bytes, "
          f"{size[0]}x{size[1]}, sha256 {digest})")


if __name__ == "__main__":
    main()
