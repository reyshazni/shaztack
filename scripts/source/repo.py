"""What git knows about the checkout. No other file of the flow calls git."""

import hashlib
import os
import re
import subprocess
import tempfile
from contextlib import contextmanager
from functools import cache
from pathlib import Path


def notes_folder():
    """The folder .shaztack of the main checkout, also from a linked one. notes/folder.sh is the same for a shell."""
    main = output("git", "worktree", "list", "--porcelain").split("\n", 1)[0][len("worktree ") :]
    folder = Path(main) / ".shaztack"
    folder.mkdir(exist_ok=True)
    (folder / ".gitignore").write_text("*\n", encoding="utf-8")
    return folder


def last_commit():
    found = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "HEAD"], stdout=subprocess.PIPE, check=False)
    return found.stdout.decode().strip() or None


def builds_on(commit, start):
    return succeeds("git", "merge-base", "--is-ancestor", start, commit)


def is_code(name):
    return Path(name).suffix not in ("", ".md", ".txt", ".json", ".lock", ".sum", ".csv", ".svg")


def has_code():
    return any(is_code(name) for name in entries("git", "ls-files", "-z", ":/"))


@cache
def names_of(commit):
    return entries("git", "ls-tree", "-r", "--full-tree", "--name-only", "-z", commit)


def text_of(commit, name):
    return output("git", "show", f"{commit}:{name}")


def had_code(commit):
    return any(is_code(name) for name in (names_of(commit) if commit else []))


def is_test(name):
    """By the names that test runners look for."""
    return is_code(name) and bool(re.search(r"(^|[/_.-])(tf)?(tests?|specs?)([/_.-]|$)|Tests?\.\w+$", name))


@cache
def states(start, commit):
    """Each file that differs, with the letter of git for it, such as A, M or D."""
    parts = between(start, commit, "--name-status")
    return dict(zip(parts[1::2], parts[::2]))


def changed(start, commit):
    """The files that differ and still exist."""
    return [name for name, state in states(start, commit).items() if state != "D"]


@contextmanager
def clean_copy(commit):
    with tempfile.TemporaryDirectory() as temp:
        copy = Path(temp).resolve() / "tree"
        output("git", "-c", "core.hooksPath=/dev/null", "worktree", "add", "-q", "--detach", copy, commit)
        try:
            yield copy
        finally:
            succeeds("git", "worktree", "remove", "--force", copy)


def lines_taken_from(names, start, commit):
    """The files that lost or changed a line in any commit of the task. A new line alone is no change."""
    if not names:
        return []
    since = f"{start}..{commit}" if start else commit
    files = [f":/{name}" for name in names]
    log = entries("git", "log", "--no-renames", "--format=", "--numstat", "-z", since, "--", *files)
    counts = [entry.strip().split("\t", 2) for entry in log]
    return list(dict.fromkeys(name for _, gone, name in counts if gone not in ("0", "-")))


def size_of_tests(commit):
    """How many times larger the tests are than the product, without generated files. None without a product."""
    tests = product = 0
    for entry in entries("git", "ls-tree", "-r", "-l", "--full-tree", "-z", commit):
        about, name = entry.split("\t", 1)
        size = about.split()[-1]
        if size == "-" or not is_code(name) or re.search(r"generated|\.gen\.|\.pb\.|(^|/)(vendor|node_modules)/", name):
            continue
        if is_test(name):
            tests += int(size)
        elif is_program(name):
            product += int(size)
    return tests / product if product else None


def old_tests_changed(start, commit):
    """Also the ones that are gone."""
    names = [name for name, state in states(start, commit).items() if state in ("M", "D")]
    return [name for name in names if is_test(name)]


def touched(start, commit):
    """Also the files that are gone."""
    return list(states(start, commit))


def tests_with(word, commit):
    """The test files of a commit that hold this word."""
    found = subprocess.run(
        ["git", "grep", "-lzwF", "--full-name", "-e", word, commit, "--", ":/"], stdout=subprocess.PIPE, check=False
    ).stdout.decode("utf-8", "surrogateescape")
    names = [entry.partition(":")[2] for entry in found.split("\0") if entry]
    return [name for name in names if is_test(name)]


def edited_by_hand(start, commit):
    """The files of the product that existed and changed. New files and generated ones are no spread."""
    names = [name for name, state in states(start, commit).items() if state == "M"]
    return [name for name in names if is_code(name) and not is_test(name) and not is_generated(commit, name)]


