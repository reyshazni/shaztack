"""Reads headings and "Name: value" lines from the notes. Text in a code fence is neither."""

import re

FENCE = re.compile(r"\s*(`{3,}|~{3,})(.*)")
HINT = re.compile(r"\W*<.*>\W*")


def has_text_under(text, name):
    """A subheading, an empty code block or a <hint> is no text."""
    lines = [line for line, code in _under(text, name) if code or not line.startswith("#")]
    return any(line.strip() and not FENCE.match(line) and not HINT.fullmatch(line) for line in lines)


def text_under(text, name):
    return "\n".join(line for line, _ in _under(text, name)).strip()


def other_headings(text, *known):
    """What the writer added to the template, in order."""
    found = [re.match(r"##\s+(.*\w.*)", line) for line, code in _lines(text) if not code]
    names = [heading[1].strip() for heading in found if heading]
    return [name for name in names if not any(re.match(rf"[\W\d]*{re.escape(one)}\b", name, re.I) for one in known)]


def _under(text, name):
    """The lines below each heading that starts with this name, also under its subheadings. The title does not count."""
    inside = 0
    for line, code in _lines(text):
        heading = None if code else re.match(r"(#+)\s+[\W\d]*(.*)", line)
        if not heading:
            if inside:
                yield line, code
            continue
        level = len(heading[1])
        if not inside or level <= inside:
            named = level > 1 and re.match(rf"{re.escape(name)}\b", heading[2], re.IGNORECASE)
            inside = level if named else 0
        else:
            yield line, code


def values(text, name):
    """What stands after "Name:", also in a list or in bold. An open checkbox or a <hint> is not an answer."""
    found = []
    for line, code in _lines(text):
        value = None if code else re.match(rf"(?:\[[xX]\]|[\W\d])*{re.escape(name)}\**:[*\s]*(.*\w.*)", line)
        if value and "[ ]" not in line[: value.start(1)] and not HINT.fullmatch(value[1]):
            found.append(value[1].strip())
    return found


def names_file(text, name):
    """By its path, by the end of its path, or by a folder above it that ends with a slash."""
    words = filter(None, (word.rstrip(".:") for word in re.split(r"[\s`,;()|]+", text)))
    return any(f"/{name}".endswith(f"/{word}") or word.endswith("/") and name.startswith(word) for word in words)


def table(text, *columns):
    """The rows of the first table with these columns. A row of <hints> or without a name is none."""
    header, rows = None, []
    for line, code in _lines(text):
        if code or not line.strip().startswith("|"):
            if rows:
                break
            header = None
            continue
        cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if header is None:
            header = cells if set(columns) <= set(cells) else []
        elif header and not re.fullmatch(r"[\s|:-]+", line) and cells[0] and not HINT.fullmatch(cells[0]):
            rows.append({**dict.fromkeys(header, ""), **dict(zip(header, cells))})
    return rows


def in_backticks(value):
    """Each part in backticks, or the whole value if there is none."""
    return re.findall(r"`([^`]+)`", value) or [value]


def _lines(text):
    """Each line, and if it belongs to a code fence."""
    fence = ""
    for line in text.splitlines():
        mark = FENCE.match(line)
        if not fence and mark:
            fence = mark[1]
            yield line, True
        elif fence and mark and mark[1].startswith(fence) and not mark[2].strip():
            fence = ""
            yield line, True
        else:
            yield line, bool(fence)
