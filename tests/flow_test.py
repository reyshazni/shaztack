"""flow.py: the next open step, and READY only with all evidence."""

import re
import subprocess
import sys
import time
import unittest

from throwaway_repo import SCRIPTS, RepoTest

CHECK = "test -f built.txt"
NOTES = {
    "trace": "## Path today\nmain\n## Owner\nthe parser\n## Run\n```\n# output\n```\n## Who else uses it\nnobody\n## Forecast\nbuilt.txt",
    "unclear": "None: the request has one sentence\n## Second reader\nfound nothing in the one sentence",
    "design": f"## Libraries\nnone, looked for parsing\n## Calls\nx\n## Shape\nx\n## Later changes\nx\n## Slices\nx\nCheck: `{CHECK}`\nLint: none, no code\nApproved: \"yes, build it\"\nDoor: two-way, one file",
    "review": "Commit: HEAD\n## Cleaning\nx\n## Request sentence by sentence\nx\n## Refused input\nx\n## Findings\nx",
    "pr": "Why",
}


class FlowTest(RepoTest):
    def setUp(self):
        super().setUp()
        self.commit("app.py", "print()")

    def test_the_steps_come_in_order(self):
        self.assertEqual(self.flow("feature"), "know how it works")
        for note, step in {"trace": "settle what is unclear", "unclear": "give it a shape", "design": "build and prove"}.items():
            self.note(note)
            self.assertEqual(self.flow(), step)
        self.build()
        self.assertEqual(self.flow(), "clean and review")
        self.note("review")
        self.assertEqual(self.flow(), "write the text")
        self.note("pr")
        self.assertEqual(self.flow(), "READY")

    def test_each_part_of_each_note_is_needed(self):
        self.finish("feature")
        steps = {"trace": "know how it works", "design": "give it a shape", "review": "clean and review"}
        for name, step in steps.items():
            for part in re.findall(r"^(?:## .*|[A-Z]\w+:)", NOTES[name], re.MULTILINE):
                with self.subTest(note=name, part=part):
                    self.note(name, NOTES[name].replace(part, "gone"))
                    self.assertEqual(self.flow(), step)
            self.note(name)

    def test_a_one_way_door_needs_an_rfc_that_the_user_confirmed(self):
        self.finish("feature")
        design = NOTES["design"].replace("two-way", "one-way")
        self.note("design", design)
        self.assertEqual(self.flow(), "give it a shape")
        (self.notes / "rfc").mkdir()
        self.note("rfc/pack", 'Confirmed: "yes, that is the problem"')
        self.assertEqual(self.flow(), "give it a shape")
        self.note("rfc/brief", "# Decide: one pod or two")
        self.assertEqual(self.flow(), "READY")
        self.note("rfc/pack", "## Problem")
        self.assertEqual(self.flow(), "give it a shape")
        self.note("design", f"{design}\nNo RFC: only one option meets the must-haves")
        self.assertEqual(self.flow(), "READY")

    def test_a_second_reader_checks_the_choices_unless_the_change_is_small(self):
        alone = "None: the request has one sentence"
        self.finish("small")
        self.note("unclear", alone)
        self.assertEqual(self.flow(), "READY")
        self.assertEqual(self.flow("feature"), "settle what is unclear")
        self.note("unclear")
        self.assertEqual(self.flow(), "READY")

    def test_what_the_kb_knows_is_needed_only_with_a_kb(self):
        self.finish("feature")
        self.assertNotIn("offer it", self.run_flow().stdout)
        self.fake_keel()
        self.workspace("team-kb")
        self.assertEqual(self.flow(), "know how it works")
        self.note("trace", NOTES["trace"] + "\n## Known\nnothing found for: parser")
        self.assertIn("offer it to the user", self.run_flow().stdout)

    def test_only_quoted_words_of_the_user_are_an_approval(self):
        self.finish("feature")
        for answer in ("not yet, waiting for the user", 'waiting, I asked "is this ok?"', '"is this ok?" I asked, no answer yet', '"<words of the user>"', '""', "the user"):
            with self.subTest(answer):
                self.note("design", NOTES["design"].replace('"yes, build it"', answer))
                self.assertEqual(self.flow(), "give it a shape")

    def test_a_hint_that_was_not_filled_in_does_not_count(self):
        self.finish("feature")
        self.note("design", NOTES["design"].replace("two-way, one file", "<one-way or two-way, and why>"))
        self.assertEqual(self.flow(), "give it a shape")

    def test_what_the_task_did_not_commit_opens_the_build(self):
        self.finish("feature")
        for file in ("app.py", "forgotten.py"):
            with self.subTest(file):
                (self.repo / file).write_text("changed")
                self.assertRegex(self.run_flow().stdout, rf"a commit of \w+ {file}")
                self.assertEqual(self.flow(), "build and prove")
                self.sh("git stash -q -u")
                self.assertEqual(self.flow(), "READY")

    def test_a_new_file_in_an_old_untracked_folder_opens_the_build(self):
        self.sh("mkdir src && touch src/old.py && git config status.showUntrackedFiles no")
        self.run_flow("small")
        self.sh("touch src/forgotten.py 'src/café one.py'")
        self.small_change()
        self.assertRegex(self.run_flow().stdout, "a commit of untracked src/café one.py, untracked src/forgotten.py")

    def test_a_tracked_file_of_the_user_that_the_task_changes_too_opens_the_build(self):
        (self.repo / "app.py").write_text("work of the user")
        self.run_flow("small")
        self.small_change()
        self.assertEqual(self.flow(), "READY")
        (self.repo / "app.py").write_text("work of the user and of the task")
        (self.repo / "app.py").chmod(0o755)
        line = re.search(r"a commit of (\w+ app.py)", self.run_flow().stdout)[1]
        with (self.notes / "not-ours").open("a") as file:
            file.write(f"{line}\n")
        self.assertEqual(self.flow(), "READY")

    def test_the_worktree_of_a_worker_is_no_uncommitted_work(self):
        self.finish("feature")
        self.sh("git worktree add -q --detach .claude/worktrees/one")
        self.assertEqual(self.flow(), "READY")

    def test_each_check_of_the_design_needs_a_proof(self):
        self.finish("feature")
        self.note("design", NOTES["design"] + "\nCheck: `true`")
        self.assertEqual(self.flow(), "build and prove")
        self.prove("HEAD", "true")
        self.assertIn(f"proven with: {CHECK}, true", self.run_flow().stdout)

    def test_each_command_of_a_check_line_needs_a_proof(self):
        self.finish("feature")
        self.note("design", NOTES["design"].replace(f"`{CHECK}`", f"`{CHECK}` and `true`"))
        self.assertEqual(self.flow(), "build and prove")

    def test_the_state_can_be_written_by_hand(self):
        self.finish("feature")
        (self.notes / "kind").write_text(f"feature {self.sh('git rev-parse HEAD~1').stdout.strip()}")
        self.assertEqual(self.flow(), "READY")

    def test_ready_says_when_a_change_of_the_user_was_committed(self):
        (self.repo / "app.py").write_text("work of the user")
        self.run_flow("small")
        self.small_change()
        self.assertNotIn("Tell the user", self.run_flow().stdout)
        self.sh("git commit -qam all")
        self.prove("HEAD", CHECK)
        self.assertRegex(self.run_flow().stdout, "READY[^$]*Tell the user.*app.py")

    def test_ready_shows_the_words_of_the_user(self):
        self.finish("feature")
        self.assertIn('Approved by the user: "yes, build it"', self.run_flow().stdout)

    def test_what_was_uncommitted_before_the_task_does_not_count(self):
        (self.repo / "app.py").write_text("work of the user")
        (self.repo / "mine.txt").write_text("work of the user")
        self.run_flow("small")
        self.small_change()
        self.assertEqual(self.flow(), "READY")

    def test_each_door_is_read_as_a_whole(self):
        self.finish("feature")
        doors = {
            "Door: two-way, only `app.py` changes": "READY",
            "Door: `two-way`, one file": "READY",
            "Door: two-way for the code, but the migration is one-way": "give it a shape",
            "Door: two-way for the code, the migration is one way": "give it a shape",
            "Door: one-way, it is not a `two-way` door": "give it a shape",
            "Door: two-way, slice 1\nDoor: one-way, slice 2 drops a column": "give it a shape",
        }
        for door, step in doors.items():
            with self.subTest(door):
                self.note("design", NOTES["design"].replace("Door: two-way, one file", door))
                self.assertEqual(self.flow(), step)

    def test_an_open_checkbox_is_no_answer(self):
        self.finish("feature")
        self.note("design", NOTES["design"].replace("Approved:", "- [ ] Approved:"))
        self.assertEqual(self.flow(), "give it a shape")
        self.note("design", NOTES["design"].replace("Approved:", "- [x] **Approved**:"))
        self.assertEqual(self.flow(), "READY")

    def test_a_title_is_no_section(self):
        self.finish("feature")
        self.note("design", "# The calls, shape, later changes and slices\n" + NOTES["design"].replace("## Shape\nx\n", ""))
        self.assertEqual(self.flow(), "give it a shape")

    def test_a_file_that_grew_large_needs_a_reason(self):
        self.commit("old.py", "x\n" * 500)
        self.run_flow("feature")
        self.commit("old.py", "y\n" * 499)
        self.commit("lines.json", "1\n" * 900)
        self.commit("edge.py", "x\n" * 400)
        self.finish("feature")
        self.assertEqual(self.flow(), "READY")
        self.commit("tests.py", "x\n" * 401)
        self.finish("feature")
        self.assertIn("tests.py (401 lines)", self.run_flow().stdout)
        self.note("review", NOTES["review"] + "\n## Large files\ntests.py: the calls of one parser")
        self.assertEqual(self.flow(), "READY")

    def test_a_large_file_in_a_repo_without_a_commit_at_the_start(self):
        self.sh("rm -rf .git .shaztack && git init -q -b main && git config user.name dev && git config user.email d@example.com")
        self.sh("rm *")
        self.run_flow("feature")
        self.commit("app.py", "x\n" * 401)
        self.finish("feature")
        self.assertEqual(self.flow(), "clean and review")

    def test_a_second_review_counts(self):
        self.finish("feature")
        self.note("review", f"Commit: {'0' * 40}\n" + NOTES["review"].replace("Commit: HEAD", "- **Commit:** `HEAD`"))
        self.assertEqual(self.flow(), "READY")

    def test_the_commit_must_build_on_the_start(self):
        self.commit("app.py", "print(2)")
        self.finish("small")
        self.sh("git checkout -q --detach HEAD~2")
        self.assertEqual(self.prove("HEAD", "true"), (0, "PROVEN"))
        self.assertEqual(self.flow(), "build and prove")

    def test_ready_names_the_check_of_the_design(self):
        self.finish("feature")
        self.prove("HEAD", "true")
        self.assertIn(f"proven with: {CHECK}", self.run_flow().stdout)

    def test_an_empty_heading_does_not_count(self):
        self.finish("feature")
        self.note("trace", NOTES["trace"].replace("the parser", ""))
        self.assertEqual(self.flow(), "know how it works")

    def test_a_heading_in_a_code_fence_does_not_count(self):
        self.finish("feature")
        self.note("trace", NOTES["trace"].replace("## Owner\nthe parser", "```\n## Owner\nthe parser\n```"))
        self.assertEqual(self.flow(), "know how it works")

    def test_a_requirement_with_two_meanings_needs_all_its_lines(self):
        self.finish("feature")
        self.note("unclear", "Words: a month\nChosen: with the year\nOther: without it")
        self.assertEqual(self.flow(), "settle what is unclear")
        self.note("unclear", "- **Words:** a month\n- **Chosen:** with the year\n- **Other:** without it\n- **Example:** 2025-01\n- **Breaks:** nothing\n## Second reader\nnothing wrong")
        self.assertEqual(self.flow(), "READY")

    def test_a_new_commit_opens_the_proof_and_then_the_review(self):
        self.finish("feature")
        self.commit("late.txt", "late")
        self.assertEqual(self.flow(), "build and prove")
        self.prove("HEAD", CHECK)
        self.assertEqual(self.flow(), "clean and review")

    def test_only_the_check_of_the_design_on_the_last_commit_is_a_proof(self):
        self.finish("feature")
        self.commit("late.txt", "late")
        self.prove("HEAD~1", CHECK)
        self.assertEqual(self.flow(), "build and prove")
        self.prove("HEAD", "true")
        self.assertEqual(self.flow(), "build and prove")

    def test_a_proof_without_a_new_commit_is_no_build(self):
        self.flow("small")
        self.note("trace")
        self.note("unclear")
        self.prove("HEAD", "true")
        self.assertEqual(self.flow(), "build and prove")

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

    def finish(self, kind, without=()):
        self.notes = self.repo / ".shaztack/task"
        self.run_flow(kind)
        self.build()
        for name in NOTES.keys() - set(without):
            self.note(name)

    def small_change(self):
        """Commits only its own file."""
        self.notes = self.repo / ".shaztack/task"
        self.sh("echo x > built.txt && git add built.txt && git commit -qm built")
        self.assertEqual(self.prove("HEAD", CHECK), (0, "PROVEN"))
        for name in ("trace", "unclear", "pr"):
            self.note(name)

    def build(self):
        self.commit("built.txt", str(time.time_ns()))
        self.assertEqual(self.prove("HEAD", CHECK), (0, "PROVEN"))

    def note(self, name, text=None):
        head = self.sh("git rev-parse HEAD").stdout.strip()
        (self.repo / f".shaztack/task/{name}.md").write_text((text or NOTES[name]).replace("HEAD", head))


if __name__ == "__main__":
    unittest.main()
