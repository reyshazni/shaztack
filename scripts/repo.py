"""What git knows about the checkout. No other file of the flow calls git."""

import hashlib
import os
import subprocess
from pathlib import Path


def last_commit():
    return output("git", "rev-parse", "HEAD") if succeeds("git", "rev-parse", "--verify", "--quiet", "HEAD") else None


def builds_on(commit, start):
    return succeeds("git", "merge-base", "--is-ancestor", start, commit)


def has_code():
    files = [Path(name) for name in entries("git", "ls-files", "-z", ":/")]
    return any(file.suffix not in ("", ".md", ".txt") for file in files)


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


def succeeds(*command):
    return subprocess.run(command, stdout=subprocess.DEVNULL, check=False).returncode == 0


def output(*command):
    return subprocess.run(command, stdout=subprocess.PIPE, encoding="utf-8", check=True).stdout.rstrip("\n")
