"""Clean and review."""

import re

from notes.markdown import in_backticks, values
from notes.state import read
from source import comments
from steps.data import data_as_built
from steps.task import SKILLS, Step, headings, in_note, short
from steps.testing import a_new_testing_page_was_tried


def review_of_the_last_commit(text, task):
    reviewed = [commit for value in values(text, "Commit") for commit in in_backticks(value)]
    return [] if task.commit in reviewed else [f'a line "Commit: {task.commit}", after a review of this commit']


def each_finding_has_an_end(text, _):
    """Open is no end. The user sees what was refused."""
    found = len(values(text, "Finding"))
    ended = len(values(text, "Fixed")) + len(values(text, "Refused"))
    if found == ended and (found or values(text, "None")):
        return []
    return [
        f'for each line "Finding:" one line "Fixed: <commit>" or "Refused: <why>", now {ended} for {found}. '
        'Without a finding, one line "None: <what was searched>"'
    ]


def a_reason_for_each_comment(task):
    """One sentence for all of them hides the bad ones, so each one needs its own."""
    by_rule = read(task.folder / "comments.md")
    reasons = [without_spaces(value) for value in values(read(task.folder / "stays.md"), "Stays")]
    found = comments.new_comments(task.start, task.commit)
    bare = [
        f"{place} ({words})"
        for place, words in found
        if place.rpartition(":")[0] not in by_rule and not any(is_reason(reason, words) for reason in reasons)
    ]
    return bare and [
        "for each new comment that stays, a line 'Stays: \"<its words>\": <the mistake of a reader without it>' "
        f"in {task.folder / 'stays.md'}, or remove it as {SKILLS / 'less-comments/SKILL.md'} says: "
        f"{short(bare, most=30)}"
    ]


def is_reason(reason, words):
    """The words of the comment, and three more at least."""
    _, _, after = reason.partition(without_spaces(words))
    return re.search(r"(\w+\W+){2}\w", after) is not None


def without_spaces(text):
    return " ".join(text.split())


REVIEW = Step(
    "clean and review",
    (
        in_note(
            "review.md",
            headings("Cleaning", "Request sentence by sentence", "Refused input", "Findings"),
            data_as_built,
            review_of_the_last_commit,
            each_finding_has_an_end,
            a_new_testing_page_was_tried,
        ),
        a_reason_for_each_comment,
    ),
    ("go/playbooks/opening-a-pr.md",),
)
