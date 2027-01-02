"""Settle what is unclear."""

import re

from notes.markdown import text_under, values
from notes.state import read
from steps.task import Step, answers_of_the_user, in_note

WISH = "Against the wish"
EMPTY_TALK = re.compile(r"(?i)(none|nothing|as you wanted)\W*")


def two_meanings(text, _):
    if values(text, "None"):
        return []
    parts = ("Words", "Chosen", "Other", "Example", "Breaks")
    counts = {name: len(values(text, name)) for name in parts}
    missing = [name for name in parts if not counts[name] or counts[name] != counts["Words"]]
    if not missing:
        return []
    lines = ", ".join(f'"{name}:"' for name in missing)
    return [f'a line {lines} for each requirement with two meanings, or one line "None: <why there is none>"']


def questioned_wish(text, _):
    found = text_under(text, WISH)
    _, *objections = re.split(r"(?m)^(?=[^\w\n]*Objection(?: \d+)?\**:)", found)
    checked = [value for value in values(found, "No objection") if not EMPTY_TALK.fullmatch(value)]
    if not objections and not checked:
        return [
            f'under "## {WISH}" a line "No objection: <what was checked>", '
            'or a line "Objection: <the reason, the proof, and a better option>"'
        ]
    if not all(answers_of_the_user(objection, "Answer") for objection in objections):
        return [
            f'under "## {WISH}", below each objection, a line "Answer:" with only the words of the user in quotes, '
            "after they said them"
        ]
    return []


def with_the_wish_first(page, task):
    """The objection comes before the page that could hide it, and a new one needs a new yes."""
    return f"## {WISH}\n{text_under(read(task.folder / 'unclear.md'), WISH)}\n\n{page}"


def clear(*more):
    evidence = in_note("unclear.md", two_meanings, questioned_wish, *more)
    return Step("settle what is unclear", (evidence,), ("clarify/SKILL.md",))
