#!/usr/bin/env python3
"""Shared utilities for Cursor hook scripts."""

import json
import sys


def log(msg: str) -> None:
    print(msg, file=sys.stderr)


def read_hook_payload() -> dict | None:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return None
        return json.loads(raw)
    except (json.JSONDecodeError, OSError):
        return None


def pick(d: dict, *keys: str):
    for k in keys:
        if k in d:
            return d[k]
    return None
