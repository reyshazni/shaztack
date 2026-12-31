#!/usr/bin/env python3
"""Checks that the lines of a text diagram connect.

Usage: check.py diagram.txt   (or pipe the diagram on stdin)
Prints one line per broken joint and exits 1, or prints OK and exits 0.
"""

import sys
import unicodedata
from pathlib import Path

# Characters that need a partner in a direction, and the characters that accept them.
DOWN = set("│┌┐├┤┬┼║╔╗╠╣╦╬╭╮")
UP = set("│└┘├┤┴┼║╚╝╠╣╩╬╰╯")
RIGHT = set("┌└├╔╚╠╭╰")
LEFT = set("┐┘┤╗╝╣╮╯")
HORIZ = set("─┬┴┼═╦╩╬")


def grid(text):
    rows = []
    for line in text.splitlines():
        row = []
        for ch in line:
            row.append(ch)
            if unicodedata.east_asian_width(ch) in "WF":
                row.append("")  # second cell of a double-width char
        rows.append(row)
    return rows


def at(rows, r, c):
    return rows[r][c] if 0 <= r < len(rows) and 0 <= c < len(rows[r]) else " "


def check(text):
    rows = grid(text)
    errors = []
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch in DOWN and at(rows, r + 1, c) not in UP | set("▼▲"):
                errors.append(f"{r + 1}:{c + 1} '{ch}' has nothing below (got '{at(rows, r + 1, c)}')")
            if ch in UP and at(rows, r - 1, c) not in DOWN | set("▼▲"):
                errors.append(f"{r + 1}:{c + 1} '{ch}' has nothing above (got '{at(rows, r - 1, c)}')")
            if ch in RIGHT and at(rows, r, c + 1) not in HORIZ | LEFT:
                errors.append(f"{r + 1}:{c + 1} '{ch}' has no line to the right")
            if ch in LEFT and at(rows, r, c - 1) not in HORIZ | RIGHT:
                errors.append(f"{r + 1}:{c + 1} '{ch}' has no line to the left")
    return errors


if __name__ == "__main__":
    text = Path(sys.argv[1]).read_text(encoding="utf-8") if sys.argv[1:] else sys.stdin.read()
    errs = check(text)
    print("\n".join(errs) if errs else "OK")
    sys.exit(1 if errs else 0)
