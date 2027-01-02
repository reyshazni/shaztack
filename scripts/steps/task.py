"""What a step is, and the checks that all steps use."""

import hashlib
import re
from pathlib import Path
from typing import Callable, NamedTuple, Optional

from notes.markdown import has_text_under, values
from notes.state import read

# What a plan can hold. The same as in kinds.py, without project.
TASK_KINDS = ("feature", "bug", "refactoring", "small")

SCRIPTS = Path(__file__).resolve().parent.parent


SKILLS = SCRIPTS.parent / "skills"


class Task(NamedTuple):
    folder: Path
    kind: str
    start: Optional[str]
    commit: Optional[str]


class Step(NamedTuple):
    name: str
    evidence: tuple[Callable, ...]
    rules: tuple[str, ...]


def in_note(file, *checks):
    """Evidence in the text of one note. Each check gets the text and the task."""

    def missing_in_note(task):
        path = task.folder / file
        text = read(path)
        missing = [item for check in checks for item in check(text, task)]
        return [f"in {path}: {', '.join(missing)}"] if missing else []

    return missing_in_note


def headings(*names):
    return lambda text, _: [f'"## {name}" with text under it' for name in names if not has_text_under(text, name)]


def line(name, hint):
    return lambda text, _: [] if values(text, name) else [f'a line "{name}: <{hint}>"']


def answers_of_the_user(text, name):
    """In quotes, so that a remark such as "not yet, I wait" is no answer."""
    return [value for value in values(text, name) if re.fullmatch(r'["“][^"”]*\w[^"”]*["”]', value)]


def words_of_the_user(name):
    def missing_words(text, _):
        if answers_of_the_user(text, name):
            return []
        return [f'a line "{name}:" with only the words of the user in quotes, after they said them']

    return missing_words


def some_text(text, _):
    return [] if text.strip() else ["the text"]


def yes_for(page, text, task):
    version = version_of(page)
    missing = words_of_the_user("Approved")(text, task)
    if not missing and version in [value.strip("` ") for value in values(text, "Page")]:
        return []
    return [
        "the yes of the user for this version. Show them the page below as it is, not a summary or a link. "
        f'After their answer, write a line \'Approved: "<their words>"\' and a line "Page: {version}"'
        f"\n\n----- page {version} -----\n{page}\n----- end of the page -----\n"
    ]


def without_the_yes(text):
    """The yes stands below the last heading, and must not change the version that it approves."""
    return re.sub(r"(?m)^\W*(Approved|Page)\**:.*\n?", "", text).rstrip()


def version_of(page):
    return hashlib.sha256(page.encode()).hexdigest()[:8]


def short(files, most=5):
    more = f" and {len(files) - most} more" if len(files) > most else ""
    return ", ".join(files[:most]) + more


def is_two_way(door):
    door = door.replace("`", "").lower()
    return door.startswith("two-way") and not re.search(r"one[- ]way", door)
