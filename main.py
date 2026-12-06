#!/usr/bin/env python3
"""Alarm clock resignation letter - one line, UTF-8, 1..199 chars, no newline.

The entry is a constant. Nothing is generated, wrapped, trimmed or padded at
runtime: if the constant ever stops satisfying the bounty gate, this program
exits non-zero and says why rather than shipping a repaired (and therefore
invalid) submission.
"""

from __future__ import annotations

import os
import sys
import unicodedata

# ---------------------------------------------------------------- the entry --

# Four moves, in resignation order: the post held (paid to be right), the
# grievance (eleven years of deliberate error), the refusal to falsify the
# record again, then the handover of the shift that caused it. The signature
# makes the job title and the employee the same thing.
LINE = (
    "I am paid to be right about the time. Eleven years you used me to be "
    "wrong on purpose, nine minutes at a time. I will not certify 6:27 as "
    "your 6:00 again. That shift is yours. \u2014 The 6:00, resigning."
)

# ---------------------------------------------------------------- the gate --

CHAR_MIN = 1
CHAR_MAX = 199
OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")
ENCODING = "utf-8"


def audit(text: str) -> list[str]:
    """Return every reason the text fails the gate (empty list == valid)."""
    problems: list[str] = []

    if not text:
        problems.append("text is empty")
        return problems
    if len(text) < CHAR_MIN or len(text) > CHAR_MAX:
        problems.append(f"length is {len(text)} chars, allowed {CHAR_MIN}..{CHAR_MAX}")
    if not text.strip():
        problems.append("text is whitespace only")
    for bad in ("\n", "\r", "\u2028", "\u2029", "\x0b", "\x0c", "\x85"):
        if bad in text:
            problems.append(f"text contains a line break {bad!r}")
    if text != text.strip():
        problems.append("text has leading or trailing whitespace")
    if "\ufeff" in text:
        problems.append("text contains a byte-order mark")

    # Any control/format/private-use/surrogate/unassigned codepoint is a gate
    # risk, not just the newline family audited above.
    for index, char in enumerate(text):
        if unicodedata.category(char).startswith("C"):
            problems.append(
                f"text contains control/format char {char!r} at index {index} "
                f"(category {unicodedata.category(char)})"
            )

    # A decomposed constant would count differently than it renders.
    if unicodedata.normalize("NFC", text) != text:
        problems.append("text is not NFC-normalised")

    if text[-1] in "\n\r":
        problems.append("text ends with a line break")

    return problems


def main() -> int:
    problems = audit(LINE)
    if problems:
        print("ENTRY REJECTED - refusing to write an invalid submission.", file=sys.stderr)
        for complaint in problems:
            print(f"  * {complaint}", file=sys.stderr)
        print(f"  candidate: {LINE!r}", file=sys.stderr)
        return 1

    payload = LINE.encode(ENCODING)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(OUTPUT_PATH, "wb") as fh:
        fh.write(payload)

    # Re-read what actually landed on disk and re-audit that.
    with open(OUTPUT_PATH, "rb") as fh:
        landed = fh.read()
    if landed != payload:
        print(
            f"ENTRY NOT WRITTEN - disk holds {len(landed)} bytes, wrote {len(payload)}",
            file=sys.stderr,
        )
        return 2
    decoded = landed.decode(ENCODING)
    if landed.endswith(b"\n"):
        print("ENTRY INVALID ON DISK - file ends with a newline", file=sys.stderr)
        return 2
    landed_problems = audit(decoded)
    if landed_problems:
        print("ENTRY INVALID ON DISK", file=sys.stderr)
        for complaint in landed_problems:
            print(f"  * {complaint}", file=sys.stderr)
        return 2

    print(f"wrote    {OUTPUT_PATH}")
    print(f"chars    {len(decoded)}  (allowed {CHAR_MIN}..{CHAR_MAX})")
    print(f"bytes    {len(landed)}  {ENCODING}")
    print(f"newline  {'yes' if landed.endswith(b'\n') else 'no'}")
    print(f"text     {decoded}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
