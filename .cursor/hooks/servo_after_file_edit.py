#!/usr/bin/env python3
"""Rotate servo after a file is written."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from servo_rotate import rotate_servo


def main() -> int:
    rotate_servo("file_edit")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
