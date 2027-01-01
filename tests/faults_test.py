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
                self.assertEqual((code, faults.is_caught(self.faults.parent, self.head())), (0, True) if answer == "caught" else (1, False))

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

    def test_more_than_the_limit_is_refused(self):
        for number in range(faults.MOST + 1):
            self.fault(f"f{number}", "s/2/3/ rate.sh")
        code, printed = self.try_faults()
        self.assertEqual((code, "21 faults are more than 20" in printed), (2, True))

    def test_after_a_repair_only_what_it_could_change_is_tried_again(self):
        self.fault("good", "s/2/3/ rate.sh")
        self.fault("missed", "s/1/9/ rate.sh")
        self.assertIn("kept from an earlier commit: 0, to try: 2", self.try_faults()[1])
        self.assertEqual(self.try_faults()[1].count("caught good"), 0, "only the missed one again")
        (self.faults / "missed.patch").unlink()
        (self.repo / "other").mkdir()
        rates = (self.repo / "tests/rate.sh").read_text()
        for name, text, kept in (
            ("other.sh", "x", 1),
            ("other/a_test.sh", "x", 1),
            ("rate.sh", "rate=2\nunused=1\nmore=1\n", 0),
            ("tests/helper.sh", "x", 0),
            ("tests/rate.sh", f"{rates}# x\n", 0),
        ):
            with self.subTest(name):
                self.commit(name, text)
                self.assertFalse(faults.is_caught(self.faults.parent, self.head()))
                code, printed = self.try_faults()
                self.assertEqual((code, f"commit: {kept}, to try: {1 - kept}" in printed), (0, True), printed)
        self.commit("tests/rate.sh", "true\n")
        self.assertEqual(self.try_faults()[0], 1, "a test that got weaker is found")

    def head(self):
        return self.sh("git rev-parse HEAD").stdout.strip()

    def fault(self, name, edit, head=HEAD):
        self.sh(f"sed -i.bak {edit} && git diff > .git/fault && git checkout -q . && rm -f *.bak tests/*.bak")
        (self.faults / f"{name}.patch").write_text(head + (self.repo / ".git/fault").read_text())

    def try_faults(self, command=TESTS):
        done = subprocess.run([sys.executable, SCRIPTS / "faults.py", "task", "HEAD", command], cwd=self.repo, env=self.env, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr


if __name__ == "__main__":
    unittest.main()
