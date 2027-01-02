"""The step "settle what is unclear"."""

from flow_case import NOTES, PLAN, FlowCase

ALONE = "None: the request has one sentence"
READ = f"{ALONE}\n## Second reader\nfound nothing"
WISH = "\n## Against the wish\n"
CHECKED = "No objection: read who uses the old name, nobody"
OBJECTION = "Objection: it deletes the only backup"
ANSWERED = f'{OBJECTION}\nAnswer: "I know, do it"'
PAGE_STARTS = f" -----\n## Against the wish\n{ANSWERED}\n\n## "


class ClearTest(FlowCase):
    def test_a_second_reader_checks_the_choices_unless_the_change_is_small(self):
        alone = f"{ALONE}{WISH}{CHECKED}"
        self.finish("small")
        self.note("unclear", alone)
        self.assertEqual(self.flow(), "READY")
        self.assertEqual(self.flow("feature"), "settle what is unclear")
        self.note("unclear")
        self.assertEqual(self.flow(), "READY")

    def test_a_requirement_with_two_meanings_needs_all_its_lines(self):
        self.finish("feature")
        self.note("unclear", f"Words: a month\nChosen: with the year\nOther: without it{WISH}{CHECKED}")
        self.assertEqual(self.flow(), "settle what is unclear")
        self.note("unclear", f"- **Words:** a month\n- **Chosen:** with the year\n- **Other:** without it\n- **Example:** 2025-01\n- **Breaks:** nothing\n## Second reader\nnothing wrong{WISH}{CHECKED}")
        self.note("design")
        self.assertEqual(self.flow(), "READY")

    def test_the_wish_is_questioned(self):
        for promise, kind, unclear, step, *asked in (
            ("unasked", "feature", f"{READ}\n{CHECKED}", "settle what is unclear", "Against the wish"),
            ("unasked", "project", READ, "settle what is unclear", "Against the wish"),
            ("small-too", "small", ALONE, "settle what is unclear", "Against the wish"),
            ("empty-talk", "feature", f"{READ}{WISH}looks fine\nNo objection: none", "settle what is unclear", "Objection:", "No objection:"),
            ("no-objection", "feature", f"{READ}{WISH}{CHECKED}", "give it a shape"),
            ("unanswered", "feature", f'{READ}{WISH}{ANSWERED}\nAnswer: "really"\nObjection 2: it is slow\nAnswer: not yet, I wait', "settle what is unclear", "Answer:"),
            ("you-decide", "feature", f"{READ}{WISH}{ANSWERED}\n\n{ANSWERED}", "give it a shape"),
            ("on-the-page", "feature", f"{READ}{WISH}{ANSWERED}", "give it a shape", PAGE_STARTS),
            ("on-the-page", "project", f"{READ}{WISH}{ANSWERED}", "make the plan", PAGE_STARTS),
        ):
            with self.subTest(promise, kind=kind):
                folder = self.repo / f".shaztack/{promise}-of-{kind}"
                folder.mkdir(parents=True)
                for name, text in {"trace": NOTES["trace"], "unclear": unclear, "design": NOTES["design"], "project": PLAN}.items():
                    (folder / f"{name}.md").write_text(text)
                self.assertEqual(self.flow_of(folder.name, kind), step)
                missing = self.printed.partition("Do this step now")[0]
                for words in asked:
                    self.assertIn(words, missing)

        with self.subTest("new-objection"):
            self.finish("feature")
            self.note("unclear", f"{READ}{WISH}{ANSWERED}")
            self.note("design")
            self.assertEqual(self.flow(), "READY")
            other = ANSWERED.replace("deletes the only backup", "stops the shop for a day")
            self.note("unclear", f"{READ}{WISH}{other}")
            self.assertEqual(self.flow(), "give it a shape")
            self.assertRegex(self.run_flow().stdout, r"the yes of the user[^$]*stops the shop for a day")
