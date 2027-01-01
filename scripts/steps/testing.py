"""One way of testing: what the page TESTING.md of the project names, and nothing beside it."""

import re

from notes.markdown import names_file, text_under, values
from notes.state import read
from source import repo
from steps.task import SKILLS, short

PAGES = ("TESTING.md", "docs/TESTING.md", "docs/testing.md")
TEMPLATE = SKILLS / "go/templates/testing.md"
STAND_IN = re.compile(r"\b(?:type|class|struct|interface)\s+(\w*(?:fake|stub|mock|spy)\w*)", re.IGNORECASE)


def testing_page(commit):
    """Its name and its text, or None."""
    names = repo.names_of(commit) if commit else []
    return next(((name, repo.text_of(commit, name)) for name in PAGES if name in names), None)


def runner_is_on_the_testing_page(text, task):
    """Before the code, so that the user decides about a new way of testing and not the agent."""
    page = testing_page(task.start)
    if not page or values(text, "New way of testing"):
        return []
    runner = " ".join(values(text, "Runner"))
    files = [word for word in re.split(r"[\s`,;()]+", runner) if repo.is_test(word)]
    other = [file for file in files if not names_file(page[1], file)]
    return other and [f"a Runner in a file that {page[0]} names, and not {short(other)}. {or_a_new_way()}"]


def one_way_of_testing(task):
    """Only what this task adds. Old tests that go another way stay until work goes there."""
    states = repo.states(task.start, task.commit)
    added = [name for name, state in states.items() if state == "A" and repo.is_test(name)]
    touched = [name for name, state in states.items() if state != "D" and repo.is_test(name)]
    design = read(task.folder / "design.md")
    page = testing_page(task.commit)
    if not touched or values(design, "No testing page"):
        return []
    if not page:
        return no_page(task)
    name, text = page
    missing = []
    other = [file for file in added if not names_file(text, file)]
    if other:
        missing.append(f"these tests in a file that {name} names, and not in {short(other)}")
    fakes = new_stand_ins(task, touched, text_under(text, "What stands in for others"))
    if fakes:
        missing.append(f"no second stand-in beside the ones in {name}, but there is {short(fakes)}")
    if name in states and repo.had_code(task.start) and not values(design, "New way of testing"):
        missing.append(f"no change of {name} that the user did not see")
    return missing and [f"{', and '.join(missing)}. {or_a_new_way()}"]


def no_page(task):
    if task.kind == "small":
        return []
    return [
        f"the page TESTING.md, made with {TEMPLATE} from how this project tests well today. "
        'Or under "## Input and output" a line "No testing page: <why>"'
    ]


def new_stand_ins(task, files, places):
    found = []
    for name in files:
        if not names_file(places, name):
            lines = repo.added_lines(task.start, task.commit, name)
            found += [f"{match[1]} in {name}" for _, line in lines for match in STAND_IN.finditer(line)]
    return list(dict.fromkeys(found))


def or_a_new_way():
    return (
        'If the ways of the project cannot show it, the user decides: under "## Input and output" of the page a line '
        '"New way of testing: <what it is, and why no existing one works>", and its row in the testing page'
    )
