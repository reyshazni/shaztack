#!/usr/bin/env python3
"""Puts each fault of a task into a clean copy of a commit, one at a time. The named test must fail.

usage: faults.py <task> <commit> '<test command>' [--slow]

A fault is a file .shaztack/<task>/faults/<name>.patch: a line `Rule: "<words of the request>"`,
a line `Test: <name of the test, as the test run prints it>`, then a `git diff` that breaks the product.
The output of each run is kept next to it as <name>.log.
After a repair, a fault that was caught before is kept, and not tried again, if its files and the tests next to its test
did not change. Delete the file `caught` in the folder of the faults to try all of them again.
More than 20 faults are refused. Each fault runs the whole command, so a plan of more than 10 minutes is refused before
the first fault.
--slow allows it, for a command that is already as narrow as it can be.
Exit 0: all caught, and the record is kept. Exit 1: a fault was not caught. Exit 2: nothing could be tried.
"""

import hashlib
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import repo
from markdown import values

MINUTES = 10
MOST = 20


def patches(folder):
    return sorted((folder / "faults").glob("*.patch"))


def record(folder, commit):
    """What the file `caught` holds when each of these faults was caught on this commit."""
    return f"{commit}\n" + "".join(line_of(patch) for patch in patches(folder))


def line_of(patch):
    return f"{hashlib.sha256(patch.read_bytes()).hexdigest()} {patch.name}\n"


def still_caught(folder, commit):
    """The faults that an earlier commit caught, where nothing changed that could let them through now."""
    caught = folder / "faults/caught"
    before, *lines = text_of(caught).splitlines(keepends=True) if caught.exists() else [""]
    before = before.strip()
    if not before or not repo.succeeds("git", "cat-file", "-e", f"{before}^{{commit}}"):
        return []
    changed = repo.touched(before, commit)
    return [patch for patch in patches(folder) if line_of(patch) in lines and not is_affected(patch, commit, changed)]


def is_affected(patch, commit, changed):
    """A helper next to the test can make it weaker too, so its whole folder counts."""
    words = re.findall(r"\w+", "".join(values(text_of(patch), "Test")[:1]))
    tests = repo.tests_with(max(words, key=len), commit) if words else []
    folders = {Path(name).parent for name in tests}
    beside = [name for name in changed if repo.is_test(name) and Path(name).parent in folders]
    return not tests or bool(beside) or not set(files_of(patch)).isdisjoint(changed)


