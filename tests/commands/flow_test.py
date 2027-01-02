"""flow.py: the next open step, and READY only with all evidence."""

import re

from flow_case import CHECK, NOTES, FlowCase
from throwaway_repo import SCRIPTS


class FlowTest(FlowCase):
    def test_the_steps_come_in_order(self):
        self.assertEqual(self.flow("feature"), "know how it works")
        for note, step in {"trace": "settle what is unclear", "unclear": "give it a shape", "design": "build and prove"}.items():
            self.note(note)
            self.assertEqual(self.flow(), step)
        self.build()
        self.assertEqual(self.flow(), "clean and review")
        self.note("review")
        self.assertEqual(self.flow(), "break it on purpose")
        self.break_it()
        self.assertEqual(self.flow(), "write the text")
        self.note("pr")
        self.assertEqual(self.flow(), "READY")

    def test_each_part_of_each_note_is_needed(self):
        """The approval is missing here, because it has its own tests."""
        self.finish("feature")
        steps = {"trace": "know how it works", "design": "give it a shape", "review": "clean and review"}
        tried = {"## Tried in the app", "Tried:", "Compared:"}
        for name, step in steps.items():
            for kind in ("## .*", r"[A-Z][\w ]+:"):
                parts = set(re.findall(rf"^{kind}", NOTES[name], re.MULTILINE)) - {"Approved:", "Page:"}
                for group, open_step in ((parts - tried, step), (parts & tried, "break it on purpose")):
                    if group:
                        with self.subTest(note=name, group=group):
                            self.note(name, re.sub("|".join(map(re.escape, group)), "gone", NOTES[name]))
                            missing = self.run_flow().stdout.partition("Do this step now")[0]
                            self.assertIn(f", {open_step}. Missing", missing)
                            self.assertEqual([part for part in group if f'"{part}' not in missing], [])
            self.note(name)

    def test_the_state_can_be_written_by_hand(self):
        self.finish("feature")
        (self.notes / "kind").write_text(f"feature {self.sh('git rev-parse HEAD~1').stdout.strip()}")
        self.assertEqual(self.flow(), "READY")

    def test_ready_says_when_a_change_of_the_user_was_committed(self):
        (self.repo / "app.py").write_text("work of the user")
        self.run_flow("small")
        self.small_change()
        self.assertNotIn("changes of theirs", self.run_flow().stdout)
        self.sh("git commit -qam all")
        self.prove("HEAD", CHECK)
        self.break_it(["app.py"])
        self.assertRegex(self.run_flow().stdout, "READY[^$]*Tell the user.*app.py")

    def test_ready_shows_the_words_of_the_user(self):
        self.finish("feature")
        self.assertIn('Approved by the user: "yes, build it"', self.run_flow().stdout)

    def test_ready_shows_open_problems_and_the_end_report(self):
        self.finish("small")
        (self.notes.parent / "found.md").write_text("Found: the log has no cause\nWhere: a.go:1\nEnded: a wrong list: issue 3")
        printed = self.run_flow().stdout
        self.assertIn("open in found.md: the log has no cause", printed)
        self.assertNotIn("a wrong list", printed)
        self.assertRegex(printed, r"Result:\*\* [^$]*Weak:\*\* [^$]*You:\*\* ")

    def test_ready_names_the_old_tests_that_changed(self):
        self.commit("old_test.py", "def test_old(): pass\n")
        self.finish("feature")
        self.assertNotIn("a test that was there before", self.run_flow().stdout)
        self.commit("old_test.py", "")
        self.commit("app.py", "x" * 50)
        self.commit("new_test.py", "x" * 120)
        self.finish("feature", faults_in=["app.py"])
        self.note("old-tests", "Old test changed: old_test.py: moved: new_test.py")
        self.assertIn("Tests are 2.4 times the product code, before this task 3.0 times", self.run_flow().stdout)
        self.assertIn("a test that was there before changed: old_test.py", self.run_flow().stdout)

    def test_a_new_commit_needs_all_evidence_again_and_the_printed_commands_give_it(self):
        self.finish("feature")
        self.commit("late.txt", "late")
        self.assertEqual(self.flow(), "build and prove")
        self.prove("HEAD", CHECK)
        self.assertEqual(self.flow(), "clean and review")
        self.note("review")
        printed = self.run_flow().stdout
        tests = "'! ls wrong* 2> /dev/null || { echo test_built; false; }'"
        self.sh(re.search(r"each fault caught by: (python3 .*?) '<test command>'", printed)[1] + f" {tests}")
        self.sh(re.search(r"the trial on the last commit: (sh .*)", printed)[1])
        self.assertEqual(self.flow(), "READY")

    def test_ready_names_the_check_of_the_design(self):
        self.finish("feature")
        self.prove("HEAD", "true")
        self.assertIn(f"proven with: {CHECK}", self.run_flow().stdout)

    def test_the_last_step_shows_the_template_of_the_pull_request(self):
        self.finish("small", without=("design", "review", "pr"))
        self.assertIn("## Risk and mitigation", self.run_flow().stdout)

    def test_a_small_change_has_no_shape_and_no_review(self):
        self.finish("small", without=("design", "review"))
        self.assertEqual(self.flow(), "READY")

    def test_small_is_no_way_around_the_shape(self):
        self.flow("feature")
        self.assertEqual(self.run_flow("small").returncode, 2)
        self.sh("git rm -q app.py && git commit -qm 'remove the code' && rm -r .shaztack")
        self.assertEqual(self.run_flow("small").returncode, 2)

    def test_a_linked_worktree_uses_the_notes_of_the_main_checkout(self):
        self.finish("feature")
        self.sh("git worktree add -q ../linked")
        self.repo = self.repo.parent / "linked"
        self.assertEqual(self.flow(), "READY")
        self.build()
        self.assertEqual(self.flow(), "clean and review")

    def test_the_first_call_names_the_kind(self):
        done = self.run_flow()
        self.assertEqual((done.returncode, "usage: flow.py" in done.stderr), (2, True))

    def test_what_cannot_be_read_is_an_error_and_never_ready(self):
        for file, broken in {"kind": b"feature", "design.md": b"\xff"}.items():
            with self.subTest(file=file):
                self.finish("feature")
                path = self.notes / file
                good = path.read_bytes()
                path.write_bytes(broken)
                self.assertEqual(self.run_flow().returncode, 2)
                path.write_bytes(good)

    def test_the_printed_rules_name_the_real_scripts(self):
        self.flow("small")
        self.note("trace")
        self.note("unclear")
        printed = self.run_flow().stdout
        self.assertIn(str(SCRIPTS / "prove.sh"), printed)
        self.assertNotIn("<scripts>", printed)
