#!/usr/bin/env python3
"""Entrypoint for the "One Image: The Fridge at 3 A.M." entry.

Copies the pre-rendered fridge.png (shipped next to this file) to
/output/entry.png, creating /output if needed. Nothing is drawn at
grade time; the artwork is generated ahead of time by draw_fridge.py.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "fridge.png")
DST_DIR = "/output"
DST = os.path.join(DST_DIR, "entry.png")


def main():
    if not os.path.isfile(SRC):
        print(f"error: {SRC} not found", file=sys.stderr)
        return 1
    os.makedirs(DST_DIR, exist_ok=True)
    shutil.copyfile(SRC, DST)
    print(f"copied {SRC} -> {DST} ({os.path.getsize(DST)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
