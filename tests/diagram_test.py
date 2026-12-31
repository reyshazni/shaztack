"""The checker and the page of the diagram skill."""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills/diagram"


class DiagramTest(unittest.TestCase):
    def test_lines_that_connect_pass(self):
        self.assertEqual(self.check("┌──┐\n│ab│\n└──┘"), (0, "OK\n"))

    def test_a_broken_line_is_named(self):
        code, printed = self.check("┌──┐\n│ab │\n└──┘")
        self.assertEqual(code, 1)
        self.assertIn("2:5", printed)

    def test_the_examples_of_the_skill_pass(self):
        for example in re.findall(r"^```\n(.*?)^```", (SKILL / "flow.md").read_text(encoding="utf-8"), re.MULTILINE | re.DOTALL):
            self.assertEqual(self.check(example), (0, "OK\n"))

    def test_the_page_shows_signs_as_they_are(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8") as file:
            file.write("a <b> & c")
            file.flush()
            page = subprocess.run(["sh", SKILL / "to_html.sh", file.name], capture_output=True, encoding="utf-8", check=True)
        self.assertIn("a &lt;b&gt; &amp; c", page.stdout)

    def check(self, text):
        done = subprocess.run([sys.executable, SKILL / "check.py"], input=text, capture_output=True, encoding="utf-8")
        return done.returncode, done.stdout


if __name__ == "__main__":
    unittest.main()
