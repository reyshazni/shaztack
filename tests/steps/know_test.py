"""The step "know how it works"."""

import re

from flow_case import NOTES, FlowCase


class KnowTest(FlowCase):
    def test_what_the_kb_knows_is_needed_only_with_a_kb(self):
        self.finish("feature")
        self.assertNotIn("offer it", self.run_flow().stdout)
        self.fake_keel()
        self.workspace("team-kb")
        self.assertEqual(self.flow(), "know how it works")
        self.note("trace", NOTES["trace"] + "\n## Known\nnothing found for: parser")
        self.assertIn("offer it to the user", self.run_flow().stdout)

    def test_a_small_change_needs_the_safe_fact_but_not_the_history(self):
        self.finish("small")
        short = re.sub(r"## Why it is so\n.*\n|Other repos.*\n|## Not known\n.*\n", "", NOTES["trace"])
        self.note("trace", short)
        self.assertEqual(self.flow(), "READY")
        self.note("trace", short.replace("Safe because: nobody calls it", ""))
        self.assertEqual(self.flow(), "know how it works")
