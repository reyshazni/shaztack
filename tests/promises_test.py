"""promises.py: a test of a promise counts when the old code makes it fail, and only where the page says so."""

import subprocess
import sys
import unittest

from throwaway_repo import SCRIPTS, RepoTest

PAGE = """## Input and output
| Promise | Input | Today | After | Words |
|---|---|---|---|---|
| doubles | 2 | 2 | 4 | "twice" |
| keeps-zero | 0 | `0` | 0 | "zero stays" |

Runner: integration: tests/rate_test.sh
"""
RUNNER = """code=0
check() { got=$(sh rate.sh "$2"); [ "$got" = "$3" ] || { echo "FAIL $1: $got"; code=1; }; }
check doubles 2 4
check keeps-zero 0 0
exit $code
"""
TESTS = "sh tests/rate_test.sh"


class PromisesTest(RepoTest):
    def setUp(self):
        super().setUp()
        (self.repo / "tests").mkdir()
        self.commit("rate.sh", "echo $1\n")
        self.notes = self.repo / ".shaztack/task"
        self.notes.mkdir(parents=True)
        (self.repo / ".shaztack/.gitignore").write_text("*\n")
        (self.notes / "kind").write_text(f"feature {self.sh('git rev-parse HEAD').stdout}")
        (self.notes / "design.md").write_text(PAGE)
        self.commit("tests/rate_test.sh", RUNNER)
        self.commit("rate.sh", "echo $(($1 * 2))\n")

    def test_what_changes_fails_on_the_old_code_and_what_stays_passes(self):
        code, printed = self.try_promises()
        self.assertEqual(code, 0, printed)
        self.assertIn("failed on the old code: doubles\nstill need a fault that makes them fail: keeps-zero", printed)
        self.assertIn("doubles", (self.notes / "promises/seen").read_text())

    def test_the_page_and_the_old_code_must_agree(self):
        for change, wrong in (
            (("| 2 | 2 | 4 |", "| 2 | 4 | 4 |"), "doubles: fails on the old code, but the page says that it stays"),
            (("| `0` | 0 |", "| 1 | 0 |"), "keeps-zero: passes on the old code, but the page says that it changes"),
        ):
            with self.subTest(wrong):
                (self.notes / "design.md").write_text(PAGE.replace(*change))
                code, printed = self.try_promises()
                self.assertEqual((code, wrong in printed), (1, True), printed)
                self.assertFalse((self.notes / "promises/seen").exists())

    def test_old_code_that_cannot_run_the_tests_shows_nothing(self):
        self.commit("new.sh", "")
        self.commit("tests/rate_test.sh", f". ./new.sh || exit 2\n{RUNNER}")
        code, printed = self.try_promises()
        self.assertEqual(code, 0, printed)
        self.assertIn("still need a fault that makes them fail: doubles, keeps-zero", printed)

    def test_what_proves_nothing_is_an_error(self):
        for command, why in (
            ("false", "fail on the new code"),
            (f"echo run doubles; {TESTS}", "names doubles also when it passes"),
        ):
            with self.subTest(why):
                code, printed = self.try_promises(command)
                self.assertEqual((code, why in printed), (2, True), printed)

    def try_promises(self, command=TESTS):
        done = subprocess.run([sys.executable, SCRIPTS / "promises.py", "task", "HEAD", command], cwd=self.repo, env=self.env, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr


if __name__ == "__main__":
    unittest.main()
