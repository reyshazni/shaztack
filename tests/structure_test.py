"""Run with: python3 -m unittest discover tests -p '*_test.py'"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import flow  # noqa: E402

TEXTS = [*ROOT.glob("skills/**/*.md"), *ROOT.glob("agents/*.md")]
SKILLS = {path.parent.name for path in ROOT.glob("skills/*/SKILL.md")}
AGENTS = {path.stem for path in ROOT.glob("agents/*.md")}


class StructureTest(unittest.TestCase):
    def check(self, find):
        """`find` gives what is wrong in one text."""
        wrong = [f"{path.relative_to(ROOT)}: {item}" for path in TEXTS for item in find(path, path.read_text())]
        self.assertEqual(wrong, [])

    def test_each_link_goes_somewhere(self):
        def dead(path, text):
            links = re.findall(r"\]\(([^)#\s]+)", text)
            return [link for link in links if not re.match(r"https?:|.*[<$]", link) and not (path.parent / link).exists()]

        self.check(dead)

    def test_each_named_skill_and_agent_exists(self):
        def unknown(path, text):
            named = re.findall(r"\*\*([a-z][a-z-]+)\*\* (?:principle )?skill", text)
            agents = re.findall(r"shaztack:([a-z][a-z-]+)", text)
            return [n for n in named if n not in SKILLS] + [a for a in agents if a not in AGENTS | SKILLS]

        self.check(unknown)

    def test_no_text_for_other_agents(self):
        words = r"(?i)poteto|pstack:|pstack-models|setup-pstack|\bcodex\b|copilot|antigravity|deepseek|minimax|opencode"
        self.check(lambda path, text: re.findall(words, text))

    def test_the_plugin_folder_is_named_only_where_it_is_filled_in(self):
        """Claude Code fills in the variable in a SKILL.md, not in a file that the agent reads later."""
        self.check(lambda path, text: ["CLAUDE_PLUGIN_ROOT"] if path.name != "SKILL.md" and "CLAUDE_PLUGIN_ROOT" in text else [])

    def test_go_stays_a_router(self):
        """The rules of a step belong to the skill or playbook of that step."""
        self.assertLess(len((ROOT / "skills/go/SKILL.md").read_text().split()), 800)

    def test_the_template_of_the_page_has_the_headings_that_the_script_reads(self):
        template = (ROOT / "skills/go/templates/task.md").read_text()
        self.assertEqual(re.findall("^## (.*)", template, re.MULTILINE), list(flow.PAGE))

    def test_the_template_of_the_plan_has_the_headings_that_the_script_reads(self):
        template = (ROOT / "skills/go/templates/project.md").read_text()
        self.assertEqual(re.findall("^## (.*)", template, re.MULTILINE), list(flow.PLAN))
        self.assertIn(f"| {' | '.join(flow.TASKS)} |", template)

    def test_each_template_stands_in_the_list_of_levels(self):
        levels = (ROOT / "skills/go/playbooks/levels.md").read_text()
        missing = [path.name for path in ROOT.glob("skills/go/templates/*.md") if path.name not in levels]
        self.assertEqual(missing, [])

    def test_the_source_of_each_part_is_named(self):
        sources = (ROOT / "SOURCES.md").read_text()
        ours = {"clarify", "kb", "troubleshoot"}
        self.assertEqual([name for name in sorted(SKILLS - ours) if name not in sources], [])


if __name__ == "__main__":
    unittest.main()
