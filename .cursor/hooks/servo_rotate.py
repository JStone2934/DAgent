#!/usr/bin/env python3
"""Send 'd' to ESP32 serial port (CW 270 deg)."""

import os
import re
import sys
import time
from pathlib import Path

BAUD = int(os.environ.get("SERVO_BAUD", "115200"))
COMMAND = os.environ.get("SERVO_COMMAND", "d")
ROTATE_WAIT_S = float(os.environ.get("SERVO_ROTATE_WAIT", "1.0"))

_UART_HINTS = ("CH340", "CP210", "USB-SERIAL", "SILICON LABS", "UART", "SERIAL")


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _port_from_platformio() -> str | None:
    ini = _project_root() / "platformio.ini"
    if not ini.is_file():
        return None

    text = ini.read_text(encoding="utf-8", errors="ignore")
    match = re.search(r"^upload_port\s*=\s*(\S+)", text, re.MULTILINE)
    return match.group(1) if match else None


def _port_from_autodetect() -> str | None:
    try:
        import serial.tools.list_ports as lp
    except ImportError:
        return None

    ports = list(lp.comports())
    for port in ports:
        desc = (port.description or "").upper()
        if any(hint in desc for hint in _UART_HINTS):
            return port.device

    if len(ports) == 1:
        return ports[0].device

    return None


def resolve_port() -> str:
    env_port = os.environ.get("SERVO_PORT")
    if env_port:
        return env_port

    ini_port = _port_from_platformio()
    if ini_port:
        return ini_port

    detected = _port_from_autodetect()
    if detected:
        return detected

    return "COM9"


def rotate_servo(source: str = "manual") -> int:
    port = resolve_port()
    print(f"servo_rotate: {source} -> {port} @ {BAUD}", file=sys.stderr)

    try:
        import serial
    except ImportError:
        print("servo_rotate: pyserial not installed (pip install pyserial)", file=sys.stderr)
        return 0

    try:
        with serial.Serial(port, BAUD, timeout=1, write_timeout=1) as ser:
            ser.write(COMMAND.encode("ascii"))
            ser.flush()
        print(f"servo_rotate: sent '{COMMAND}' OK", file=sys.stderr)
        time.sleep(ROTATE_WAIT_S)
    except serial.SerialException as exc:
        print(f"servo_rotate: port busy or error: {exc}", file=sys.stderr)

    return 0


def main() -> int:
    return rotate_servo("hook")


if __name__ == "__main__":
    raise SystemExit(main())
