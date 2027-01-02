"""The links, names and templates of the texts."""

import re
import unittest
from pathlib import Path

from steps.plan import PLAN, TASKS
from steps.shape import PAGE

ROOT = Path(__file__).resolve().parents[2]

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
        def unknown(_, text):
            named = re.findall(r"\*\*([a-z][a-z-]+)\*\* (?:principle )?skill", text)
            agents = re.findall(r"shaztack:([a-z][a-z-]+)", text)
            return [n for n in named if n not in SKILLS] + [a for a in agents if a not in AGENTS | SKILLS]

        self.check(unknown)

    def test_no_text_for_other_agents(self):
        words = r"(?i)poteto|pstack:|pstack-models|setup-pstack|\bcodex\b|copilot|antigravity|deepseek|minimax|opencode"
        self.check(lambda _, text: re.findall(words, text))

    def test_tshoot_names_no_address(self):
        """The repo is public. Addresses and IDs stand in the knowledge base, and a placeholder such as <host> is fine."""
        private = "|".join(
            (
                r"\b[a-z][a-z0-9+.-]*://(?!(?:<[^>\n]*>|\$\{?\w+\}?)(?![.-]?\w))[^\s)`\"']+",  # a web address
                r"(?i:\b(?:[a-z0-9-]+\.)+(?:com|net|org|io|id|dev|cloud)\b)",  # the same without https
                r"\b\d{1,3}(?:\.\d{1,3}){3}\b",  # an IP
                r"\b[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\b",  # a UUID
                r"(?<![A-Za-z0-9])(?=[A-Za-z]*[0-9])[A-Za-z0-9]{12,}",  # another long ID
                r"(?<!\w)(?:/Users/|/home/|~/)[^\s)`\"']*",  # a path of one machine
            )
        )
        folder = ROOT / "skills/tshoot"
        with self.subTest("no-address"):
            self.assertTrue([path for path in TEXTS if folder in path.parents], "no text in skills/tshoot")
            self.check(lambda path, text: re.findall(private, text) if folder in path.parents else [])

    def test_the_plugin_folder_is_named_only_where_it_is_filled_in(self):
        """Claude Code fills in the variable in a SKILL.md, not in a file that the agent reads later."""
        self.check(lambda path, text: ["CLAUDE_PLUGIN_ROOT"] if path.name != "SKILL.md" and "CLAUDE_PLUGIN_ROOT" in text else [])

    def test_go_stays_a_router(self):
        """The rules of a step belong to the skill or playbook of that step."""
        self.assertLess(len((ROOT / "skills/go/SKILL.md").read_text().split()), 800)

    def test_the_template_of_the_page_has_the_headings_that_the_script_reads(self):
        template = (ROOT / "skills/go/templates/task.md").read_text()
        self.assertEqual(re.findall("^## (.*)", template, re.MULTILINE), list(PAGE))

    def test_the_template_of_the_plan_has_the_headings_that_the_script_reads(self):
        template = (ROOT / "skills/go/templates/project.md").read_text()
        self.assertEqual(re.findall("^## (.*)", template, re.MULTILINE), list(PLAN))
        self.assertIn(f"| {' | '.join(TASKS)} |", template)

    def test_the_messages_to_the_user_are_not_in_a_code_block(self):
        """The agent copies the block too, and then links and bold stay dead text."""
        for name in ("go/playbooks/messages.md", "tshoot/report.md", "tshoot/reply.md"):
            self.assertNotIn("```", (ROOT / "skills" / name).read_text(), name)

    def test_each_label_for_the_user_stands_on_its_own_line(self):
        """Markdown joins lines that follow each other, unless they are items of a list."""
        for name in ("go/playbooks/messages.md", "tshoot/report.md"):
            labels = re.findall(r"^.*\*\*[A-Z][\w ]*:\*\*.*$", (ROOT / "skills" / name).read_text(), re.MULTILINE)
            self.assertTrue(labels, name)
            self.assertEqual([line for line in labels if not line.startswith("- ")], [], name)

    def test_each_template_stands_in_the_list_of_levels(self):
        levels = (ROOT / "skills/go/playbooks/levels.md").read_text()
        missing = [path.name for path in ROOT.glob("skills/go/templates/*.md") if path.name not in levels]
        self.assertEqual(missing, [])

    def test_the_source_of_each_part_is_named(self):
        sources = (ROOT / "SOURCES.md").read_text()
        ours = {"clarify", "kb", "tshoot"}
        self.assertEqual([name for name in sorted(SKILLS - ours) if name not in sources], [])
