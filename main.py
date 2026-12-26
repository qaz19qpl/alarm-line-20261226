#!/usr/bin/env python3
"""Write one half-asleep line spoken to an alarm clock.

The whole entry is a single bargain: nine more minutes of snooze now,
paid for with a promise about tomorrow that nobody in the room believes.
"""

import os
import sys

LINE = (
    "Give me nine more minutes and tomorrow-me gets up at the first ring, "
    "no snooze, like a person who has never lied to a clock."
)
OUTPUT_PATH = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 160


def check_line(line):
    """Validate the line against the entry format before writing it."""
    if not isinstance(line, str):
        raise TypeError("entry line must be text")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be exactly one line")
    if line != line.strip():
        raise ValueError("entry must not carry surrounding whitespace")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError("entry length is outside the allowed range")
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    # Encoding must round-trip cleanly as UTF-8.
    if line.encode("utf-8").decode("utf-8") != line:
        raise ValueError("entry does not round-trip as UTF-8")
    return line


def write_entry(path, line):
    """Write the line plus one trailing newline, then read it back."""
    payload = (line + "\n").encode("utf-8")
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(payload)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != payload:
        raise IOError("written entry does not match the intended bytes")
    if written.decode("utf-8").rstrip("\n") != line:
        raise IOError("read-back entry does not match the intended line")


def main():
    line = check_line(LINE)
    write_entry(OUTPUT_PATH, line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
