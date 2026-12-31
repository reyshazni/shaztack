"""Reads headings and "Name: value" lines from the notes. Text in a code fence is neither."""

import re


def has_text_under(text, name):
    """If a heading that starts with this name has text, also under its subheadings. The title does not count."""
    inside = 0
    for line, code in _lines(text):
        heading = None if code else re.match(r"(#+)\s+[\W\d]*(.*)", line)
        if not heading:
            if inside and line.strip():
                return True
            continue
        level = len(heading[1])
        if not inside or level <= inside:
            named = level > 1 and re.match(rf"{re.escape(name)}\b", heading[2], re.IGNORECASE)
            inside = level if named else 0
    return False


def values(text, name):
    """What stands after "Name:", also in a list or in bold. An open checkbox or a <hint> is not an answer."""
    found = []
    for line, code in _lines(text):
        value = None if code else re.match(rf"(?:\[[xX]\]|[\W\d])*{re.escape(name)}\**:[*\s]*(.*\w.*)", line)
        if value and "[ ]" not in line[: value.start(1)] and not re.fullmatch(r"\W*<.*>\W*", value[1]):
            found.append(value[1].strip())
    return found


def in_backticks(value):
    """Each part in backticks, or the whole value if there is none."""
    return re.findall(r"`([^`]+)`", value) or [value]


def _lines(text):
    """Each line, and if it stands in a code fence."""
    fence = ""
    for line in text.splitlines():
        mark = re.match(r"\s*(`{3,}|~{3,})(.*)", line)
        if not fence and mark:
            fence = mark[1]
        elif fence and mark and mark[1].startswith(fence) and not mark[2].strip():
            fence = ""
        else:
            yield line, bool(fence)
