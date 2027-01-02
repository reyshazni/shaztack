"""A project: the plan, and its tasks one after the other."""

import re

from notes.markdown import has_text_under, other_headings, table, text_under, values
from notes.state import read
from steps.clear import with_the_wish_first
from steps.task import TASK_KINDS, without_the_yes, yes_for

# The same in go/templates/project.md.
PLAN = ("Goal", "Today", "Done when", "Tasks", "Not in it", "Does not fit here")


TASKS = ("Task", "Kind", "Reason to change", "You get", "Undo", "Needs")


def the_approved_plan(text, task):
    if not all(has_text_under(text, name) for name in PLAN):
        return ["then the yes of the user"]
    plan = without_the_yes(text)
    parts = [*PLAN, *other_headings(plan, *PLAN)]
    page = "\n\n".join(f"## {name}\n{text_under(plan, name)}" for name in parts)
    return yes_for(with_the_wish_first(page, task), text, task)


def tasks_of_the_plan(text, _):
    rows = table(text_under(text, "Tasks"), *TASKS)
    names = [row["Task"].strip("` ") for row in rows]
    wrong = [] if rows else [f'under "## Tasks" the table | {" | ".join(TASKS)} |']
    for number, row in enumerate(rows):
        needs = [] if row["Needs"].lower().strip("` ") in ("none", "-") else re.findall(r"[\w.-]+", row["Needs"])
        if not re.fullmatch(r"[A-Za-z0-9][\w.-]*", names[number]) or names.count(names[number]) > 1:
            wrong.append(f'an own short name without spaces, not "{names[number]}"')
        if row["Kind"].strip("` ") not in TASK_KINDS:
            wrong.append(f"a kind for {names[number]}: {', '.join(TASK_KINDS)}")
        if not all(row[column] for column in TASKS):
            wrong.append(f"each cell of {names[number]}")
        if not set(needs) <= set(names[:number]):
            wrong.append(f"what {names[number]} needs, as names of tasks above it, or none")
    return wrong


def states_of_the_tasks(task):
    """Name, kind, what it needs, and its state. The folders of the tasks are the truth, not the plan."""
    plan = read(task.folder / "project.md")
    dropped = [value.partition(":")[0].strip("` ") for value in values(plan, "Dropped")]
    states = []
    for row in table(text_under(plan, "Tasks"), *TASKS):
        name = row["Task"].strip("` ")
        folder = task.folder.parent / name
        ready = read(folder / "ready").strip()
        if name in dropped:
            state = "dropped"
        elif not (folder / "kind").exists():
            state = "new"
        else:
            state = f"READY at {ready[:8]}" if ready else "open"
        states.append((name, row["Kind"].strip("` "), state))
    return states


def each_task_is_ready(task):
    states = states_of_the_tasks(task)
    left = [(name, kind) for name, kind, state in states if state in ("new", "open")]
    if not left:
        return []
    name, kind = left[0]
    done = ", ".join(f"{name} {state}" for name, _, state in states)
    return [f"{len(left)} of {len(states)} tasks ({done}). Next: flow.py {name} {kind}"]
