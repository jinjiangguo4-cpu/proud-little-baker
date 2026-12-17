#!/usr/bin/env python3
"""Proud Little Baker: one image of a friendly robot baking bread.

The picture shipped in this repository (picture.jpg, 1024x1024) shows a
tiny, earnest kitchen robot dusted in flour, standing on a wooden counter
with one foot heroically on a rolling pin, holding up a hilariously
lopsided sourdough loaf: one half ballooned into a golden dome, the other
collapsed into a pale, wrinkled, drooping flap. The robot, wearing a
flopped chef hat and a gingham apron with a flour handprint, beams with
pride, blissfully unaware of the mishap.

This program writes that picture to /output/entry.png (or to
$MAKEFUN_OUTPUT_DIR/entry.png when the variable is set), exactly as the
competition's program harness expects. The gate accepts a whole PNG or
JPEG of at most 1 MiB at 1024 by 1024 pixels; picture.jpg is a JPEG
within those caps, copied byte for byte, so every run is deterministic
and needs no network and no third-party packages.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "picture.jpg")
MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)


def jpeg_dimensions(data):
    """Return (width, height) parsed from a JPEG's start-of-frame marker."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        raise ValueError("picture.jpg is not a JPEG file")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no start-of-frame marker in picture.jpg")


def main():
    with open(PICTURE, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError("picture.jpg exceeds the 1 MiB gate cap")
    size = jpeg_dimensions(data)
    if size != EXPECTED_SIZE:
        raise ValueError("picture.jpg is %sx%s, expected 1024x1024" % size)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    # Write the validated bytes themselves (not a re-encode), so the
    # artifact the judge sees is byte-identical on every run.
    with open(out_path, "wb") as handle:
        handle.write(data)
    print("wrote %s (%d bytes, %dx%d JPEG)" % (out_path, len(data), size[0], size[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
