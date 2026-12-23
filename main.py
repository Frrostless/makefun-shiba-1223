"""Do Not Disturb the Pour — entry for Shiba Barista Latte Art Sprint.

Writes the bundled picture to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png when the variable is unset).
The picture is a 1024x1024 JPEG, within the 1 MiB gate.
Champion scene: the focused pour lands as a tiny Shiba face in the cup.
"""

import os
import shutil
import struct
import sys

TITLE = "Do Not Disturb the Pour"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_size(data):
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    raise ValueError("no JPEG frame header found")


def image_size(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        return jpeg_size(data)
    raise ValueError("picture is neither PNG nor JPEG")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "artifact.jpg")
    with open(source, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        sys.exit(f"picture is {len(data)} bytes, over the {MAX_BYTES} gate")
    size = image_size(data)
    if size != EXPECTED:
        sys.exit(f"picture is {size[0]}x{size[1]}, expected 1024x1024")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, dest)
    print(f"{TITLE}: wrote {dest} ({len(data)} bytes, 1024x1024)")


if __name__ == "__main__":
    main()
