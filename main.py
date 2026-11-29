#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261129 entry.

Copies the pre-rendered entry.png that ships beside this file into the
output directory make.fun asks for (MAKEFUN_OUTPUT_DIR, else /output).

Standard library only: the grading sandbox installs nothing, and a
third-party import here would fail the run. No network, no randomness,
no writes anywhere else. The copy is byte for byte, so repeated runs
always produce identical output.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")

MAX_BYTES = 1048576
MAX_DIMENSION = 1024


def png_dimensions(path):
    """Read width and height from a PNG header using only the stdlib."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk where expected")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def check_gate(path):
    """Print each gate limit the image passes, to stderr, and enforce them."""
    size = os.path.getsize(path)
    width, height = png_dimensions(path)
    print("gate: entry.png is %d bytes (limit %d): %s"
          % (size, MAX_BYTES, "pass" if size <= MAX_BYTES else "FAIL"),
          file=sys.stderr)
    print("gate: entry.png is %dx%d (limit %dx%d): %s"
          % (width, height, MAX_DIMENSION, MAX_DIMENSION,
             "pass" if width <= MAX_DIMENSION and height <= MAX_DIMENSION
             else "FAIL"),
          file=sys.stderr)
    if size > MAX_BYTES or width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise SystemExit("entry.png breaks a gate limit")


def main():
    check_gate(SOURCE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
