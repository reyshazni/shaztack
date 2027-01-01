"""A repo that lives for one test, with a fake keel around it."""

import atexit
import os
import shutil
import subprocess
import tempfile
import unittest
from functools import cache
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


ENV = os.environ | {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}


@cache
def first_repo():
    """Made once in each process and then copied, because each call of git costs time."""
    repo = Path(tempfile.mkdtemp()) / "repo"
    atexit.register(shutil.rmtree, repo.parent, ignore_errors=True)
    start = (
        "git init -q -b main . && git config user.name dev && git config user.email dev@example.com"
        " && git config gc.auto 0 && git config maintenance.auto false"
        " && echo good > good.txt && git add -A && git commit -qm 'change good.txt'"
    )
    repo.mkdir()
    subprocess.run(start, shell=True, cwd=repo, env=ENV, check=True)
    return repo


class RepoTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name).resolve() / "repo"
        self.env = dict(ENV)
        shutil.copytree(first_repo(), self.repo)

    def prove(self, commit, check):
        done = subprocess.run(["sh", SCRIPTS / "prove.sh", commit, check], cwd=self.repo, env=self.env, capture_output=True, text=True)
        return done.returncode, done.stdout.partition(" ")[0]

    def commit(self, name, text):
        (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / name).write_text(text)
        self.sh(f"git add -A && git commit -qm 'change {name}'")

    def sh(self, command):
        return subprocess.run(command, shell=True, cwd=self.repo, env=self.env, capture_output=True, text=True, check=True)

    def workspace(self, name):
        """What `keel workspace` leaves around the repo."""
        kb = self.repo.parent / name
        kb.mkdir()
        (kb / "keel.yaml").touch()
        (self.repo.parent / ".claude").mkdir(exist_ok=True)
        (self.repo.parent / ".claude/settings.json").write_text('{"permissions": {"allow": ["Bash(keel search:*)"]}}')
        return kb

    def fake_keel(self):
        kb = self.repo.parent / "elsewhere/my kb"
        kb.mkdir(parents=True)
        (kb / "keel.yaml").touch()
        keel = self.repo.parent / "keel"
        keel.write_text("#!/bin/sh\nprintf '%s|' \"$@\"\n")
        keel.chmod(0o755)
        self.env["PATH"] = f"{self.repo.parent}:{self.env['PATH']}"
        return kb
