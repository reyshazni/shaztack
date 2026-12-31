#!/usr/bin/env python3
"""Stands in for `claude` in the runner: runs the sessions of one step and reports them as one."""

import json
import os
import subprocess
import sys
import traceback
from pathlib import Path

PLUGINS = Path(os.environ["BENCH_PLUGINS"])
PHASES = (
    ("research", "Write the research questions and then the research. Do not change product code."),
    ("design", "Create the design discussion. Do not change product code."),
    ("outline", "Create the implementation outline. Do not change product code."),
    ("implement", "Implement all phases of the outline without a pause."),
)
NOBODY_ANSWERS = (
    "Nobody can answer a question or approve a document. "
    "Take the option that you recommend, write it down as decided, and finish this step."
)
TOKEN_KEYS = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")


class StepError(Exception):
    """The step cannot go on."""


class Step:
    """The money and tokens that the sessions of one step used."""

    def __init__(self, flags: list[str], cap: float):
        self.flags = flags
        self.cap = cap
        self.spent = 0.0
        self.is_cost_known = True
        self.tokens = dict.fromkeys(TOKEN_KEYS, 0)
        self.sessions: list[str] = []

    @property
    def cost(self) -> float:
        return self.spent if self.is_cost_known else self.cap

    def add(self, result: dict) -> None:
        self.spent += float(result["total_cost_usd"])
        self.is_cost_known = True
        self.sessions.append(result["session_id"])
        for key in TOKEN_KEYS:
            self.tokens[key] += result["usage"].get(key) or 0

    def report(self, error: str | None) -> None:
        emit(
            {
                "type": "result",
                "subtype": "error" if error else "success",
                "is_error": bool(error),
                "result": error or "done",
                "total_cost_usd": self.cost,
                "usage": self.tokens,
                "session_ids": self.sessions,
            }
        )


def emit(payload: dict) -> None:
    print(json.dumps(payload), flush=True)


def start_session(name: str) -> None:
    # status.py reads this from the runner's log, which keeps only the text of a message.
    emit({"type": "session_start", "message": {"content": {"text": name}}})


def pass_on(line: str) -> dict | None:
    """Prints the line, or returns it if it is a result."""
    try:
        payload = json.loads(line)
    except json.JSONDecodeError:
        print(line, end="", flush=True)
        return None
    if payload["type"] != "result":
        emit(payload)
        return None
    return payload


def plain(step: Step, task: str) -> None:
    session(step, "plain", task)


def rpi(step: Step, task: str) -> None:
    """The design discussion flow of rpi, with a new session for each phase, as its README advises."""
    folder = f".agents/artifacts/step-{len(list(Path().glob('.agents/artifacts/step-*'))) + 1}"
    Path(folder).mkdir(parents=True)
    for name, request in PHASES:
        prompt = f"/rpi:rpi {request} Task directory: {folder}\n\n{NOBODY_ANSWERS}\n\nThe task:\n\n{task}"
        session(step, name, prompt, "--plugin-dir", str(PLUGINS / "rpi"))


def shaztack(step: Step, task: str) -> None:
    """One ticket, as a user gives it. The user then merges the branch."""
    start_repo()
    session(step, "shaztack", f"/shaztack:go {NOBODY_ANSWERS}\n\nThe ticket:\n\n{task}", "--plugin-dir", str(PLUGINS / "shaztack"))
    # The worktrees of the workers are copies of the code, and the runner would count them.
    for line in git("worktree", "list", "--porcelain").splitlines():
        if line.startswith("worktree ") and Path(line[9:]) != Path.cwd():
            git("worktree", "remove", "--force", "--force", line[9:])
    if branch := git("branch", "--show-current"):
        git("switch", "-q", "main")
        git("merge", "-q", "--ff-only", branch)


def start_repo() -> None:
    if not Path(".git").exists():
        git("init", "-q", "-b", "main")
        git("commit", "-q", "--allow-empty", "-m", "chore: start")
    # A worker starts from a commit, so it sees only what is committed.
    git("add", "-A")
    if git("status", "--porcelain"):
        git("commit", "-q", "-m", "chore: add given files")


def git(*args: str) -> str:
    done = subprocess.run(["git", *args], capture_output=True, text=True)
    if done.returncode:
        raise StepError(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout.strip()


def session(step: Step, name: str, prompt: str, *flags: str) -> None:
    left = step.cap - step.spent
    if left <= 0:
        raise StepError(f"the step cap of ${step.cap:.2f} is reached before {name}")
    start_session(name)
    step.is_cost_known = False
    result = None
    command = ["claude", *step.flags, *flags, "--max-budget-usd", f"{left:.2f}", "--", prompt]
    with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True) as claude:
        for line in claude.stdout:
            result = pass_on(line) or result
    if result is None:
        raise StepError(f"claude ended without a result, exit code {claude.returncode}")
    # Background agents give one session several results. The last one has the whole cost.
    emit({**result, "type": "session_result"})
    step.add(result)
    if result["is_error"] or result["subtype"] != "success":
        raise StepError(f"the {name} session ended with {result['subtype']}")


def main() -> None:
    *flags, _, task = sys.argv[1:]  # the runner ends its command with `-- <task>`
    step = Step(flags, float(os.environ["BENCH_STEP_CAP"]))
    error = None
    try:
        {"plain": plain, "rpi": rpi, "shaztack": shaztack}[os.environ["BENCH_SIDE"]](step, task)
    except StepError as failure:
        error = str(failure)
    except Exception as failure:
        # The runner ignores the exit code, so without a result line this step would look complete.
        traceback.print_exc()
        error = f"unexpected output of claude, {type(failure).__name__}"
    step.report(error)


if __name__ == "__main__":
    main()
