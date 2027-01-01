#!/usr/bin/env python3
"""Runs the tests of the promises on the old code, so that somebody saw them fail before the change.

usage: promises.py <task> <commit> '<test command>'

The promises are the table under "## Input and output" in design.md: Promise, Input, Today, After, Words.
A test prints the name of its promise when it fails. The line `Runner:` below the table names the type and the
test files. They are put on the commit where the task started. A promise that changes must fail there, and one where
"Today" and "After" are the same must pass there. If the old code cannot run them, a planted fault must do it.
Exit 0: the record is kept. Exit 1: the page or a test is wrong. Exit 2: nothing could be tried.
"""

import hashlib
import re
import subprocess
import sys
import time
from pathlib import Path

import faults
import repo
from markdown import names_file, table, text_under, values

COLUMNS = ("Promise", "Input", "Today", "After", "Words")
PLACE = "Input and output"
TYPES = ("unit", "integration", "end-to-end")


def on_the_page(design):
    """Name and if it changes, in the order of the page."""
    rows = table(text_under(design, PLACE), *COLUMNS)
    return {plain(row["Promise"]): plain(row["Today"]) != plain(row["After"]) for row in rows}


def plain(cell):
    return " ".join(cell.replace("`", "").split())


def wrong_on_the_page(design):
    names = [plain(row["Promise"]) for row in table(text_under(design, PLACE), *COLUMNS)]
    wrong = []
    if not names:
        wrong.append(f'under "## {PLACE}" the table | {" | ".join(COLUMNS)} | with the promises')
    unclear = [name for name in names if not re.fullmatch(r"\w[\w-]*", name) or names.count(name) > 1]
    if unclear:
        wrong.append(f"for each promise an own name in one word, such as unknown-project, not: {', '.join(unclear)}")
    runners = values(text_under(design, PLACE), "Runner")
    if not runners or not all(re.match(rf"`?({'|'.join(TYPES)})`?:", runner) for runner in runners):
        types = ", ".join(TYPES)
        wrong.append(f'below the table a line "Runner: <{types}>: <the test file and its function>" for each type')
    return wrong


def named_in(text, names):
    return {name for name in names if re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text)}


def runner_files(design, start, commit):
    runner = "\n".join(values(text_under(design, PLACE), "Runner"))
    return [name for name in repo.changed(start, commit) if names_file(runner, name)]


def inside_the_package(design, start, commit):
    """New Go tests that see private names. They do not build any more when the code moves."""
    there = repo.names_of(start) if start else []
    new = [name for name in runner_files(design, start, commit) if name.endswith("_test.go") and name not in there]
    return [name for name in new if not re.search(r"(?m)^package \w+_test$", repo.text_of(commit, name))]


def key_of(folder, start, commit):
    """Changes when the page, the old code or a test of a promise changes. A repair of the product keeps the record."""
    design = faults.text_of(folder / "design.md")
    files = runner_files(design, start, commit)
    contents = [f"{name} {repo.output('git', 'rev-parse', f'{commit}:{name}')}" for name in files]
    parts = [start, text_under(design, PLACE), *contents]
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()


def failed_on_the_old_code(folder, start, commit):
    """None without a record for these tests."""
    record = folder / "promises/seen"
    key, *names = faults.text_of(record).splitlines() if record.exists() else [""]
    return set(names) if key == key_of(folder, start, commit) else None


def main(task, commit, command):
    folder = Path(repo.output("sh", Path(__file__).with_name("notes.sh"))) / task
    design = faults.text_of(folder / "design.md")
    wrong = wrong_on_the_page(design)
    if wrong:
        raise ValueError(f"design.md needs {', and '.join(wrong)}")
    commit = repo.output("git", "rev-parse", "--verify", f"{commit}^{{commit}}")
    start = faults.text_of(folder / "kind").split()[1]
    if start == "none" or not repo.had_code(start):
        raise ValueError("there is no old code. Plant a fault for each promise instead, with faults.py")
    promises = on_the_page(design)
    (folder / "promises").mkdir(exist_ok=True)
    limit = pass_on_the_new_code(folder, commit, command, promises)
    (folder / "promises/seen").unlink(missing_ok=True)
    output, code = on_old_code(folder, start, commit, command, limit)
    failed = named_in(output, promises) if code != 0 else set()
    print(f"The output of the old code is in {folder / 'promises/old.log'}")
    if code != 0 and not failed:
        print("The old code cannot run these tests, so each promise needs a fault, with faults.py")
    elif differs_from_the_page(promises, failed):
        return 1
    lines = [key_of(folder, start, commit), *sorted(failed)]
    (folder / "promises/seen").write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
    left = [name for name in promises if name not in failed]
    print(f"failed on the old code: {', '.join(sorted(failed)) or 'none'}")
    print(f"still need a fault that makes them fail: {', '.join(left) or 'none'}")
    return 0


def pass_on_the_new_code(folder, commit, command, promises):
    log = folder / "promises/new.log"
    started = time.monotonic()
    with repo.clean_copy(commit) as copy:
        code = faults.run(command, copy, log, limit=None)
    if code != 0:
        raise ValueError(f"the tests fail on the new code, see {log}")
    printed = named_in(faults.text_of(log), promises)
    if printed:
        names = ", ".join(sorted(printed))
        raise ValueError(f"the output names {names} also when it passes. Use a command that names only what fails")
    return 3 * (time.monotonic() - started) + 60


def on_old_code(folder, start, commit, command, limit):
    log = folder / "promises/old.log"
    files = runner_files(faults.text_of(folder / "design.md"), start, commit)
    with repo.clean_copy(start) as copy:
        if files:
            repo.output("git", "-C", copy, "checkout", "-q", commit, "--", *files)
        code = faults.run(command, copy, log, limit)
    return faults.text_of(log), code


def differs_from_the_page(promises, failed):
    reason = {
        True: "passes on the old code, but the page says that it changes",
        False: "fails on the old code, but the page says that it stays",
    }
    wrong = [f"{name}: {reason[changes]}" for name, changes in promises.items() if changes != (name in failed)]
    if wrong:
        print("WRONG, the test or the page:\n" + "\n".join(wrong))
    return bool(wrong)


if __name__ == "__main__":
    try:
        task, commit, command = sys.argv[1:]
    except ValueError:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    try:
        code = main(task, commit, command)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"nothing is proven: {error}", file=sys.stderr)
        code = 2
    sys.exit(code)
