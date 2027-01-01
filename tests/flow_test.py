"""flow.py: the next open step, and READY only with all evidence."""

import re
import subprocess
import sys
import time
import unittest

from throwaway_repo import SCRIPTS, RepoTest

sys.path.insert(0, str(SCRIPTS))
import faults  # noqa: E402
import flow  # noqa: E402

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
    "unclear": "None: the request has one sentence\n## Second reader\nfound nothing in the one sentence",
    "design": "".join(f"## {name}\nx\n" for name in flow.PAGE).replace("## Files\nx", "## Files\nReason: it is built\nRule: it is built\nPlaces: built.txt").replace("## Input and output\nx", f"## Input and output\n{PROMISES}") + f"## Later changes\none more kind: `twin.py`\nCheck: `{CHECK}`\nLint: none, no code\nApproved: \"yes, build it\"\nPage: VERSION\nDoor: two-way, one file\nData: none",
    "review": "Commit: HEAD\n## Cleaning\nx\n## Tried in the app\nTried: cart: the sum is right\nCompared: the examples: none\n## Request sentence by sentence\nx\n## Refused input\nx\n## Findings\nNone: read the diff",
    "pr": "Why",
}


def new_file(name):
    return f"diff --git a/{name} b/{name}\nnew file mode 100644\n--- /dev/null\n+++ b/{name}\n@@ -0,0 +1 @@\n+x\n"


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
        self.assertEqual(self.flow(), "break it on purpose")
        self.break_it()
        self.assertEqual(self.flow(), "write the text")
        self.note("pr")
        self.assertEqual(self.flow(), "READY")

    def test_each_part_of_each_note_is_needed(self):
        self.finish("feature")
        steps = {"trace": "know how it works", "design": "give it a shape", "review": "clean and review"}
        tried = ("## Tried in the app", "Tried:", "Compared:")
        for name, step in steps.items():
            for part in re.findall(r"^(?:## .*|[A-Z][\w ]+:)", NOTES[name], re.MULTILINE):
                with self.subTest(note=name, part=part):
                    self.note(name, NOTES[name].replace(part, "gone"))
                    self.assertEqual(self.flow(), "break it on purpose" if part in tried else step)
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

    def test_the_user_approves_the_page_that_they_saw(self):
        self.finish("feature")
        example = "```sh\npay 20\n# left: 30\n```"
        design = NOTES["design"].replace("## Main functions\nx", f"## Main functions\n{example}")
        self.note("design", design.replace("Page: VERSION\n", ""))
        printed = self.run_flow().stdout
        version, page = re.search(r"----- page (\w+) -----\n(.*)\n----- end", printed, re.DOTALL).groups()
        self.assertEqual(re.findall("^## (.*)", page, re.MULTILINE), [*flow.UNDERSTOOD, *flow.PAGE])
        self.assertIn("Safe because: nobody calls it", page)
        self.assertIn(example, page)
        self.note("design", design.replace("VERSION", f"`{version}`"))
        self.assertEqual(self.flow(), "READY")
        self.note("design", design.replace("VERSION", version).replace("one more kind", "one more type"))
        self.assertEqual(self.flow(), "READY")
        self.note("design", design.replace("VERSION", version).replace("pay 20", "pay 99"))
        self.assertEqual(self.flow(), "give it a shape")

    def test_a_new_fact_about_what_can_break_needs_a_new_yes(self):
        self.finish("feature")
        self.note("trace", NOTES["trace"].replace("nobody\n", "the refund\n"))
        self.assertRegex(self.run_flow().stdout, r"OPEN: 3 of[^$]*the yes of the user[^$]*the refund")

    def test_a_small_change_needs_the_safe_fact_but_not_the_history(self):
        self.finish("small")
        short = re.sub(r"## Why it is so\n.*\n|Other repos.*\n|## Not known\n.*\n", "", NOTES["trace"])
        self.note("trace", short)
        self.assertEqual(self.flow(), "READY")
        self.note("trace", short.replace("Safe because: nobody calls it", ""))
        self.assertEqual(self.flow(), "know how it works")

    def test_a_look_is_part_of_the_page(self):
        self.finish("feature")
        self.note("design", NOTES["design"] + "\n## Look\nred on white")
        self.assertEqual(self.flow(), "READY")
        design = (self.notes / "design.md").read_text()
        self.note("design", design.replace("red on white", "blue on white"))
        self.assertRegex(self.run_flow().stdout, r"## Look\nblue on white\n----- end")

    def test_stored_data_needs_a_drawing_two_designs_and_the_standard(self):
        self.finish("feature")
        facts = "## Facts\nx\n## Measured\nx\n"
        rules = re.findall("^## (.*)", (SCRIPTS.parent / "skills/data-design/standard.md").read_text(), re.MULTILINE)
        standard = "## Standard\n" + "\n".join(f"- **{rule}:** met by a key" for rule in rules)
        full = f"{facts}## Designs\nA, B\n## Judge\nA\n{standard}"
        drawing = "```\n[carts]\n```"
        built = "OPEN: 5 of 7, clean and review. Missing in"
        cases = {
            "two-way, not measured": ("two-way, an index", "x", "x", '"## Facts" with text under it, "## Measured"'),
            "two-way, not on the page": ("two-way, an index", "", facts, '"## Data" with text'),
            "two-way": ("two-way, an index", "x", facts, built),
            "one-way, no arena": ("one-way, the ID", drawing, facts, '"## Designs" with text under it, "## Judge"'),
            "one-way, no drawing": ("one-way, the ID", "carts", full, "with a drawing"),
            "one-way, a rule is left out": ("one-way, the ID", drawing, full.replace("Owner:", "x"), "is met>\" for: Owner"),
            "one-way": ("one-way, the ID", drawing, full, built),
        }
        for name, (data, page, notes, missing) in cases.items():
            with self.subTest(name):
                self.note("data", notes)
                self.note("design", NOTES["design"].replace("Data: none", f"Data: {data}") + f"\n## Data\n{page}")
                self.assertIn(missing, self.run_flow().stdout)
        self.note("review", NOTES["review"] + "\n## Data as built\nforward and back")
        self.assertEqual(self.flow(), "READY")

    def test_the_data_comes_near_the_top_of_the_page(self):
        page = flow.page_in(NOTES["design"] + "\n## Data\ncarts", NOTES["trace"])
        self.assertRegex(page, r"Runner: .*\n\n## Data\ncarts\n\n## Files")

    def test_a_changed_table_is_never_no_data_and_never_small(self):
        (self.repo / "migrations").mkdir()
        self.run_flow("small")
        self.commit("migrations/one.py", "x")
        self.commit("store.go", "`create unique index a on b (c)`")
        self.commit("store_test.go", "drop table b")
        self.commit("notes.md", "CREATE TABLE")
        changed = "because migrations/one.py, store.go changes tables"
        self.finish("small")
        self.assertIn(changed, self.run_flow().stdout)
        self.finish("feature", faults_in=["migrations/one.py", "store.go"])
        self.assertIn(changed, self.run_flow().stdout)
        self.note("design", NOTES["design"] + "\nNo data change: an example in a help text")
        self.assertIn("Tell the user: files that look like", self.run_flow().stdout)

    def test_a_new_project_names_its_prd(self):
        self.sh("git rm -q app.py && git commit -qm empty")
        self.finish("feature")
        self.assertIn('a line "PRD:', self.run_flow().stdout)
        self.note("design", NOTES["design"] + "\nPRD: the request says what to build")
        self.assertIn("the test of each of these promises fail: is-built\n", self.run_flow().stdout)
        (self.notes / "faults/0.log").write_text("FAIL is-built")
        self.assertEqual(self.flow(), "READY")

    def test_a_hint_that_was_not_filled_in_does_not_count(self):
        self.finish("feature")
        self.note("design", NOTES["design"].replace("two-way, one file", "<one-way or two-way, and why>"))
        self.assertEqual(self.flow(), "give it a shape")
        self.note("design", NOTES["design"].replace("## Main functions\nx", "## Main functions\n<each file>"))
        self.assertIn('"## Main functions" with text', self.run_flow().stdout)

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
        self.assertRegex(printed, r"Result: [^$]*Weak: [^$]*You: ")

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
        self.note("design", "# The files, slices and later changes\n" + NOTES["design"].replace("## Main functions\nx\n", ""))
        self.assertEqual(self.flow(), "give it a shape")

    def test_what_nobody_tried_is_shown_to_the_user(self):
        self.finish("feature")
        self.note("review", NOTES["review"].replace("Tried: cart: the sum is right", "looked at it"))
        self.assertEqual(self.flow(), "break it on purpose")
        self.note("review", NOTES["review"].replace("Tried: cart", "Tried: cart: fine\nNot tried: refund"))
        self.assertIn("Tell the user: not tried in the app: refund", self.run_flow().stdout)

    def test_each_finding_ends(self):
        self.finish("feature")
        ends = {
            "Finding: two owners": "clean and review",
            "Finding: two owners\nOpen: minor": "clean and review",
            "Finding: two owners\nFixed: 1a2b3c": "READY",
            "Finding: two owners\nFixed: 1a2b3c\nFinding: a long name\nRefused: one caller": "READY",
        }
        for findings, step in ends.items():
            with self.subTest(findings):
                self.note("review", NOTES["review"].replace("None: read the diff", findings))
                self.assertEqual(self.flow(), step)
        self.assertRegex(self.run_flow().stdout, "Tell the user: a finding .*: one caller")

    def test_faults_are_needed_on_the_last_commit_and_as_they_were_tried(self):
        self.finish("feature")
        fault = self.notes / "faults/2.patch"
        good = fault.read_text()
        fault.write_text(good + "\n")
        self.assertEqual(self.flow(), "break it on purpose")
        fault.write_text(good)
        self.assertEqual(self.flow(), "READY")

    def test_more_product_lines_need_more_faults(self):
        self.run_flow("feature")
        self.commit("tests.py", "x\n" * 900)
        self.commit("product.py", "x\n" * 399)
        self.finish("feature", faults_in=["product.py"])
        self.assertEqual(self.flow(), "READY")
        self.commit("product.py", "x\n" * 400)
        self.finish("feature", faults_in=["product.py"])
        self.assertIn("4 or more faults", self.run_flow().stdout)

    def test_the_faults_spread_over_the_changed_files(self):
        self.run_flow("feature")
        self.commit("one.py", "x\n" * 150)
        self.commit("two.py", "x\n" * 150)
        self.finish("feature", faults_in=["one.py"])
        self.assertIn("more of the changed files, such as two.py", self.run_flow().stdout)
        self.finish("feature", faults_in=["one.py", "two.py"])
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

    def test_a_small_change_keeps_no_idle_test(self):
        self.run_flow("small")
        self.commit("app_test.py", "def test_useful(): pass\ndef test_idle(): pass\n")
        self.finish("small")
        (self.notes / "faults/0.log").write_text("FAILED app_test.py::test_useful")
        self.assertIn("a test that failed: test_idle\n", self.run_flow().stdout)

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

    def test_each_promise_was_seen_to_fail(self):
        self.finish("feature")
        self.see_the_promises_fail(names="another")
        self.assertIn("the test of each of these promises fail: is-built\n", self.run_flow().stdout)
        (self.notes / "faults/0.log").write_text("FAIL test_promises/is-built-twice")
        self.assertEqual(self.flow(), "break it on purpose", "the name is a part of another one")
        (self.notes / "faults/0.log").write_text("FAIL test_promises/is-built")
        self.assertEqual(self.flow(), "READY")
        (self.notes / "promises/seen").write_text("old\n")
        self.assertIn("the promises on the old code: python3", self.run_flow().stdout)

    def test_the_page_holds_the_promises_or_says_why_not(self):
        self.finish("feature")
        for change, missing in (
            (("| is-built |", "| is built |"), "an own name in one word"),
            (("Runner:", "Run:"), 'a line "Runner: <unit, integration, end-to-end>'),
            (("unit:", "smoke:"), 'a line "Runner: <unit, integration, end-to-end>'),
            (("| is-built | `make` | nothing | a file | \"build it\" |\n", ""), "the table | Promise | Input"),
        ):
            with self.subTest(missing):
                self.note("design", NOTES["design"].replace(*change))
                self.assertIn(missing, self.run_flow().stdout)
        self.note("design", NOTES["design"].replace(PROMISES, "a text") + "\nNo promises: the plan shows it")
        self.assertIn("Tell the user: no promise has a test: the plan shows it", self.run_flow().stdout)

    def test_ready_names_the_old_tests_that_changed(self):
        self.commit("old_test.py", "def test_old(): pass\n")
        self.finish("feature")
        self.assertNotIn("tests that were there before", self.run_flow().stdout)
        self.commit("old_test.py", "")
        self.commit("app.py", "x" * 50)
        self.commit("new_test.py", "x" * 120)
        self.finish("feature", faults_in=["app.py"])
        self.assertIn("Tests are 2.4 times the product code, before this task 3.0 times", self.run_flow().stdout)
        self.assertIn("tests that were there before changed: old_test.py", self.run_flow().stdout)

    def test_a_long_comment_needs_the_rule_of_the_repo(self):
        self.run_flow("small")
        self.commit("api.go", "// Get returns the user.\n// It never returns nil.\n")
        self.finish("small", faults_in=["api.go"])
        self.assertIn("or none, at api.go:1.", self.run_flow().stdout)
        self.assertEqual(self.flow(), "build and prove")
        self.note("comments", "api.go: the linter needs docs on each public name")
        self.assertIn("Tell the user: long comments stay: api.go: the linter needs", self.run_flow().stdout)

    def test_each_new_comment_needs_its_own_reason(self):
        self.run_flow("small")
        self.commit("api.go", "// The Change is the membership.\nx\n// Order matters here.\ny\n")
        self.finish("small", faults_in=["api.go"])
        self.note("stays", 'Stays: "Order matters here.": they swap the calls\nStays: "The Change is the membership.": why')
        printed = self.run_flow().stdout
        self.assertIn("api.go:1 (The Change is the membership.)", printed)
        self.assertNotIn("api.go:3", printed)
        self.finish("feature", faults_in=["api.go"])
        self.assertEqual(self.flow(), "clean and review")
        self.note("stays", (self.notes / "stays.md").read_text().replace(": why", ": they take it for all access"))
        self.assertEqual(self.flow(), "READY")

    def test_no_faults_is_an_answer_only_if_no_test_can_run_the_change(self):
        self.run_flow("small")
        self.commit("main.tf", "x")
        self.finish("small")
        self.sh("rm -r .shaztack/task/faults")
        self.assertEqual(self.flow(), "break it on purpose")
        self.note("faults", "No faults: the plan shows it")
        self.assertIn("Tell the user: no test was tried with a fault: the plan shows it", self.run_flow().stdout)
        self.commit("app.py", "without a test")
        self.assertEqual(self.prove("HEAD", CHECK), (0, "PROVEN"))
        self.assertEqual(self.flow(), "break it on purpose")

    def test_a_trial_passes_the_check_on_the_last_commit(self):
        self.finish("feature")
        self.assertIn("It touched: twin.py", self.run_flow().stdout)
        (self.notes / "trial.patch").unlink()
        self.assertEqual(self.flow(), "break it on purpose")
        (self.notes / "trial.patch").write_text(new_file("notes.md"))
        self.assertIn("that changes the product", self.run_flow().stdout)
        self.note("design", NOTES["design"] + "\nNo twin: it is one text")
        self.assertIn("Tell the user: no later change was tried: it is one text", self.run_flow().stdout)

    def test_a_task_has_one_reason_to_change(self):
        self.finish("feature")
        self.note("design", NOTES["design"].replace("Reason: it is built\n", ""))
        self.assertIn('a line "Reason:', self.run_flow().stdout)
        two = NOTES["design"].replace("Reason: it is built\n", "Reason: it is built\nReason: it is faster\n")
        self.note("design", two)
        self.assertIn("because 2 are a project: flow.py <project> project", self.run_flow().stdout)
        self.note("design", two.replace("Rule:", "Together: the build writes what the other reads\nRule:"))
        self.assertIn("more than one reason to change: the build writes", self.run_flow().stdout)

    def test_a_heading_of_the_writer_is_on_the_page(self):
        self.finish("feature")
        self.note("design", NOTES["design"] + "\n## Money\nit costs 3 a month\n## Changes in the build\na name")
        page = flow.page_in((self.notes / "design.md").read_text(), self.trace())
        self.assertEqual(flow.page_in(f"{NOTES['design']}\n## Money\nit costs 3 a month\nApproved: \"yes\"\nPage: 1", self.trace()), page)
        self.assertTrue(page.endswith("## Money\nit costs 3 a month"), page[-80:])
        self.assertEqual(self.flow(), "READY")

    def test_a_project_goes_from_the_plan_to_its_tasks(self):
        folder = self.repo / ".shaztack/big"
        self.assertEqual(self.flow_of("big", "project"), "settle what is unclear")
        (folder / "unclear.md").write_text(NOTES["unclear"])
        self.assertEqual(self.flow_of("big"), "make the plan")
        self.write_plan(folder, PLAN)
        self.assertEqual(self.flow_of("big"), "finish each task of the plan")
        self.assertIn("2 of 2 tasks (task new, second new). Next: flow.py task small", self.printed)
        self.run_flow("small")
        self.small_change()
        self.assertEqual(self.flow(), "READY")
        self.flow_of("big")
        self.assertRegex(self.printed, r"1 of 2 tasks \(task READY at \w{8}, second new\)\. Next: flow\.py second bug")
        self.commit("later.txt", "more")
        self.assertEqual(self.flow(), "build and prove")
        self.flow_of("big")
        self.assertIn("task open", self.printed)
        self.write_plan(folder, PLAN.replace("## Not", "Dropped: second: nobody needs it\n## Not").replace("| task |", "| `task` |"))
        self.prove("HEAD", CHECK)
        self.break_it()
        self.assertEqual(self.flow(), "READY")
        self.assertEqual(self.flow_of("big"), "READY")
        self.assertIn("a task of the plan was dropped: second: nobody needs it", self.printed)

    def test_the_plan_is_complete_and_approved(self):
        folder = self.repo / ".shaztack/big"
        self.run_flow_of("big", "project")
        (folder / "unclear.md").write_text(NOTES["unclear"])
        for change, missing in (
            (("| bug |", "| project |"), "a kind for second"),
            (("| second |", "| the second |"), 'not "the second"'),
            (("| task | small", "| second | small"), "an own short name"),
            (("| none |", "| second |"), "what task needs, as names of tasks above it"),
            (("| it builds |", "| |"), "each cell of task"),
            (("## Not in it\nx", ""), '"## Not in it"'),
        ):
            with self.subTest(missing):
                self.write_plan(folder, PLAN.replace(*change))
                self.assertEqual(self.flow_of("big"), "make the plan")
                self.assertIn(missing, self.printed)
        self.write_plan(folder, PLAN)
        (folder / "project.md").write_text((folder / "project.md").read_text().replace("it builds", "it flies"))
        self.assertEqual(self.flow_of("big"), "make the plan", "the user approved another plan")
        self.assertIn("----- page", self.printed)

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

    def test_a_rule_in_several_places_gets_one_owner_first(self):
        self.finish("bug")
        self.assertEqual(self.flow(), "READY")
        self.note("design", NOTES["design"].replace("Places: built.txt", "Places: a.py, b.py"))
        self.assertIn("for each rule in several places: a.py, b.py", self.run_flow().stdout)
        self.note("design", NOTES["design"].replace("Places: built.txt", "Places: a.py, b.py\nFirst: slice 1, c.py owns it"))
        self.assertEqual(self.flow(), "READY")
        self.note("design", NOTES["design"].replace("Places: built.txt", ""))
        self.assertEqual(self.flow(), "give it a shape")

    def test_a_trial_touches_only_what_the_design_names(self):
        self.finish("feature")
        design = (self.notes / "design.md").read_text()
        (self.notes / "design.md").write_text(design.replace("twin.py", "other.py"))
        self.assertIn('"## Later changes" does not name twin.py', self.run_flow().stdout)
        (self.notes / "design.md").write_text(f"{design.replace('twin.py', 'other.py')}\nAlso touched: twin.py: a test fails")
        self.assertIn("a later change also needs an edit in: twin.py: a test fails", self.run_flow().stdout)

    def test_many_edited_files_need_a_reason_each_and_one_reason_for_each_review(self):
        names = [f"part{number}.py" for number in range(6)]
        for name in [*names, "gen.py", "part_test.py"]:
            self.commit(name, "old")
        self.run_flow("small")
        for name in names[:5]:
            self.commit(name, "new")
        self.commit("gen.py", "# Code generated by x. DO NOT EDIT.")
        self.commit("part_test.py", "new")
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

    def test_a_file_is_named_by_its_path_the_end_of_it_or_its_folder(self):
        for text in ("`a/b/store.go`", "see b/store.go.", "store.go, x.go", "all in a/b/"):
            self.assertTrue(flow.names_file(text, "a/b/store.go"), text)
        for text in ("", "restore.go", "a/b", "/", "c/", "tore.go"):
            self.assertFalse(flow.names_file(text, "a/b/store.go"), text)

    def test_a_bug_needs_no_later_change(self):
        self.finish("bug")
        (self.notes / "trial.patch").unlink()
        self.assertEqual(self.flow(), "READY")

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

    def finish(self, kind, without=(), faults_in=()):
        self.notes = self.repo / ".shaztack/task"
        self.run_flow(kind)
        self.build()
        for name in (name for name in NOTES if name not in without):
            self.note(name)
        self.break_it(faults_in)

    def break_it(self, files=()):
        """Three faults and a later change, with the records that faults.py and prove.sh leave. The scripts run for real in one test."""
        self.notes = self.repo / ".shaztack/task"
        (self.notes / "faults").mkdir(exist_ok=True)
        for number, name in enumerate([*files, "wrong0.txt", "wrong1.txt", "wrong2.txt"][:3]):
            patch = f'Rule: "it is built"\nTest: test_built\n{new_file(name)}'
            (self.notes / f"faults/{number}.patch").write_text(patch)
        head = self.sh("git rev-parse HEAD").stdout.strip()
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
        code = "import sys, pathlib, promises as p; print(p.key_of(pathlib.Path(sys.argv[1]), sys.argv[2], 'HEAD'))"
        start = (self.notes / "kind").read_text().split()[1]
        env = self.env | {"PYTHONPATH": str(SCRIPTS)}
        done = subprocess.run([sys.executable, "-c", code, self.notes, start], cwd=self.repo, env=env, capture_output=True, text=True, check=True)
        (self.notes / "promises/seen").write_text(f"{done.stdout}{names}\n")

    def small_change(self):
        """Commits only its own file."""
        self.notes = self.repo / ".shaztack/task"
        self.sh("echo x > built.txt && git add built.txt && git commit -qm built")
        self.assertEqual(self.prove("HEAD", CHECK), (0, "PROVEN"))
        for name in ("trace", "unclear", "pr"):
            self.note(name)
        self.break_it()

    def build(self):
        self.commit("built.txt", str(time.time_ns()))
        self.assertEqual(self.prove("HEAD", CHECK), (0, "PROVEN"))

    def trace(self):
        path = self.repo / ".shaztack/task/trace.md"
        return path.read_text() if path.exists() else ""

    def note(self, name, text=None):
        head = self.sh("git rev-parse HEAD").stdout.strip()
        text = (text or NOTES[name]).replace("HEAD", head)
        text = text.replace("VERSION", flow.version_of(flow.page_in(text, self.trace())))
        (self.repo / f".shaztack/task/{name}.md").write_text(text)


if __name__ == "__main__":
    unittest.main()
