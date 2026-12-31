"""prove.sh, flow.py and kb.sh in a throwaway repo. kb.sh gets a fake keel."""

import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
CHECK = "test -f built.txt"
NOTES = {
    "trace": "## Path today\nmain\n## Owner\nthe parser\n## Run\n```\n# output\n```\n## Who else uses it\nnobody\n## Forecast\nbuilt.txt",
    "unclear": "None: the request has one sentence\n## Second reader\nfound nothing in the one sentence",
    "design": f"## Calls\nx\n## Shape\nx\n## Later changes\nx\n## Slices\nx\nCheck: `{CHECK}`\nLint: none, no code\nApproved: \"yes, build it\"\nDoor: two-way, one file",
    "review": "Commit: HEAD\n## Cleaning\nx\n## Request sentence by sentence\nx\n## Refused input\nx\n## Findings\nx",
    "pr": "Why",
}


class RepoTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name).resolve() / "repo"
        self.repo.mkdir()
        self.env = os.environ | {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
        self.sh("git init -q -b main && git config user.name dev && git config user.email dev@example.com")
        self.commit("good.txt", "good")

    def prove(self, commit, check):
        done = subprocess.run(["sh", SCRIPTS / "prove.sh", commit, check], cwd=self.repo, env=self.env, capture_output=True, text=True)
        return done.returncode, done.stdout.partition(" ")[0]

    def commit(self, name, text):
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


class ScriptsTest(RepoTest):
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
