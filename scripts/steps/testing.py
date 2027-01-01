"""One way of testing: what the page TESTING.md of the project names, and nothing beside it."""

import re

from notes.markdown import names_file, table, text_under, values
from notes.state import read
from source import repo
from steps.task import SKILLS, short

PAGES = ("TESTING.md", "docs/TESTING.md", "docs/testing.md")
TEMPLATE = SKILLS / "go/templates/testing.md"
PLACES = ("Where a test goes", "What stands in for others")
NOT_YET = "does not exist yet"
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
        wider = what_got_wider(testing_page(task.start), text)
        if wider:
            missing.append(f"no change of {name} that the user did not see: {short(wider)}")
    return missing and [f"{', and '.join(missing)}. {or_a_new_way()}"]


def what_got_wider(before, text):
    """A new place or a rule that is gone. A better explanation needs no decision of the user."""
    if not before:
        return ["the page is new"]
    old = before[1]
    cells = " ".join(row["File"] for heading in PLACES for row in table(text_under(text, heading), "File"))
    places = [word.rstrip(".:") for word in re.split(r"[\s`,;()]+", cells)]
    new_places = [place for place in places if ("/" in place or repo.is_test(place)) and not names_file(old, place)]
    rules = text_under(old, "We do not").splitlines()
    return new_places + [f"gone: {rule}" for rule in rules if rule.strip() and rule not in text]


def the_testing_page_is_true(task):
    """A task answers for what it made false, and for all of the page if it changed the page."""
    page = testing_page(task.commit)
    states = repo.states(task.start, task.commit)
    if not page or not any(state == "D" or repo.is_test(name) or name == page[0] for name, state in states.items()):
        return []
    gone = [
        thing
        for thing, row in named_in(page[1], "File", "Copy this case")
        if NOT_YET not in row and not exists(thing, task.commit)
    ]
    if page[0] not in states:
        gone = [thing for thing in gone if exists(thing, task.start)]
    return gone and [
        f"a page {page[0]} that names only what exists, and not {short(gone)}. "
        f'Name what took its place, or write "{NOT_YET}" in its row if it is planned'
    ]


def named_in(text, *columns):
    """What stands in backticks in these columns of the two tables, each with the text of its row."""
    return [
        (thing, " ".join(row.values()))
        for heading in PLACES
        for row in table(text_under(text, heading), "File")
        for column in columns
        for thing in re.findall(r"`([^`]+)`", row.get(column, ""))
    ]


def exists(thing, commit):
    """A file, a folder, or the name of a case, such as TestCart/empty or tests/cart_test.py::test_empty."""
    names = repo.names_of(commit) if commit else []
    path, _, case = thing.partition("::")
    if "*" in path or any(names_file(path, name) or name.startswith(f"{path}/") for name in names):
        return not case or exists(case, commit)
    is_path = path.endswith("/") or re.search(r"\.[a-z]{1,4}$", path)
    return not is_path and bool(commit and repo.tests_with(re.split(r"[/.]|::", thing)[-1], commit))


def a_new_testing_page_was_tried(text, task):
    """The writer knows too much to see what is missing."""
    page = testing_page(task.commit)
    if not page or repo.states(task.start, task.commit).get(page[0]) != "A":
        return []
    if any(names_file(value.split(": ")[0], page[0]) for value in values(text, "Tried") + values(text, "Not tried")):
        return []
    return [
        f'a line "Tried: {page[0]}: <which cases a new agent wrote with only this page, and what it got wrong>", '
        f'or "Not tried: {page[0]}: <why>"'
    ]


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
