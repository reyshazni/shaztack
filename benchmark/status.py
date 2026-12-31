#!/usr/bin/env python3
"""Shows what each run of the last benchmark does now, or did. It only reads files and costs nothing."""

import argparse
import contextlib
import fcntl
import json
import re
import time
from datetime import UTC, datetime
from pathlib import Path

import run

LOG_TIME = "%Y-%m-%d %H:%M:%S"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--watch", action="store_true", help="show it again every 5 seconds")
    watch = parser.parse_args().watch
    while True:
        text = show(run.HERE / "results", is_running(), datetime.now(UTC))
        print(f"\033[2J\033[H{text}" if watch else text, flush=True)
        if not watch:
            return
        time.sleep(5)


def is_running() -> bool:
    lock_file = run.WORK / "lock"
    if not lock_file.exists():
        return False
    with open(lock_file) as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


def show(results: Path, running: bool, now: datetime) -> str:
    plans = sorted(results.glob("*/*/plan.json"), key=lambda path: path.stat().st_mtime)
    if not plans:
        return "No benchmark started yet."
    lines = []
    # Problems that started together have the same folder name.
    for path in [path for path in plans if path.parent.name == plans[-1].parent.name]:
        plan = json.loads(path.read_text())
        lines.append(f"{plan['problem']}, started {path.parent.name}")
        for number in range(1, plan["runs"] + 1):
            for side in plan.get("sides", run.SIDES):
                lines += show_run(path.parent / f"{side}-{number}", plan["problem"], running, now)
        lines.append("")
    return "\n".join(lines).rstrip()


def show_run(run_dir: Path, problem: str, running: bool, now: datetime) -> list[str]:
    name = run_dir.name.replace("-", " ")
    total = len(list((run.PROBLEMS / problem).glob("checkpoint_*.md")))
    started = sorted((run_dir / problem).glob("checkpoint_*"))
    if not started:
        return [f"  {name}: {'waiting' if running else 'not started'}"]
    over = (run_dir / "result.json").exists()
    state = "finished" if over else "running" if running else "stopped"
    lines = [f"  {name}: {state}, step {len(started)} of {total}"]
    for step in started:
        title = f"    step {step.name.removeprefix('checkpoint_')}: "
        if (step / "inference_result.json").exists():
            lines.append(title + finished_step(step))
        else:
            lines.append(title + open_step(run_dir / problem / "infer.log", now))
    return lines


def finished_step(step: Path) -> str:
    inference = json.loads((step / "inference_result.json").read_text())
    parts = [f"{inference['elapsed'] / 60:.1f} min", f"${run.step_cost(step):.2f}"]
    evaluation = step / "evaluation.json"
    if inference["had_error"]:
        parts.append("ERROR")
    if evaluation.exists():
        counts = json.loads(evaluation.read_text())
        parts.append(f"{sum(counts['pass_counts'].values())} of {sum(counts['total_counts'].values())} tests")
    else:
        parts.append("not scored yet")
    names = [entry["message"]["content"]["text"] for entry in run.log_entries(step, "session_start")]
    results = run.log_entries(step, "session_result")
    names += ["session"] * (len(results) - len(names))
    sessions = [
        f"{name} {result.get('duration_ms', 0) / 60000:.1f} min ${result['total_cost_usd']:.2f}"
        for name, result in zip(names, results)
    ]
    return ", ".join(parts) + f" ({', '.join(sessions)})"


def open_step(log: Path, now: datetime) -> str:
    """The runner saves the output of a step only at its end, so this reads the runner's own log."""
    events = [json.loads(line) for line in log.read_text().splitlines() if line.endswith("}")] if log.exists() else []
    starts = [index for index, event in enumerate(events) if event["event"] == "agent.claude_code.start"]
    if not starts:
        return "starts"
    events = events[starts[-1] :]
    began, last = (
        datetime.strptime(event["timestamp"], LOG_TIME).replace(tzinfo=UTC) for event in (events[0], events[-1])
    )
    cost = sum(event["cost"] for event in events if event["event"] == "Received step")
    over = sum(event.get("type") == "session_result" for event in events)
    names = [event["content"] for event in events if event.get("type") == "session_start"]
    texts = [
        found[1]
        for event in events
        if event.get("type") == "assistant" and (found := re.search(r'"type": "text", "text": "(.+)', event["content"]))
    ]
    session = f"session {over + 1}" + (f", {names[-1]}" if names else "")
    parts = [
        f"{session}, {(now - began).total_seconds() / 60:.1f} min, about ${cost:.2f}",
        f"last activity {(now - last).total_seconds():.0f} s ago",
    ]
    return ", ".join(parts) + (f'\n            "{texts[-1]}"' if texts else "")


if __name__ == "__main__":
    with contextlib.suppress(KeyboardInterrupt):
        main()
