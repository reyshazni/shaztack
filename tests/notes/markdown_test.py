"""notes/markdown.py: how a note is read."""

from flow_case import NOTES, FlowCase
from notes.markdown import names_file


class MarkdownTest(FlowCase):
    def test_a_hint_that_was_not_filled_in_does_not_count(self):
        self.finish("feature")
        self.note("design", NOTES["design"].replace("two-way, one file", "<one-way or two-way, and why>"))
        self.assertEqual(self.flow(), "give it a shape")
        self.note("design", NOTES["design"].replace("## Main functions\nx", "## Main functions\n<each file>"))
        self.assertIn('"## Main functions" with text', self.run_flow().stdout)

    def test_an_open_checkbox_is_no_answer(self):
        self.finish("feature")
        self.note("design", NOTES["design"].replace("Approved:", "- [ ] Approved:"))
        self.assertEqual(self.flow(), "give it a shape")
        self.note("design", NOTES["design"].replace("Approved:", "- [x] **Approved**:"))
        self.assertEqual(self.flow(), "READY")

    def test_a_file_is_named_by_its_path_the_end_of_it_or_its_folder(self):
        for text in ("`a/b/store.go`", "see b/store.go.", "store.go, x.go", "all in a/b/"):
            self.assertTrue(names_file(text, "a/b/store.go"), text)
        for text in ("", "restore.go", "a/b", "/", "c/", "tore.go"):
            self.assertFalse(names_file(text, "a/b/store.go"), text)

    def test_an_empty_heading_does_not_count(self):
        self.finish("feature")
        self.note("trace", NOTES["trace"].replace("the parser", ""))
        self.assertEqual(self.flow(), "know how it works")

    def test_a_heading_in_a_code_fence_does_not_count(self):
        self.finish("feature")
        self.note("trace", NOTES["trace"].replace("## Owner\nthe parser", "```\n## Owner\nthe parser\n```"))
        self.assertEqual(self.flow(), "know how it works")
