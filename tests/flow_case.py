"""A throwaway repo with the notes of a finished task. Each test takes one thing away."""

import os
import re
import subprocess
import sys
import time

import faults
import promises
from steps import shape, task
from throwaway_repo import SCRIPTS, RepoTest

CHECK = "test -f built.txt"
PROMISES = """| Promise | Input | Today | After | Words |
|---|---|---|---|---|
| is-built | `make` | nothing | a file | "build it" |

Runner: unit: `test_promises` in app_test.py"""
PLAN = """## Goal
x
## Today
x
## Done when
it runs
## Tasks
| Task | Kind | Reason to change | You get | Undo | Needs |
|---|---|---|---|---|---|
| task | small | the build | it builds | easy | none |
| second | bug | the speed | it is fast | easy | task |
## Not in it
x
## Does not fit here
nothing"""
NOTES = {
    "trace": "## Path today\nmain\n## Owner\nthe parser\n## Run\n```\n# output\n```\n## Why it is so\ncommit 1a2b\n## Who else uses it\nnobody\nSafe because: nobody calls it\nProven: `rg parser` finds one place\nOther repos: not searched, no API\n## Not known\nnothing, ran it\n## Forecast\nbuilt.txt",
    "unclear": "None: the request has one sentence\n## Second reader\nfound nothing in the one sentence\n## Against the wish\nNo objection: read who runs the build, nobody else",
    "design": "".join(f"## {name}\nx\n" for name in shape.PAGE).replace("## Files\nx", "## Files\nReason: it is built\nRule: it is built\nPlaces: built.txt").replace("## Input and output\nx", f"## Input and output\n{PROMISES}") + f"## Later changes\none more kind: `twin.py`\nCheck: `{CHECK}`\nLint: none, no code\nApproved: \"yes, build it\"\nPage: VERSION\nDoor: two-way, one file\nData: none",
    "review": "Commit: HEAD\n## Cleaning\nx\n## Tried in the app\nTried: cart: the sum is right\nCompared: the examples: none\n## Request sentence by sentence\nx\n## Refused input\nx\n## Findings\nNone: read the diff",
    "pr": "Why",
}


def new_file(name):
    return f"diff --git a/{name} b/{name}\nnew file mode 100644\n--- /dev/null\n+++ b/{name}\n@@ -0,0 +1 @@\n+x\n"


class FlowCase(RepoTest):
    def setUp(self):
        super().setUp()
        (self.repo / "TESTING.md").write_text("Each `_test.py`: app_test.py, app_test.go, new_test.py, old_test.py, part_test.py, store_test.go, tests.py, web.test.js\n")
        self.commit("app.py", "print()")
        self.notes = self.repo / ".shaztack/task"

    def write_plan(self, folder, text):
        (folder / "project.md").write_text(text)
        version = re.search(r"----- page (\w+)", self.run_flow_of("big").stdout)
        (folder / "project.md").write_text(f"{text}\nApproved: \"yes\"\nPage: {version[1] if version else 'none'}\n")

    def flow_of(self, name, *kind):
        self.printed = self.run_flow_of(name, *kind).stdout
        return re.match(r"READY|OPEN: . of ., (.*?)\.", self.printed)[1] or "READY"

    def run_flow_of(self, name, *kind):
        command = [sys.executable, SCRIPTS / "flow.py", name, *kind]
        return subprocess.run(command, cwd=self.repo, env=self.env, capture_output=True, text=True)

    def flow(self, *kind):
        """The open step, or READY."""
        done = self.run_flow(*kind)
        found = re.match(r"READY|OPEN: . of ., (.*?)\.", done.stdout)
        self.assertIsNotNone(found, done.stderr)
        self.assertEqual(done.returncode, 0 if found[0] == "READY" else 1)
        return found[1] or found[0]

    def run_flow(self, *kind):
        command = [sys.executable, SCRIPTS / "flow.py", "task", *kind]
        return subprocess.run(command, cwd=self.repo, env=self.env, capture_output=True, text=True)

    def finish(self, kind, without=(), faults_in=()):
        self.run_flow(kind)
        self.build()
        for name in (name for name in NOTES if name not in without):
            self.note(name)
        self.break_it(faults_in)

    def break_it(self, files=()):
        """Three faults and a later change, with the records that faults.py and prove.sh leave. The scripts run for real in one test."""
        (self.notes / "faults").mkdir(exist_ok=True)
        for number, name in enumerate([*files, "wrong0.txt", "wrong1.txt", "wrong2.txt"][:3]):
            patch = f'Rule: "it is built"\nTest: test_built\n{new_file(name)}'
            (self.notes / f"faults/{number}.patch").write_text(patch)
        head = self.head()
        (self.notes / "faults/caught").write_text(faults.record(self.notes, head))
        self.see_the_promises_fail()
        trial = self.notes / "trial.patch"
        trial.write_text(new_file("twin.py"))
        with (self.notes.parent / "proof" / head).open("a") as proof:
            proof.write(f"git apply {trial} && ({CHECK})\n")

    def see_the_promises_fail(self, names="is-built"):
        """The record that promises.py leaves. The script runs for real in its own tests."""
        if not (self.notes / "design.md").exists():
            return
        (self.notes / "promises").mkdir(exist_ok=True)
        start = (self.notes / "kind").read_text().split()[1]
        before = os.getcwd()
        os.chdir(self.repo)
        key = promises.key_of(self.notes, start, self.head())
        os.chdir(before)
        (self.notes / "promises/seen").write_text(f"{key}\n{names}\n")

    def small_change(self):
        """Commits only its own file."""
        self.sh("echo x > built.txt && git add built.txt && git commit -qm built")
        self.proven()
        for name in ("trace", "unclear", "pr"):
            self.note(name)
        self.break_it()

    def build(self):
        self.commit("built.txt", str(time.time_ns()))
        self.proven()

    def proven(self):
        """The record that prove.sh leaves. The script runs for real in its own tests."""
        proof = self.notes.parent / "proof" / self.head()
        proof.parent.mkdir(exist_ok=True)
        proof.write_text(f"{CHECK}\n")

    def head(self):
        branch = self.repo / ".git/refs/heads/main"
        return (branch.read_text() if branch.exists() else self.sh("git rev-parse HEAD").stdout).strip()

    def trace(self):
        path = self.repo / ".shaztack/task/trace.md"
        return path.read_text() if path.exists() else ""

    def version_to_approve(self, text):
        """From the step itself, which knows the notes that its page shows."""
        asked = " ".join(shape.the_approved_page(text, task.Task(self.notes, "feature", None, None)))
        version = re.search(r"----- page (\w+)", asked)
        return version[1] if version else "none"

    def note(self, name, text=None):
        head = self.head()
        text = (text or NOTES[name]).replace("HEAD", head)
        if "VERSION" in text:
            text = text.replace("VERSION", self.version_to_approve(text))
        (self.repo / f".shaztack/task/{name}.md").write_text(text)
