#!/usr/bin/env python3
"""THE SATURDAY WIRE — News Image 5 December 2026 (Meguri, giliran #4).

Stdlib-only entrypoint. The grader runs a stock python:3.13 image with NO
third-party packages (no Pillow), so this file must not import anything
beyond the standard library. It only delivers the pre-rendered entry.png
(committed beside it, produced by render.py with Pillow at build time)
into $MAKEFUN_OUTPUT_DIR/entry.png.

Reads nothing but entry.png; writes nothing but the output file.
Deterministic: byte-identical output on every run.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = os.path.join(os.getcwd(), "output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    print("wrote " + dst)


if __name__ == "__main__":
    main()
