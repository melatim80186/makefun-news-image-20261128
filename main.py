#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261128 (Python 3.13, stdlib only).

Copies the pre-rendered entry.png (drawn in-session by gen_image.py and
committed in this repository) to $MAKEFUN_OUTPUT_DIR/entry.png.

Deterministic: the same bytes are written on every run. No network,
no randomness, no third-party imports (the grader sandbox is stdlib-only).
Verified locally: two runs produce byte-identical entry.png files.
"""
import os


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(src, "rb") as fin:
        data = fin.read()
    with open(dst, "wb") as fout:
        fout.write(data)
    print("wrote %s (%d bytes)" % (dst, len(data)))


if __name__ == "__main__":
    main()
