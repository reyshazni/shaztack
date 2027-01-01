"""Settle what is unclear."""

from notes.markdown import values
from steps.task import Step, in_note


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


def clear(*more):
    return Step("settle what is unclear", (in_note("unclear.md", two_meanings, *more),), ("clarify/SKILL.md",))
