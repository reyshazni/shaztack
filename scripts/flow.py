#!/usr/bin/env python3
"""Prints the rules of the next open step of a task, or READY. The first call names the kind.

The files in .shaztack/<task>/ are the state.
Exit 0: READY. Exit 1: a step is open. Exit 2: a wrong call, or a state that cannot be read.

steps/ has one file for each step: what it needs, and the rules that it prints. steps/kinds.py puts them in order.
notes/ reads the files of a task, source/ reads git and the code. Both never ask each other.
"""

import argparse
import re
import shlex
import sys

from notes.markdown import text_under, values
from notes.state import needed_checks, not_ours, read, write
from source import repo
from steps.break_on_purpose import trial_files
from steps.kinds import KINDS
from steps.know import knowledge_base
from steps.plan import states_of_the_tasks
from steps.task import SCRIPTS, SKILLS, Task, short


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("task", help="a short name, such as cancel-order")
    parser.add_argument("kind", nargs="?", choices=KINDS)
    args = parser.parse_args()
    if args.task == "proof" or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", args.task):
        parser.error("a task is a short name, such as cancel-order")
    try:
        task = open_task(repo.notes_folder() / args.task, args.kind)
    except ValueError as wrong:
        parser.error(str(wrong))

    return print_next_step(task)


def save(task):
    write(task.folder / "kind", f"{task.kind} {task.start or 'none'}\n")
    return task


def names_of_steps(kind):
    return [step.name for step in KINDS[kind]]


def open_task(folder, kind):
    """ValueError: the call or the state is wrong."""
    state, commit = folder / "kind", repo.last_commit()
    if not state.exists():
        if not kind:
            raise ValueError(f"this task is new, so name its kind: {', '.join(KINDS)}")
        if kind == "small" and not repo.has_code():
            raise ValueError(
                f"a project without code has no {kind} change: its first code gives the shape. Use feature"
            )
        folder.mkdir(exist_ok=True)
        write(folder / "not-ours", "".join(f"{file}\n" for file in repo.uncommitted()))
        return save(Task(folder, kind, commit, commit))

    found = re.fullmatch(rf"({'|'.join(KINDS)}) (none|[0-9a-f]{{40,64}})\s*", read(state))
    if not found:
        raise ValueError(f"{state} is broken. It holds one line: <kind> <commit where the task started, or none>")
    task = Task(folder, found[1], None if found[2] == "none" else found[2], commit)
    if kind in (None, task.kind):
        return task
    lost = [name for name in names_of_steps(task.kind) if name not in names_of_steps(kind)]
    if lost:
        raise ValueError(
            f"this task is a {task.kind} and cannot become {kind}, because it would skip: {', '.join(lost)}"
        )
    return save(task._replace(kind=kind))


def print_next_step(task):
    """The exit code: 1 for an open step, 0 for READY."""
    steps = KINDS[task.kind]
    for number, step in enumerate(steps, 1):
        missing = [item for evidence in step.evidence for item in evidence(task)]
        if missing:
            (task.folder / "ready").unlink(missing_ok=True)
            print(f"OPEN: {number} of {len(steps)}, {step.name}. Missing {'; '.join(missing)}")
            print_rules(step, task)
            return 1
    if task.kind == "project":
        print_finished_project(task)
        return 0
    write(task.folder / "ready", f"{task.commit}\n")
    print_ready(task)
    return 0


FOR_THE_USER = (
    ("design.md", "Approved", "Approved by the user"),
    ("design.md", "No testing page", "Tell the user: nothing says how this project tests"),
    ("design.md", "New way of testing", "Tell the user: there is a new way of testing"),
    ("design.md", "No promises", "Tell the user: no promise has a test"),
    ("design.md", "Runner inside", "Tell the user: the tests of the promises see private names"),
    ("design.md", "Promise test changed", "Tell the user: a test of a promise was changed"),
    ("old-tests.md", "Old test changed", "Tell the user: a test that was there before changed"),
    ("old-tests.md", "Switched off", "Tell the user: a test does not run or cannot fail"),
    ("faults.md", "No faults", "Tell the user: no test was tried with a fault"),
    ("review.md", "Not tried", "Tell the user: not tried in the app"),
    ("review.md", "Not compared", "Tell the user: old and new program were not compared"),
    ("review.md", "Refused", "Tell the user: a finding of the review stays"),
    ("design.md", "No data change", "Tell the user: files that look like a change of tables are none"),
    ("design.md", "No twin", "Tell the user: no later change was tried"),
    ("design.md", "Also touched", "Tell the user: a later change also needs an edit in"),
    ("design.md", "Together", "Tell the user: this task has more than one reason to change"),
    ("spread.md", "Together", "Tell the user: this has more than one reason to change, in one review"),
    ("../found.md", "Found", "Tell the user: a problem outside this task is open in found.md"),
)


def print_size_of_tests(task):
    before = repo.size_of_tests(task.start) if task.start else None
    after = repo.size_of_tests(task.commit)
    if after is not None:
        was = "" if before is None else f", before this task {before:.1f} times"
        print(f"Tests are {after:.1f} times the product code{was}. Above about 2, ask why")


def print_finished_project(task):
    plan = read(task.folder / "project.md")
    print(f"READY {task.folder.name}: {', '.join(f'{name} {state}' for name, _, state in states_of_the_tasks(task))}")
    for value in values(plan, "Dropped"):
        print(f"Tell the user: a task of the plan was dropped: {value}")
    print(f"Show the user the proof for each part of the plan:\n{text_under(plan, 'Done when')}")


def print_ready(task):
    print(f"READY {task.folder.name}: commit {task.commit}, proven with: {', '.join(needed_checks(task)) or 'nothing'}")
    for file, name, meaning in FOR_THE_USER:
        for value in values(read(task.folder / file), name):
            print(f"{meaning}: {value}")
    print_size_of_tests(task)
    trial = task.folder / "trial.patch"
    if trial.exists():
        print(f"A later change was tried. It touched: {', '.join(trial_files(task))}")
    long = read(task.folder / "comments.md").strip()
    if long:
        print(f"Tell the user: long comments stay: {long}")
    kb = knowledge_base()
    if kb:
        print(f"If this task taught something about the system, offer it to the user for {kb}, with the kb skill")
    left = repo.uncommitted()
    if left:
        print(f"Not committed, and there before the task or from the user: {short(left)}")
    gone = [file for file in not_ours(task) if file not in left]
    if gone:
        print(f"Tell the user: these changes of theirs are committed or changed now: {short(gone)}")
    messages = read(SKILLS / "go/playbooks/messages.md")
    print(f"\nEnd with this report to the user:\n{text_under(messages, 'End report')}")


def print_rules(step, task):
    again = f"python3 {shlex.quote(str(SCRIPTS / 'flow.py'))} {task.folder.name}"
    print(f"Do this step now as the rules below say, then run: {again}")
    for rule in step.rules:
        path = SKILLS / rule
        text = re.sub(r"\A---\n.*?\n---\n", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
        print(f"\n===== {path} (links start in {path.parent})\n")
        print(text.replace("<scripts>", str(SCRIPTS)))


if __name__ == "__main__":
    try:
        code = main()
    except Exception as error:  # Python ends with 1, which would mean an open step.
        print(f"flow.py cannot read the state, so nothing is READY: {error}", file=sys.stderr)
        code = 2
    sys.exit(code)
