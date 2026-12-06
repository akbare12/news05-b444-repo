#!/usr/bin/env python3
"""Copy the pre-rendered news sheet into the grader output directory.

Standard library only: the image is rendered at build time by gen.py
(Pillow) and committed as entry.png; this program just delivers it.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    # copyfile (not copy) so no metadata writes touch a read-only repo
    shutil.copyfile(src, dst)
    print("wrote", dst)


if __name__ == "__main__":
    main()
