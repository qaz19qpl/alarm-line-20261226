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


def verify_entry(path, expected):
    """Read the written file back and validate its on-disk format.

    Independent of the in-memory line: the bytes on disk must decode as
    strict UTF-8, hold exactly one line (one optional trailing newline,
    no blank extra lines), run 1-160 characters, and match the intended
    line exactly. Raises ValueError on any format failure; a
    PermissionError from opening the file propagates to the caller.
    """
    with open(path, "rb") as handle:
        raw = handle.read()
    # Strict decode: invalid UTF-8 raises UnicodeDecodeError (a ValueError).
    text = raw.decode("utf-8")
    body = text[:-1] if text.endswith("\n") else text
    if "\n" in body or "\r" in body:
        raise ValueError("entry file must contain exactly one line")
    if not MIN_CHARS <= len(body) <= MAX_CHARS:
        raise ValueError("entry file length is outside the allowed range")
    if body != expected:
        raise ValueError("entry file does not match the intended line")
    return body


def main():
    line = check_line(LINE)
    write_entry(OUTPUT_PATH, line)
    try:
        verify_entry(OUTPUT_PATH, line)
    except PermissionError as exc:
        # The entry is already written; being unable to re-open it for
        # the self-check (e.g. a restricted output mount) must not turn
        # a good write into a failure. Warn and still succeed.
        print(f"warning: skipped entry self-check: {exc}", file=sys.stderr)
        return 0
    except ValueError as exc:
        print(f"error: entry self-check failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
