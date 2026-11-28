#!/usr/bin/env python3
"""news-image-20261128 entrypoint.

Writes the entry image shipped beside this file to the directory
make.fun grades. Standard library only, no network, deterministic: the
same bytes out on every run. The image itself is drawn by render.py
(kept out of the repo); this file only carries it to the output.
"""
import os
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
MAX_DIM = 1024


def check_png(data):
    """Refuse anything that is not a whole 1024x1024-or-smaller PNG."""
    if not data.startswith(PNG_MAGIC):
        sys.exit("entry.png is not a PNG file")
    if len(data) > MAX_BYTES:
        sys.exit("entry.png is over the 1 MiB cap")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIM or height > MAX_DIM:
        sys.exit("entry.png is over 1024x1024")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.png"), "rb") as fh:
        data = fh.read()
    width, height = check_png(data)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%dx%d, %d bytes)" % (out_path, width, height, len(data)))


if __name__ == "__main__":
    main()