def changes_of_tables(start, commit):
    """The files of the product that change tables or indexes: a migration, a schema, or SQL inside the code."""
    sql = "(CREATE|create|ALTER|alter|DROP|drop) ((UNIQUE|unique) )?(TABLE|table|INDEX|index)"
    with_sql = between(start, commit, "--name-only", f"-G{sql}")
    folders = r"(^|/)(migrations?|migrate|alembic)/|(^|/)schema\.(rb|sql)$|\.prisma$"
    named = [name for name in changed(start, commit) if re.search(folders, name)]
    return [name for name in dict.fromkeys([*named, *with_sql]) if is_code(name) and not is_test(name)]


def is_program(name):
    """Code that a test can run. A plan or a policy checks the rest, such as Terraform and manifests."""
    data = (".tf", ".tfvars", ".hcl", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".html", ".css", ".xml")
    return is_code(name) and not is_test(name) and Path(name).suffix not in data


def new_tests(start, commit):
    """The names of the test functions that the task added, for Python, Go, JavaScript and Rust."""
    files = [name for name in changed(start, commit) if is_test(name)]
    if not files:
        return []
    diff = output(
        "git", "diff", "--no-renames", "-U0", start or empty_tree(), commit, "--", *(f":/{name}" for name in files)
    )
    added = "\n".join(line[1:] for line in diff.splitlines() if line.startswith("+"))
    named = re.findall(r"\bdef (test\w+)|\bfunc (Test\w+)|\bfn (\w*test\w*)|\b(?:it|test)\(\s*['\"`](.+?)['\"`]", added)
    return list(dict.fromkeys(next(filter(None, names)) for names in named))


def added_lines(start, commit, name):
    """Each new line of a file with its number."""
    diff = output("git", "diff", "--no-renames", "-U0", start or empty_tree(), commit, "--", f":/{name}")
    found, number = [], 0
    for line in diff.splitlines():
        place = re.match(r"@@ -\S+ \+(\d+)", line)
        if place:
            number = int(place[1])
        elif number and line.startswith("+"):
            found.append((number, line[1:]))
            number += 1
    return found


def is_generated(commit, name):
    head = subprocess.run(["git", "show", f"{commit}:{name}"], stdout=subprocess.PIPE, check=True).stdout[:2000]
    return re.search(rb"(?i)code generated|do not edit|@generated", head) is not None


def new_product_lines(start, commit):
    """Without tests. A binary file has no lines."""
    counts = between(start, commit, "--numstat")
    added = [entry.split("\t", 2) for entry in counts]
    return sum(int(lines) for lines, _, name in added if lines != "-" and is_code(name) and not is_test(name))


@cache
def empty_tree():
    return output("git", "hash-object", "-t", "tree", "/dev/null")


@cache
def names_in(patch, top):
    """The files that a patch changes, from the top folder of a checkout."""
    names = [line.split("\t")[-1] for line in entries("git", "-C", top, "apply", "--numstat", "-z", patch)]
    return [name for name in names if name]


@cache
def uncommitted():
    """One line for each file: "<state> <path>". The state of a tracked file changes with its content.

    An untracked file keeps its state, because tools write to their own untracked files all the time.
    """
    top = Path(output("git", "rev-parse", "--show-toplevel"))
    worktrees = [line[len("worktree ") :] for line in output("git", "worktree", "list", "--porcelain").splitlines()]
    lines = []
    for entry in entries("git", "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all"):
        code, name = entry[:2], entry[3:]
        if str(top / name) not in worktrees:
            lines.append(f"{'untracked' if code == '??' else fingerprint(top / name)} {name}")
    return lines


def fingerprint(path):
    if not path.is_file():
        return "gone"
    mode = b"run" if os.access(path, os.X_OK) else b""
    return hashlib.sha256(mode + path.read_bytes()).hexdigest()[:12]


def entries(*command):
    return [entry for entry in output(*command).split("\0") if entry]


@cache
def between(start, commit, *options):
    """What `git diff` says about two commits. That never changes, and several steps ask for the same."""
    return tuple(entries("git", "diff", "--no-renames", *options, "-z", start or empty_tree(), commit))


def succeeds(*command):
    return subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False).returncode == 0


def output(*command):
    done = subprocess.run(command, stdout=subprocess.PIPE, encoding="utf-8", errors="surrogateescape", check=True)
    return done.stdout.rstrip("\n")
