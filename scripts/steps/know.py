"""Know how it works today."""

import subprocess
from functools import cache

from notes.markdown import has_text_under
from steps.task import SCRIPTS, Step, headings, in_note, line

# From trace.md: what the user must know before they judge the design.
UNDERSTOOD = ("Path today", "Why it is so", "Who else uses it", "Not known")


def known_facts(text, _):
    """Only with a knowledge base. Nobody has to have one."""
    kb = knowledge_base()
    if not kb or has_text_under(text, "Known"):
        return []
    return [f'"## Known" with what the knowledge base {kb} says, or the words that found nothing']


@cache
def knowledge_base():
    """Its folder, or None. A wrong setting is an error, not a missing knowledge base."""
    found = subprocess.run(["sh", SCRIPTS / "kb.sh"], capture_output=True, encoding="utf-8", check=False)
    if found.returncode not in (0, 3):
        raise ValueError(found.stderr.strip())
    return found.stdout.strip() or None


def know(*evidence, rules=()):
    return Step(
        "know how it works",
        (
            in_note(
                "trace.md",
                headings("Path today", "Owner", "Run", "Who else uses it", "Forecast"),
                line("Safe because", "the one fact that this change depends on"),
                line("Proven", 'the command and its result, or "unproven: <why>"'),
                known_facts,
                *evidence,
            ),
        ),
        ("go/playbooks/trace.md", *rules),
    )
