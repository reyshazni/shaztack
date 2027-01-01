"""The step "settle what is unclear"."""

from flow_case import FlowCase


class ClearTest(FlowCase):
    def test_a_second_reader_checks_the_choices_unless_the_change_is_small(self):
        alone = "None: the request has one sentence"
        self.finish("small")
        self.note("unclear", alone)
        self.assertEqual(self.flow(), "READY")
        self.assertEqual(self.flow("feature"), "settle what is unclear")
        self.note("unclear")
        self.assertEqual(self.flow(), "READY")

    def test_a_requirement_with_two_meanings_needs_all_its_lines(self):
        self.finish("feature")
        self.note("unclear", "Words: a month\nChosen: with the year\nOther: without it")
        self.assertEqual(self.flow(), "settle what is unclear")
        self.note("unclear", "- **Words:** a month\n- **Chosen:** with the year\n- **Other:** without it\n- **Example:** 2025-01\n- **Breaks:** nothing\n## Second reader\nnothing wrong")
        self.assertEqual(self.flow(), "READY")
