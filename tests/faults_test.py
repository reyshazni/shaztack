"""faults.py: a fault counts only when the product is broken and the named test fails."""

import subprocess
import sys
import unittest

from throwaway_repo import SCRIPTS, RepoTest

sys.path.insert(0, str(SCRIPTS))
import faults

TESTS = "sh tests/rate.sh"
HEAD = 'Rule: "the rate is 2"\nTest: test_rate\n'


class FaultsTest(RepoTest):
    def setUp(self):
        super().setUp()
        (self.repo / "tests").mkdir()
        self.commit("tests/rate.sh", '. ./rate.sh\ntest "$rate" = 2 || { echo FAIL test_rate; exit 1; }\n')
        self.commit("rate.sh", "rate=2\nunused=1\n")
        self.faults = self.repo / ".shaztack/task/faults"
        self.faults.mkdir(parents=True)

    def test_what_counts_as_caught(self):
        cases = {
            "a wrong value": ("s/2/3/ rate.sh", HEAD, "caught"),
            "no test looks": ("s/1/9/ rate.sh", HEAD, "all tests pass"),
            "another test fails": ("s/2/3/ rate.sh", HEAD.replace("rate\n", "other\n"), "does not name"),
            "no rule": ("s/2/3/ rate.sh", "Test: test_rate\n", "Rule:"),
            "the test is broken": ("s/2/3/ tests/rate.sh", HEAD, "changes a test"),
        }
        for name, (edit, head, answer) in cases.items():
            with self.subTest(name):
                self.fault("one", edit, head)
                code, printed = self.try_faults()
                self.assertIn(answer, printed)
                self.assertEqual((code, (self.faults / "caught").exists()), (0, True) if answer == "caught" else (1, False))

    def test_each_fault_starts_from_the_clean_commit(self):
        self.fault("a", "s/2/3/ rate.sh")
        self.fault("b", "s/1/9/ rate.sh")
        code, printed = self.try_faults()
        self.assertEqual((code, "caught a" in printed, "MISSED b: all tests pass" in printed), (1, True, True))

    def test_tests_that_fail_without_a_fault_prove_nothing(self):
        self.fault("one", "s/2/3/ rate.sh")
        self.assertEqual(self.try_faults("echo test_rate; false")[0], 2)

    def test_an_unstable_test_proves_nothing(self):
        self.fault("one", "s/2/3/ rate.sh")
        once = self.repo.parent / "once"
        code, printed = self.try_faults(f"mkdir '{once}' && {TESTS}")
        self.assertEqual((code, "failed once" in printed), (2, True))

    def test_a_name_that_is_printed_without_a_fault_proves_nothing(self):
        self.fault("one", "s/2/3/ rate.sh")
        code, printed = self.try_faults(f"echo running test_rate; {TESTS}")
        self.assertEqual((code, "also when it passes" in printed), (1, True))

    def test_a_plan_that_takes_too_long_is_refused(self):
        self.fault("one", "s/2/3/ rate.sh")
        one = [self.faults / "one.patch"]
        faults.refuse_a_slow_plan(one * 10, 60)
        with self.assertRaisesRegex(ValueError, "11 minutes.*test_rate"):
            faults.refuse_a_slow_plan(one * 11, 60)

    def fault(self, name, edit, head=HEAD):
        self.sh(f"sed -i.bak {edit} && git diff > .git/fault && git checkout -q . && rm -f *.bak tests/*.bak")
        (self.faults / f"{name}.patch").write_text(head + (self.repo / ".git/fault").read_text())

    def try_faults(self, command=TESTS):
        done = subprocess.run([sys.executable, SCRIPTS / "faults.py", "task", "HEAD", command], cwd=self.repo, env=self.env, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr


if __name__ == "__main__":
    unittest.main()