def needed(start, commit):
    """One for each 100 new lines of the product, so that a small change stays cheap."""
    return min(12, max(1, repo.new_product_lines(start, commit) // 100))


def files_hit(folder):
    return {name for patch in patches(folder) for name in files_of(patch)}


def files_of(patch):
    return re.findall(r"^diff --git a/(.+) b/", text_of(patch), re.MULTILINE)


def idle_tests(folder, start, commit):
    """New tests that failed under no fault. A table of cases counts as one."""
    logs = "\n".join(text_of(log) for log in (patch.with_suffix(".log") for patch in patches(folder)) if log.exists())
    return [name for name in repo.new_tests(start, commit) if not re.search(rf"{re.escape(name)}\b", logs)]


def is_caught(folder, commit):
    caught = folder / "faults/caught"
    return caught.exists() and caught.read_text(encoding="utf-8") == record(folder, commit)


def main(task, commit, command, slow=False):
    folder = Path(repo.output("sh", Path(__file__).with_name("notes.sh"))) / task
    commit = repo.output("git", "rev-parse", "--verify", f"{commit}^{{commit}}")
    if not patches(folder):
        raise ValueError(f"no fault in {folder / 'faults'}")
    if len(patches(folder)) > MOST:
        raise ValueError(
            f"{len(patches(folder))} faults are more than {MOST}. Keep one for each rule, and first the ones "
            "where a wrong result looks right"
        )
    kept = still_caught(folder, commit)
    faults = [patch for patch in patches(folder) if patch not in kept]
    print(f"kept from an earlier commit: {len(kept)}, to try: {len(faults)}", flush=True)
    caught = [*kept, *(caught_now(faults, commit, command, slow) if faults else [])]
    lines = [line_of(patch) for patch in sorted(caught)]
    (folder / "faults/caught").write_text("".join([f"{commit}\n", *lines]), encoding="utf-8")
    if not is_caught(folder, commit):
        return 1
    print(f"ALL CAUGHT {commit}")
    return 0


def caught_now(faults, commit, command, slow):
    with tempfile.TemporaryDirectory() as temp:
        copy = Path(temp).resolve() / "tree"
        repo.output("git", "-c", "core.hooksPath=/dev/null", "worktree", "add", "-q", "--detach", copy, commit)
        try:
            return try_each(faults, copy, command, slow)
        finally:
            repo.succeeds("git", "worktree", "remove", "--force", copy)


def try_each(faults, copy, command, slow):
    """The ones that were caught."""
    log = faults[0].with_name("no-fault.log")
    started = time.monotonic()
    if run(command, copy, log, limit=None) != 0:
        raise ValueError(f"the tests fail without a fault, see {log}")
    limit = 3 * (time.monotonic() - started) + 10
    passing = text_of(log)
    started = time.monotonic()
    if run(command, copy, log, limit) != 0:
        raise ValueError(
            f"the tests passed once and failed once without a fault, see {log}. Repair the unstable test first"
        )
    # The second run is the honest measure, because the first one also builds.
    if not slow:
        refuse_a_slow_plan(faults, time.monotonic() - started)
    caught = []
    for fault in faults:
        # Ignored files stay, because they can hold installed dependencies.
        repo.output("git", "-C", copy, "reset", "-q", "--hard")
        repo.output("git", "-C", copy, "clean", "-qfd")
        problem = why_missed(fault, copy, command, limit, passing)
        if not problem:
            caught.append(fault)
        print(f"{'MISSED' if problem else 'caught'} {fault.stem}{': ' if problem else ''}{problem or ''}", flush=True)
    return caught


def refuse_a_slow_plan(faults, seconds):
    minutes = seconds * len(faults) / 60
    if minutes <= MINUTES:
        return
    names = sorted({name.strip("`") for fault in faults for name in values(text_of(fault), "Test")})
    raise ValueError(
        f"{len(faults)} faults of {seconds:.0f} seconds each take {minutes:.0f} minutes, the limit is {MINUTES}. "
        f"Run only the new tests and the ones that the faults name: {', '.join(names)}"
    )


def why_missed(fault, copy, command, limit, passing):
    name, problem = named_test(fault, copy, passing)
    if problem:
        return problem
    repo.output("git", "-C", copy, "apply", fault)
    log = fault.with_suffix(".log")
    code = run(command, copy, log, limit)
    if code is None:
        return "the tests hang. Choose a fault that ends"
    if code == 0:
        return "all tests pass"
    if name not in text_of(log):
        return f"the run failed, but its output does not name {name}, see {log}. A crash is no proof"
    return None


def named_test(fault, copy, passing):
    """The test that must fail, and why this fault cannot be tried."""
    head = text_of(fault).partition("diff --git ")[0]
    if not values(head, "Rule") or not values(head, "Test"):
        return None, 'it needs a line "Rule:" and a line "Test:" above the diff'
    name = values(head, "Test")[0].strip("`")
    if name in passing:
        return name, f"the output names {name} also when it passes. Use a command that names only what fails"
    if not repo.succeeds("git", "-C", copy, "apply", "--check", fault):
        return name, "the patch does not apply to this commit"
    if any(repo.is_test(file) for file in repo.names_in(fault, copy)):
        return name, "it changes a test. Break the product"
    return name, None


def text_of(log):
    return log.read_text(encoding="utf-8", errors="replace")


def run(command, copy, log, limit):
    """The exit code, or None after the limit in seconds."""
    # Python would reuse the bytecode of the code before the fault.
    env = os.environ | {"PYTHONDONTWRITEBYTECODE": "1"}
    with log.open("wb") as output:
        process = subprocess.Popen(
            command,
            shell=True,
            cwd=copy,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=output,
            start_new_session=True,
        )
        try:
            return process.wait(limit)
        except subprocess.TimeoutExpired:
            return None
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()


if __name__ == "__main__":
    try:
        task, commit, command = (word for word in sys.argv[1:] if word != "--slow")
    except ValueError:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    try:
        code = main(task, commit, command, slow="--slow" in sys.argv)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"nothing is proven: {error}", file=sys.stderr)
        code = 2
    sys.exit(code)
