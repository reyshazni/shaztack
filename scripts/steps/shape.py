"""Give it a shape: the page that the user approves."""


import promises
from notes.markdown import has_text_under, other_headings, text_under, values
from notes.state import read
from source import repo
from steps.clear import with_the_wish_first
from steps.data import data_design
from steps.know import UNDERSTOOD
from steps.task import (
    SKILLS,
    Step,
    headings,
    in_note,
    is_two_way,
    line,
    short,
    some_text,
    without_the_yes,
    words_of_the_user,
    yes_for,
)
from steps.testing import runner_is_on_the_testing_page

# The same in go/templates/task.md.
PAGE = (
    "Input and output",
    "Files",
    "Main functions",
    "Who uses whom",
    "Libraries",
    "Slices",
    "Not chosen",
    "Does not fit here",
)


# The user approves these parts too if they are there. The last two are for the build.
MORE_PARTS = ("Data", "Look", "Later changes", "Changes in the build")


SHAPE = "give it a shape"


def the_approved_page(text, task):
    """The user approves what they saw. An old yes does not count for a page that changed."""
    if not all(has_text_under(text, name) for name in PAGE):
        return ["then the yes of the user"]
    page = page_in(text, read(task.folder / "trace.md"))
    return yes_for(with_the_wish_first(page, task), text, task)


def page_in(design, trace):
    """Stored data comes near the top, because the rest follows from it. The look is only for a user interface."""
    design = without_the_yes(design)
    known = [name for name in (PAGE[0], "Data", *PAGE[1:], "Look") if name in PAGE or has_text_under(design, name)]
    parts = [*known, *other_headings(design, *PAGE, *MORE_PARTS)]
    return "\n\n".join(
        f"## {name}\n{text_under(note, name)}"
        for note, names in ((trace, UNDERSTOOD), (design, parts))
        for name in names
    )


def one_reason(text, _):
    """Two reasons are two merge requests, and the user decides that before the work."""
    files = text_under(text, "Files")
    reasons = values(files, "Reason")
    if not reasons:
        return ['under "## Files" a line "Reason: <the one reason why these files change>"']
    if len(reasons) == 1 or values(files, "Together"):
        return []
    return [
        f'one reason for this task, because {len(reasons)} are a project: flow.py <project> project, with this task in '
        'its plan. If one cannot ship without the other, under "## Files" a line "Together: <why>"'
    ]


def structure_first(text, _):
    """Asked before the code, because after it a second owner is already there. The user sees the lines on the page."""
    files = text_under(text, "Files")
    rules, places, first = (values(files, name) for name in ("Rule", "Places", "First"))
    missing = []
    if not rules or len(rules) != len(places):
        missing.append(
            'under "## Files" for each rule that changes the two lines "Rule: <the rule>" and '
            '"Places: <each file that holds or repeats it today, with commas, or none yet>"'
        )
    spread = [place for place in places if "," in place]
    if len(first) < len(spread):
        missing.append(
            'a line "First: <the first slice, which gives the rule one owner with the same behavior, or why the places '
            f'must stay apart>" for each rule in several places: {short(spread)}'
        )
    return missing


def the_reason_for_a_new_project(text, task):
    if repo.had_code(task.start) or values(text, "PRD"):
        return []
    return ['a line "PRD: <the file that the user approved, or the request if it already says what to build>"']


def rfc_of_one_way_doors(text, task):
    one_way = [door for door in values(text, "Door") if not is_two_way(door)]
    if not one_way or values(text, "No RFC"):
        return []
    missing = in_note("rfc/pack.md", words_of_the_user("Confirmed"))(task) + in_note("rfc/brief.md", some_text)(task)
    return missing and [
        *missing,
        f'both from the rfc skill, because of the line "Door: {one_way[0]}". '
        'Without an RFC, a line "No RFC: <why>". A two-way door starts with "two-way" and does not name the other one',
    ]


def promises_on_the_page(text, _):
    return [] if values(text, "No promises") else promises.wrong_on_the_page(text)


def shape(playbook):
    return Step(
        SHAPE,
        (
            in_note(
                "design.md",
                headings(*PAGE, "Later changes"),
                line("Check", "the one check command in backticks"),
                line("Lint", "the linter and its limit for complex functions, or why not"),
                line("Door", "one-way or two-way, and why"),
                line("Data", f"none, two-way or one-way, as {SKILLS / 'data-design/SKILL.md'} says"),
                promises_on_the_page,
                runner_is_on_the_testing_page,
                one_reason,
                structure_first,
                data_design,
                the_reason_for_a_new_project,
                rfc_of_one_way_doors,
                the_approved_page,
            ),
        ),
        (
            "go/playbooks/libraries.md",
            "architect/SKILL.md",
            "go/templates/task.md",
            "go/templates/promise.md",
            "go/playbooks/tests.md",
            "go/templates/testing.md",
            f"go/playbooks/{playbook}",
            "go/playbooks/checks.md",
        ),
    )
