#!/usr/bin/env python3
"""Entry point for the news-image bounty submission.

Copies the entry.png produced by draw_news.py into the output
directory make.fun expects (MAKEFUN_OUTPUT_DIR, default /output).
Stdlib only. Prints a warning and still copies when the PNG looks
oversized or malformed, because the caller decides what to do.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_size(path):
    """Return (width, height) for a PNG file, or None if not a PNG."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_MAGIC:
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(source):
        print("error: %s not found; run draw_news.py first" % source,
              file=sys.stderr)
        return 1

    size = png_size(source)
    if size is None:
        print("warning: %s is not a recognisable PNG" % source)
    else:
        width, height = size
        if width > MAX_SIDE or height > MAX_SIDE:
            print("warning: image is %dx%d, larger than %d on a side"
                  % (width, height, MAX_SIDE))

    nbytes = os.path.getsize(source)
    if nbytes > MAX_BYTES:
        print("warning: image is %d bytes, over the 1 MiB limit" % nbytes)

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, target)
    print("Copied %s (%d bytes) to %s" % (source, nbytes, target))
    return 0


if __name__ == "__main__":
    sys.exit(main())
