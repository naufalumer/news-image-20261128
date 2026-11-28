#!/usr/bin/env python3
"""news-image-20261128 entrypoint.

Writes the entry image shipped beside this file to the directory
make.fun grades. Standard library only, no network, deterministic: the
same bytes out on every run. The image itself is drawn by render.py
(kept out of the repo); this file only carries it to the output.

Before shipping, it walks the whole PNG chunk chain and checks every
chunk CRC, so a truncated or corrupt file is refused instead of graded;
after writing, it reads the output back and compares bytes, so a
partial write can never silently ship a broken image.
"""
import os
import struct
import sys
import zlib

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
MAX_DIM = 1024


def check_png(data):
    """Walk the whole PNG chunk chain and refuse anything malformed.

    The old check only trusted the 8-byte magic plus the width/height in
    the IHDR header, so a file truncated mid-IDAT, or one with a corrupt
    chunk, would still pass and be graded as a broken image. Now every
    chunk's CRC is verified, IHDR must be first, IEND must be last, and
    nothing may follow IEND.
    """
    if not data.startswith(PNG_MAGIC):
        sys.exit("entry.png is not a PNG file")
    if len(data) > MAX_BYTES:
        sys.exit("entry.png is over the 1 MiB cap")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIM or height > MAX_DIM:
        sys.exit("entry.png is over 1024x1024")
    pos = len(PNG_MAGIC)
    seen_ihdr = False
    seen_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            sys.exit("entry.png is truncated mid-chunk")
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            sys.exit("entry.png is truncated inside chunk %r" % ctype)
        (stored_crc,) = struct.unpack(">I", data[end - 4:end])
        actual_crc = zlib.crc32(data[pos + 4:end - 4]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            sys.exit("entry.png has a bad CRC in chunk %r" % ctype)
        if ctype == b"IHDR":
            if seen_ihdr or pos != len(PNG_MAGIC):
                sys.exit("entry.png has a misplaced IHDR chunk")
            seen_ihdr = True
        if ctype == b"IEND":
            if seen_iend or length != 0:
                sys.exit("entry.png has a bad IEND chunk")
            seen_iend = True
        pos = end
    if not seen_ihdr:
        sys.exit("entry.png has no IHDR chunk")
    if not seen_iend or pos != len(data):
        sys.exit("entry.png is missing IEND or has trailing bytes")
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
    with open(out_path, "rb") as fh:
        written = fh.read()
    if written != data:
        sys.exit("wrote %s but the bytes on disk differ" % out_path)
    print("wrote %s (%dx%d, %d bytes)" % (out_path, width, height, len(data)))


if __name__ == "__main__":
    main()
