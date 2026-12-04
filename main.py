#!/usr/bin/env python3
"""Copy the pre-rendered entry.png to the output directory.

Stdlib only. No rendering happens here: the image was rendered at build
time and is bundled in this repository. The grader only copies it.
"""
import hashlib
import os
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    if data[:8] != PNG_SIGNATURE:
        sys.stderr.write("entry.png is not a PNG\n")
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as f:
        f.write(data)
    with open(dest, "rb") as f:
        written = f.read()
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        sys.stderr.write("sha256 mismatch after copy\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
