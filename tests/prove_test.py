"""prove.sh: only a check in a clean copy of the commit is a proof."""

import unittest

from throwaway_repo import RepoTest


class ProveTest(RepoTest):
    def test_a_good_commit_is_proven(self):
        self.assertEqual(self.prove("HEAD", "grep -q good good.txt"), (0, "PROVEN"))

    def test_a_failing_check_is_not(self):
        self.assertEqual(self.prove("HEAD", "exit 7"), (1, "FAILED"))

    def test_a_file_that_was_not_committed_does_not_count(self):
        (self.repo / "forgotten.txt").write_text("here")
        self.assertEqual(self.prove("HEAD", "test -f forgotten.txt"), (1, "FAILED"))

    def test_an_older_commit_is_checked_as_it_was(self):
        self.commit("good.txt", "changed")
        self.assertEqual(self.prove("HEAD~1", "grep -q good good.txt"), (0, "PROVEN"))

    def test_a_check_that_fails_later_takes_back_its_proof(self):
        flag = self.repo.parent / "flag"
        flag.touch()
        self.prove("HEAD", "true")
        self.assertEqual(self.prove("HEAD", f"test -f {flag}"), (0, "PROVEN"))
        flag.unlink()
        self.assertEqual(self.prove("HEAD", f"test -f {flag}"), (1, "FAILED"))
        proof = self.repo / ".shaztack/proof" / self.sh("git rev-parse HEAD").stdout.strip()
        self.assertEqual(proof.read_text(), "true\n")

    def test_an_unknown_commit_is_an_error(self):
        self.assertEqual(self.prove("nope", "true")[0], 2)

    def test_it_leaves_nothing_behind(self):
        self.prove("HEAD", "touch new.txt; false")
        self.assertEqual(self.sh("git worktree list").stdout.count("\n"), 1)
        self.assertEqual(self.sh("git status --porcelain").stdout, "")


if __name__ == "__main__":
    unittest.main()
