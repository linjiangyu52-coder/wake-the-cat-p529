#!/usr/bin/env python3
"""If You Can't Wake Them — entry for make.fun 'World's Worst Alarm Clock: Wake the Cat'.

The tiny twin-bell alarm clock tried everything, spilled its coffee, and
finally surrendered: it is fast asleep against the huge orange cat's belly,
one paw draped over it, tail tip for a blanket. Both nap on.

This program validates the bundled picture (a whole JPEG, at most 1 MiB,
1024x1024 — the gate accepts PNG or JPEG bytes) and writes it to
/output/entry.png. Standard library only, no network.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "cat.jpg")
DEST = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
MAX_BYTES = 1024 * 1024
EXPECTED = (1024, 1024)


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) from the JPEG SOF0/SOF2 segment."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    raise ValueError("no SOF segment found")


def main() -> int:
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    if not (data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")):
        print("cat.jpg is not a whole JPEG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"cat.jpg is {len(data)} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    size = jpeg_size(data)
    if size != EXPECTED:
        print(f"cat.jpg is {size[0]}x{size[1]}, expected 1024x1024", file=sys.stderr)
        return 1
    parent = os.path.dirname(DEST)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(DEST, "wb") as fh:
        fh.write(data)
    print(f"wrote {DEST}: {size[0]}x{size[1]} JPEG, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
