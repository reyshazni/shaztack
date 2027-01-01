"""The design of stored data, a part of the shape."""

import re

from notes.markdown import text_under, values
from notes.state import read
from source import repo
from steps.task import SKILLS, headings, in_note, is_two_way, short


def data_design(text, task):
    """An arena for what is hard to change, a measurement for each change of stored data."""
    tables = repo.changes_of_tables(task.start, task.commit) if task.commit else []
    if stores_nothing(text) and tables and not values(text, "No data change"):
        return [
            f'a line "Data:" that is not "none", because {short(tables)} changes tables or indexes. '
            'If it does not, a line "No data change: <why>"'
        ]
    if stores_nothing(text):
        return []
    one_way = not all(is_two_way(door) for door in values(text, "Data"))
    if not one_way:
        return headings("Data")(text, task) + in_note("data.md", headings("Facts", "Measured"))(task)
    parts = ("Facts", "Designs", "Measured", "Judge", "Standard")
    return a_drawing_of_the_data(text, task) + in_note("data.md", headings(*parts), each_rule_of_the_standard)(task)


def a_drawing_of_the_data(text, _):
    """In a code block, because a person sees a wrong relation in a drawing and reads over it in a text."""
    return [] if "```" in text_under(text, "Data") else ['"## Data" with a drawing in a code block']


def each_rule_of_the_standard(text, _):
    rules = re.findall(r"^## (.*)", read(SKILLS / "data-design/standard.md"), re.MULTILINE)
    answers = text_under(text, "Standard")
    missing = [rule for rule in rules if rule != "Sources" and not values(answers, rule)]
    return missing and [f'under "## Standard" a line "<rule>: <how it is met>" for: {", ".join(missing)}']


def stores_nothing(text):
    return all(re.match(r"`?none\b", value, re.IGNORECASE) for value in values(text, "Data"))


def data_as_built(text, task):
    return [] if stores_nothing(read(task.folder / "design.md")) else headings("Data as built")(text, task)


def no_tables(task):
    tables = repo.changes_of_tables(task.start, task.commit)
    return tables and [
        f"the design of stored data, because {short(tables)} changes tables or indexes. That is never small: "
        f"run flow.py {task.folder.name} feature, or bug"
    ]
