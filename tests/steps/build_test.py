"""The step "build and prove"."""

import re

from flow_case import CHECK, NOTES, FlowCase


class BuildTest(FlowCase):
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
        self.assertEqual(self.flow(), "break it on purpose")
        self.prove("HEAD", f"git apply {self.notes / 'trial.patch'} && ({CHECK} && true)")
        self.assertIn(f"proven with: {CHECK}, true", self.run_flow().stdout)

    def test_each_command_of_a_check_line_needs_a_proof(self):
        self.finish("feature")
        self.note("design", NOTES["design"].replace(f"`{CHECK}`", f"`{CHECK}` and `true`"))
        self.assertEqual(self.flow(), "build and prove")

    def test_what_was_uncommitted_before_the_task_does_not_count(self):
        (self.repo / "app.py").write_text("work of the user")
        (self.repo / "mine.txt").write_text("work of the user")
        self.run_flow("small")
        self.small_change()
        self.assertEqual(self.flow(), "READY")

    def test_no_test_outside_the_page(self):
        self.run_flow("feature")
        self.commit("app_test.py", "def test_promises(): pass\ndef test_helper(): pass\n")
        self.commit("web.test.js", "it('shows the cart', () => {})\n")
        self.finish("feature")
        printed = self.run_flow().stdout
        self.assertIn("the removal of tests outside the page: test_helper, shows the cart.", printed)
        self.assertIn("build and prove", printed)
        self.commit("web.test.js", "")
        self.commit("app_test.py", "def test_promises(): pass\n")
        self.note("design", NOTES["design"] + "\nPromise test changed: a helper test went")
        self.finish("feature", without=["design"])
        self.assertEqual(self.flow(), "READY")

    def test_who_builds_does_not_change_the_test_of_a_promise(self):
        self.run_flow("feature")
        self.commit("app_test.py", "def test_promises():\n    assert cart() == 3\n")
        self.finish("feature")
        self.assertEqual(self.flow(), "READY", "new lines are no change")
        self.commit("app_test.py", "def test_promises():\n    assert cart() == 4\n")
        self.finish("feature")
        self.assertIn("changed or removed in app_test.py", self.run_flow().stdout)
        self.note("design", NOTES["design"] + "\nPromise test changed: the user said 4")
        self.assertIn("Tell the user: a test of a promise was changed: the user said 4", self.run_flow().stdout)

    def test_a_go_test_of_a_promise_stands_outside_the_package(self):
        self.run_flow("feature")
        page = NOTES["design"].replace("app_test.py", "app_test.go")
        self.commit("app_test.go", "package app\n")
        self.finish("feature", without=["design"])
        self.note("design", page)
        self.assertIn('in "package <name>_test", because private names change: app_test.go.', self.run_flow().stdout)
        self.commit("app_test.go", "package app_test\n")
        self.build()
        self.note("design", f"{page}\nPromise test changed: moved outside")
        self.assertEqual(self.flow(), "clean and review")

    def test_a_long_comment_needs_the_rule_of_the_repo(self):
        self.run_flow("small")
        self.commit("api.go", "// Get returns the user.\n// It never returns nil.\n")
        self.finish("small", faults_in=["api.go"])
        self.assertIn("or none, at api.go:1.", self.run_flow().stdout)
        self.assertEqual(self.flow(), "build and prove")
        self.note("comments", "api.go: the linter needs docs on each public name")
        self.assertIn("Tell the user: long comments stay: api.go: the linter needs", self.run_flow().stdout)

    def test_many_edited_files_need_a_reason_each_and_one_reason_for_each_review(self):
        names = [f"part{number}.py" for number in range(6)]
        for name in [*names, "gen.py", "part_test.py"]:
            self.commit(name, "old")
        self.run_flow("small")
        for name in names[:5]:
            self.commit(name, "new")
        self.commit("gen.py", "# Code generated by x. DO NOT EDIT.")
        self.commit("part_test.py", "new")
        self.note("old-tests", "Old test changed: part_test.py: behavior changed: the request says new")
        self.small_change()
        self.assertEqual(self.flow(), "break it on purpose", "five files, a generated one and a test are no spread")
        self.commit(names[5], "new")
        self.build()
        self.assertEqual(self.flow(), "build and prove")
        reason = "Reason: {}\nFiles: {}\nForgotten: test_x fails\n"
        self.note("spread", reason.format("a", ", ".join(names[:5])))
        self.assertIn("Without a reason now: part5.py.", self.run_flow().stdout)
        self.note("spread", reason.format("a", ", ".join(names)).replace("Forgotten: test_x fails", ""))
        self.assertEqual(self.flow(), "build and prove")
        two = reason.format("a", ", ".join(names[:5])) + reason.format("b", "`part5.py`")
        self.note("spread", two)
        self.assertIn("a pull request for each reason", self.run_flow().stdout)
        self.note("spread", f"{two}Together: b reads what a writes".replace("test_x fails", "nothing", 1))
        self.assertIn("one owner for the rule", self.run_flow().stdout)
        self.note("spread", f"{two}Together: b reads what a writes")
        self.assertEqual(self.flow(), "break it on purpose")

    def test_the_commit_must_build_on_the_start(self):
        self.commit("app.py", "print(2)")
        self.finish("small")
        self.sh("git checkout -q --detach HEAD~2")
        self.assertEqual(self.prove("HEAD", "true"), (0, "PROVEN"))
        self.assertEqual(self.flow(), "build and prove")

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

    def test_an_old_test_changes_only_with_a_verdict_and_a_proof(self):
        self.commit("old_test.py", "assert total() == 3\n")
        self.run_flow("small")
        self.commit("old_test.py", "assert total() == 3\nassert total() > 0\n")
        self.small_change()
        self.assertEqual(self.flow(), "READY", "a new line takes nothing away")
        self.commit("old_test.py", "assert total() > 0\n")
        self.proven()
        self.break_it()
        self.assertIn("lines of old tests were changed or removed in old_test.py", self.run_flow().stdout)
        for reason in ("it was red", "test wrong:", "moved"):
            self.note("old-tests", f"Old test changed: old_test.py: {reason}")
            self.assertEqual(self.flow(), "build and prove", reason)
        self.note("old-tests", "Old test changed: old_test.py: test wrong: the API document says 4")
        self.assertIn("Tell the user: a test that was there before changed: old_test.py: test wrong", self.run_flow().stdout)

    def test_a_test_that_cannot_fail_needs_the_yes_of_the_user(self):
        self.run_flow("small")
        self.small_change()
        for line in ("t.Skip()", "@pytest.mark.xfail", "it.only('x')", "@Disabled", "jest.retryTimes(3)"):
            with self.subTest(line):
                self.commit("new_test.py", f"assert 1\n{line}\n")
                self.proven()
                self.break_it()
                self.assertIn("expected to fail, at new_test.py:2", self.run_flow().stdout)
        self.note("old-tests", "Switched off: new_test.py: the bank is down, the user said yes")
        self.assertIn("a test does not run or cannot fail: new_test.py", self.run_flow().stdout)
