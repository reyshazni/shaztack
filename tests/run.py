#!/usr/bin/env python3
"""Runs the tests next to each other, because most of them wait for git.

usage: run.py [<word>...]   only the tests whose name or file holds one of the words
"""

import os
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# More do not help: the time goes into starting git, and a Mac starts programs almost one after the other.
WORKERS = int(os.environ.get("WORKERS", "5"))
TESTS = Path(__file__).resolve().parent
FOLDERS = sorted(folder for folder in TESTS.iterdir() if folder.is_dir() and any(folder.glob("*_test.py")))
PATH = [str(path) for path in (*FOLDERS, TESTS, TESTS.parent / "scripts")]


def names(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from names(test)
        else:
            yield test.id()


def run(group):
    env = os.environ | {"PYTHONPATH": os.pathsep.join(PATH), "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run([sys.executable, "-m", "unittest", *group], env=env, capture_output=True, text=True)
    return done.returncode, done.stderr


def main(words):
    sys.dont_write_bytecode = True
    sys.path[:0] = PATH
    found = [name for folder in FOLDERS for name in names(unittest.TestLoader().discover(str(folder), "*_test.py"))]
    wanted = [name for name in found if not words or any(word in name for word in words)]
    workers = min(WORKERS, os.cpu_count() or 1)
    groups = [group for group in (wanted[start :: workers * 4] for start in range(workers * 4)) if group]
    with ThreadPoolExecutor(workers) as pool:
        results = list(pool.map(run, groups))
    failed = [text for code, text in results if code != 0]
    print("\n".join(failed) + f"{len(wanted)} tests, {'FAILED' if failed or not wanted else 'OK'}")
    return 1 if failed or not wanted else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
