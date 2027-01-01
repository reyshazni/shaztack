"""Finds new comments, and the ones that are longer than one short line. If one says why, only a reader can tell."""

import re
from pathlib import Path

from source import repo

LONGEST = 120
HASH = (".py", ".sh", ".bash", ".rb", ".tf", ".yaml", ".yml", ".toml", ".ex", ".pl", ".r")
SLASH = (
    ".go", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt", ".rs", ".c", ".h", ".cc", ".cpp", ".cs", ".swift", ".php",
    ".scala", ".dart", ".proto",
)  # fmt: skip
FOR_A_TOOL = re.compile(r"(#!|//go:|//nolint|//\s*(eslint|prettier|@ts-)|#\s*(type:|noqa|pylint|shellcheck|fmt:))")
LICENSE = re.compile(r"copyright|spdx-|licen[sc]ed? ", re.IGNORECASE)


def too_long(start, commit):
    """One "<file>:<line>" for each new comment over the limit."""
    return [f"{name}:{block[0][0]}" for name, block in new_blocks(start, commit) if is_too_long(block)]


def new_comments(start, commit):
    """The place and the words of each new comment. A license is none."""
    return [
        (f"{name}:{block[0][0]}", " ".join(text.strip("/*#- ") for _, text in block))
        for name, block in new_blocks(start, commit)
        if not is_license(block)
    ]


def new_blocks(start, commit):
    for name in repo.changed(start, commit):
        mark = mark_of(name)
        if mark and not repo.is_generated(commit, name):
            for block in comment_blocks(repo.added_lines(start, commit, name), mark):
                yield name, block


def mark_of(name):
    suffix = Path(name).suffix
    return "#" if suffix in HASH else "//" if suffix in SLASH else "--" if suffix == ".sql" else None


def comment_blocks(lines, mark):
    """Comment lines that stand directly below each other."""
    blocks, last = [], None
    for number, line in lines:
        text = line.strip()
        if not text.startswith((mark, "/*") if mark == "//" else mark) or FOR_A_TOOL.match(text):
            continue
        if last is not None and number == last + 1:
            blocks[-1].append((number, text))
        else:
            blocks.append([(number, text)])
        last = number
    return blocks


def is_license(block):
    return any(LICENSE.search(text) for _, text in block)


def is_too_long(block):
    if is_license(block):
        return False
    first = block[0][1]
    return len(block) > 1 or len(first) > LONGEST or (first.startswith("/*") and "*/" not in first)
