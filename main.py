#!/usr/bin/env python3
"""Entry program: copy the pre-drawn front page to the output directory.

The image itself is drawn by gen_image.py (PIL, run at build time) from
stories.json — 41 stories from Saturday 28 November 2026, all dated and
sourced. This entrypoint is standard-library only, so it runs in the
grader's sandbox with no network and writes byte-identical output twice.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    # The grader sets MAKEFUN_OUTPUT_DIR; default /output matches the rules.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)


if __name__ == "__main__":
    main()
