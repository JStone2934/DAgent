#!/usr/bin/env python3
"""Send 'd' to ESP32 serial port after each Agent response (CW 270 deg)."""

import os
import sys

PORT = os.environ.get("SERVO_PORT", "COM8")
BAUD = int(os.environ.get("SERVO_BAUD", "115200"))
COMMAND = os.environ.get("SERVO_COMMAND", "d")


def main() -> int:
    try:
        import serial
    except ImportError:
        print("servo_rotate: pyserial not installed", file=sys.stderr)
        return 0

    try:
        with serial.Serial(PORT, BAUD, timeout=1, write_timeout=1) as ser:
            ser.write(COMMAND.encode("ascii"))
            ser.flush()
    except serial.SerialException as exc:
        print(f"servo_rotate: skipped ({exc})", file=sys.stderr)
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
