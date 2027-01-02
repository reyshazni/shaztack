"""The step "give it a shape": the page and its approval."""

import re

from flow_case import NOTES, PROMISES, FlowCase
from steps.know import UNDERSTOOD
from steps.shape import PAGE, page_in


class ShapeTest(FlowCase):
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
        self.assertEqual(re.findall("^## (.*)", page, re.MULTILINE), ["Against the wish", *UNDERSTOOD, *PAGE])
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

    def test_a_look_is_part_of_the_page(self):
        self.finish("feature")
        self.note("design", NOTES["design"] + "\n## Look\nred on white")
        self.assertEqual(self.flow(), "READY")
        design = (self.notes / "design.md").read_text()
        self.note("design", design.replace("red on white", "blue on white"))
        self.assertRegex(self.run_flow().stdout, r"## Look\nblue on white\n----- end")

    def test_a_new_project_names_its_prd(self):
        self.sh("git rm -q app.py && git commit -qm empty")
        self.finish("feature")
        self.assertIn('a line "PRD:', self.run_flow().stdout)
        self.note("design", NOTES["design"] + "\nPRD: the request says what to build")
        self.assertIn("the test of each of these promises fail: is-built\n", self.run_flow().stdout)
        (self.notes / "faults/0.log").write_text("FAIL is-built")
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

    def test_a_title_is_no_section(self):
        self.finish("feature")
        self.note("design", "# The files, slices and later changes\n" + NOTES["design"].replace("## Main functions\nx\n", ""))
        self.assertEqual(self.flow(), "give it a shape")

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
        page = page_in((self.notes / "design.md").read_text(), self.trace())
        self.assertEqual(page_in(f"{NOTES['design']}\n## Money\nit costs 3 a month\nApproved: \"yes\"\nPage: 1", self.trace()), page)
        self.assertTrue(page.endswith("## Money\nit costs 3 a month"), page[-80:])
        self.assertEqual(self.flow(), "READY")

    def test_a_rule_in_several_places_gets_one_owner_first(self):
        self.finish("bug")
        self.assertEqual(self.flow(), "READY")
        self.note("design", NOTES["design"].replace("Places: built.txt", "Places: a.py, b.py"))
        self.assertIn("for each rule in several places: a.py, b.py", self.run_flow().stdout)
        self.note("design", NOTES["design"].replace("Places: built.txt", "Places: a.py, b.py\nFirst: slice 1, c.py owns it"))
        self.assertEqual(self.flow(), "READY")
        self.note("design", NOTES["design"].replace("Places: built.txt", ""))
        self.assertEqual(self.flow(), "give it a shape")
