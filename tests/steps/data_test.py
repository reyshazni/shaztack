"""The design of stored data."""

import re

from flow_case import NOTES, FlowCase
from steps.shape import page_in
from steps.task import SKILLS


class DataTest(FlowCase):
    def test_stored_data_needs_a_drawing_two_designs_and_the_standard(self):
        self.finish("feature")
        facts = "## Facts\nx\n## Measured\nx\n"
        rules = re.findall("^## (.*)", (SKILLS / "data-design/standard.md").read_text(), re.MULTILINE)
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
        page = page_in(NOTES["design"] + "\n## Data\ncarts", NOTES["trace"])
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
