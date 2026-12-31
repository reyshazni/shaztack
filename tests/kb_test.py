"""kb.sh: finds the one knowledge base of a repo, and nothing else."""

import subprocess
import tempfile
import unittest

from throwaway_repo import SCRIPTS, RepoTest


class KbTest(RepoTest):
    def test_kb_runs_keel_in_the_kb_of_the_repo(self):
        kb = self.fake_keel()
        self.sh(f"git config shaztack.kb '{kb}'")
        found = self.kb("search", "two words", "--json")
        self.assertEqual((found.returncode, found.stdout), (0, f"-C|{kb}|search|two words|--json|"))

    def test_kb_is_optional(self):
        self.fake_keel()
        self.assertEqual(self.kb("search", "x").returncode, 3)

    def test_a_wrong_kb_folder_is_an_error_and_not_no_kb(self):
        self.fake_keel()
        self.sh("git config shaztack.kb /does/not/exist")
        self.assertEqual(self.kb("search", "x").returncode, 1)

    def test_the_kb_of_the_keel_workspace_is_found(self):
        self.fake_keel()
        kb = self.workspace("team-kb")
        self.assertEqual(self.kb().stdout.strip(), str(kb))
        self.assertEqual(self.kb("search", "x").stdout, f"-C|{kb}|search|x|")
        away = tempfile.TemporaryDirectory()
        self.addCleanup(away.cleanup)
        self.sh(f"git worktree add -q --detach '{away.name}/tree'")
        done = subprocess.run(["sh", SCRIPTS / "kb.sh"], cwd=f"{away.name}/tree", env=self.env, capture_output=True, text=True)
        self.assertEqual(done.stdout.strip(), str(kb))

    def test_a_kb_nearby_without_a_workspace_is_not_used(self):
        self.fake_keel()
        self.workspace("test-kb")
        (self.repo.parent / ".claude/settings.json").unlink()
        self.assertEqual(self.kb().returncode, 3)

    def test_several_kbs_are_a_question(self):
        self.fake_keel()
        self.workspace("one")
        self.workspace("two")
        found = self.kb()
        self.assertEqual(found.returncode, 3)
        self.assertIn("Several", found.stderr)

    def test_the_kb_can_be_turned_off(self):
        self.fake_keel()
        self.workspace("team-kb")
        self.sh("git config shaztack.kb none")
        self.assertEqual(self.kb().returncode, 3)

    def kb(self, *args):
        return subprocess.run(["sh", SCRIPTS / "kb.sh", *args], cwd=self.repo, env=self.env, capture_output=True, text=True)


if __name__ == "__main__":
    unittest.main()
