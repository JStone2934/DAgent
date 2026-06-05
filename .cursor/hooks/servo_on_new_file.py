#!/usr/bin/env python3
"""Rotate servo when Agent creates a new file via the Write tool."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hook_io import log, pick, read_hook_payload
from servo_rotate import rotate_servo


def parse_tool_input(payload: dict) -> dict:
    tool_input = pick(payload, "tool_input", "toolInput") or {}
    if isinstance(tool_input, str):
        import json

        try:
            tool_input = json.loads(tool_input)
        except json.JSONDecodeError:
            return {}
    return tool_input if isinstance(tool_input, dict) else {}


def resolve_write_path(payload: dict) -> Path | None:
    tool_input = parse_tool_input(payload)
    raw_path = pick(tool_input, "path", "file_path", "filePath")
    if not raw_path:
        return None

    path = Path(str(raw_path))
    if path.is_absolute():
        return path

    cwd = pick(payload, "cwd", "working_directory", "workingDirectory")
    if cwd:
        return Path(str(cwd)) / path

    roots = pick(payload, "workspace_roots", "workspaceRoots") or []
    if roots:
        return Path(str(roots[0])) / path

    return Path(os.getcwd()) / path


def is_new_file_write(payload: dict) -> tuple[bool, str]:
    tool_name = pick(payload, "tool_name", "toolName") or ""
    if tool_name != "Write":
        return False, f"skip tool={tool_name!r}"

    path = resolve_write_path(payload)
    if path is None:
        return False, "skip no path in tool_input"

    if path.exists():
        return False, f"skip exists {path}"

    return True, f"new file {path}"


def main() -> int:
    import json as _json

    payload = read_hook_payload()
    if payload is None:
        log("servo_on_new_file: empty payload")
        print(_json.dumps({"permission": "allow"}))
        return 0

    ok, reason = is_new_file_write(payload)
    if not ok:
        log(f"servo_on_new_file: {reason}")
        print(_json.dumps({"permission": "allow"}))
        return 0

    log(f"servo_on_new_file: {reason}")
    rotate_servo("new_file")
    print(_json.dumps({"permission": "allow"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
