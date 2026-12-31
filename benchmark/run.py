#!/usr/bin/env python3
"""Runs SlopCodeBench problems with plain Claude Code, HumanLayer rpi and shaztack."""

import argparse
import contextlib
import fcntl
import getpass
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterable, Iterator
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
WORK = HERE / ".work"
RUNNER = WORK / "runner"
PROBLEMS = WORK / "problems"
SKILLS = WORK / "skills"
SOURCES = {
    RUNNER: ("https://github.com/SprocketLab/slop-code-bench.git", "590b23a8b462dc4d060b195b9ba48f8e6dda7adf"),
    PROBLEMS: ("https://github.com/gabeorlanski/scb-problems.git", "9cd9ca3a51c3d3e2a99d2488a25baf73a2204451"),
    SKILLS: ("https://github.com/humanlayer/skills.git", "4d69d20f6e9b57b4fcf0d501ccfb1be961f0f329"),
}
ENVIRONMENT = "configs/environments/docker-python3.12-uv.yaml"
CLAUDE_VERSION = "2.1.358"
IMAGE = f"slop-code:claude_code-{CLAUDE_VERSION}-python3.12"
BASE_IMAGE = f"{IMAGE}-base"
IMAGE_LABEL = "shaztack.benchmark=slopcodebench"
MIN_FREE_BYTES = 3 * 10**9
POLL_SECONDS = 1.0
STOP_SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
TOKEN_NAME = "CLAUDE_CODE_OAUTH_TOKEN"
KEYCHAIN_ITEM = "scbench-oauth"
SIDES = ("plain", "rpi", "shaztack")
# Passed and total, as the runner names them.
TESTS = (("passed_tests", "total_tests"), ("core_passed", "core_total"), ("regression_passed", "regression_total"))


@dataclass(frozen=True)
class Plan:
    """What is fixed before the first run starts."""

    problem: str
    runs: int
    pair_cap: float
    step_cap: float
    sides: tuple[str, ...] = SIDES

    @property
    def steps(self) -> list[str]:
        return sorted(path.stem for path in (PROBLEMS / self.problem).glob("checkpoint_*.md"))

    @property
    def worst_case(self) -> float:
        """What one pair costs if every step uses its whole cap."""
        return round(len(self.sides) * len(self.steps) * self.step_cap, 2)


@dataclass(frozen=True)
class Run:
    name: str
    error: str
    numbers: dict[str, float]


@dataclass(frozen=True)
class Job:
    run_dir: Path
    runner: subprocess.Popen
    temp: tempfile.TemporaryDirectory


@dataclass(eq=False)
class Pair:
    """One run of each side. They run at the same time, so both have the same load on the machine."""

    plan: Plan
    number: int
    out: Path
    jobs: list[Job] = field(default_factory=list)
    runs: list[Run] = field(default_factory=list)
    error: str = "not started, the benchmark stopped"

    def start(self, agents: dict[str, Path], token: str) -> None:
        self.error = "stopped before both sides finished"
        for side, agent in agents.items():
            self.jobs.append(start_side(agent, self.plan.problem, self.out / f"{side}-{self.number}", token))

    def is_over(self) -> bool:
        return all(job.runner.poll() is not None for job in self.jobs)

    def finish(self) -> None:
        self.runs = [read_run(job.run_dir, self.plan, job.runner.poll()) for job in self.jobs]
        self.error = ". ".join(f"{run.name} failed, {run.error}" for run in self.runs if run.error)
        for job in self.jobs:
            job.temp.cleanup()


def main() -> None:
    args = parse_args()
    for sign in STOP_SIGNALS:
        # nohup ignores SIGHUP on purpose.
        if signal.getsignal(sign) != signal.SIG_IGN:
            signal.signal(sign, stop_once)
    with only_one():
        benchmark(args)


def stop_once(*_: object) -> None:
    ignore_signals()
    raise KeyboardInterrupt


def ignore_signals() -> None:
    """A second Ctrl-C would leave a runner alive, and it would go on to spend money."""
    for sign in STOP_SIGNALS:
        signal.signal(sign, signal.SIG_IGN)


@contextlib.contextmanager
def only_one() -> Iterator[None]:
    """Two benchmarks would overwrite each other's step cap and image."""
    WORK.mkdir(exist_ok=True)
    with open(WORK / "lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            sys.exit("Another benchmark is running. Wait for it, or stop it.")
        yield


def benchmark(args: argparse.Namespace) -> None:
    token = read_token()
    preflight()
    remove_orphans()
    for folder in SOURCES:
        checkout(folder)
    plans = [Plan(problem, args.runs, args.cap, args.step_cap, tuple(args.side)) for problem in dict.fromkeys(args.problem)]
    for plan in plans:
        if not plan.steps:
            sys.exit(f"No problem named {plan.problem!r}. The names are the folders in {PROBLEMS}.")
        if plan.worst_case > args.cap:
            sys.exit(
                f"One pair of {plan.problem} can cost ${plan.worst_case:.2f}, more than the ${args.cap:.2f} cap. "
                "Raise --cap or lower --step-cap."
            )
    shutil.copy(HERE / "sonnet-5.6.yaml", RUNNER / "configs/models")
    agents = {side: write_agent(side, args.step_cap) for side in dict.fromkeys(args.side)}
    build_image(next(iter(agents.values())))

    started = f"{datetime.now().astimezone():%Y%m%dT%H%M%S}"
    outs = {plan: HERE / "results" / plan.problem / started for plan in plans}
    for plan, out in outs.items():
        out.mkdir(parents=True)
        print(f"Results: {out}")
        fixed = asdict(plan) | {"parallel": args.parallel, "commits": commits()}
        (out / "plan.json").write_text(json.dumps(fixed, indent=2))
    # The first pair of each problem comes before any second pair, in case the money ends.
    pairs = [Pair(plan, number, out) for number in range(1, args.runs + 1) for plan, out in outs.items()]
    needed = sum(pair.plan.worst_case for pair in pairs)
    print(f"{len(pairs)} pairs can cost ${needed:.2f} at most, all together.")
    try:
        run_pairs(pairs, agents, token, args.parallel)
    finally:
        check_leaks(list(outs.values()), token)


def run_pairs(pairs: list[Pair], agents: dict[str, Path], token: str, parallel: int) -> None:
    waiting, active = list(pairs), []
    try:
        while waiting or active:
            for pair in [pair for pair in active if pair.is_over()]:
                active.remove(pair)
                pair.finish()
                print(f"{pair.plan.problem}, pair {pair.number}: {pair.error or 'done'}, ${spent(pairs):.2f} so far")
            if waiting and len(active) < parallel:
                try:
                    preflight()
                except SystemExit as problem:
                    # The active runs are paid for, so they can finish.
                    print(f"No more pairs start. {problem}", file=sys.stderr)
                    waiting.clear()
                    continue
                active.append(waiting.pop(0))
                active[-1].start(agents, token)
                continue
            time.sleep(POLL_SECONDS)
    except KeyboardInterrupt:
        sys.exit("Stopped.")
    finally:
        if active:
            stop([job for pair in active for job in pair.jobs])
        for out in dict.fromkeys(pair.out for pair in pairs):
            report = write_report([pair for pair in pairs if pair.out == out])
            (out / "report.md").write_text(report)
            print(report)
    if any(pair.error for pair in pairs):
        sys.exit("The benchmark is incomplete. The report above says why.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    count = {"type": int, "choices": range(1, 11), "metavar": "1-10"}
    parser.add_argument(
        "--problem", nargs="+", default=["dag_execution"], help="folder names in scb-problems (default: dag_execution)"
    )
    parser.add_argument("--side", nargs="+", choices=SIDES, default=SIDES, help="which sides run (default: all)")
    parser.add_argument("--runs", **count, default=3, help="runs per side and problem (default: %(default)s)")
    parser.add_argument("--parallel", **count, default=1, help="pairs at the same time (default: %(default)s)")
    parser.add_argument("--cap", type=dollars, default=45.0, help="USD for one pair of runs (default: %(default)s)")
    parser.add_argument("--step-cap", type=dollars, default=4.0, help="USD per step and side (default: %(default)s)")
    return parser.parse_args()


def dollars(text: str) -> float:
    amount = float(text)
    if not 0.01 <= amount < 1000:
        raise argparse.ArgumentTypeError("must be from 0.01 to 999")
    return amount


def read_token() -> str:
    if token := os.environ.get(TOKEN_NAME, "").strip():
        return token
    if shutil.which("security"):
        command = ["security", "find-generic-password", "-a", getpass.getuser(), "-s", KEYCHAIN_ITEM, "-w"]
        found = subprocess.run(command, capture_output=True, text=True)
        if token := found.stdout.strip():
            return token
    sys.exit(
        f"No token. Run `claude setup-token`, then set {TOKEN_NAME}, "
        f"or on macOS save it as the Keychain item {KEYCHAIN_ITEM!r}. README.md shows both."
    )


def preflight() -> None:
    if subprocess.run(["docker", "info"], capture_output=True).returncode:
        sys.exit("Docker is not running.")
    free = shutil.disk_usage(HERE).free
    if free < MIN_FREE_BYTES:
        sys.exit(f"Only {free / 10**9:.1f} GB of disk is free. A run needs {MIN_FREE_BYTES / 10**9:.0f} GB.")


def remove_orphans() -> None:
    """A runner that was killed leaves containers, and they go on to spend money. The lock says that no other run is alive."""
    listed = ["docker", "ps", "-aq", "--filter", f"label={IMAGE_LABEL}"]
    if ours := subprocess.run(listed, capture_output=True, text=True).stdout.split():
        subprocess.run(["docker", "rm", "-f", *ours], capture_output=True)


def checkout(folder: Path) -> None:
    url, commit = SOURCES[folder]
    subprocess.run(["git", "init", "-q", folder], check=True)
    head = subprocess.run(["git", "-C", folder, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != commit:
        subprocess.run(["git", "-C", folder, "fetch", "-q", "--depth", "1", url, commit], check=True)
        subprocess.run(["git", "-C", folder, "checkout", "-q", "--force", "FETCH_HEAD"], check=True)


def commits() -> dict[str, str]:
    return {folder.name: commit for folder, (_, commit) in SOURCES.items()}


def write_agent(side: str, step_cap: float) -> Path:
    """The sides differ only in BENCH_SIDE. The runner reads YAML, and JSON is valid YAML."""
    agent = {
        "type": "claude_code",
        "version": CLAUDE_VERSION,
        "binary": "/opt/bench/session.py",
        "permission_mode": "bypassPermissions",
        # A retry would continue one session and skip the ones after it.
        "cost_limits": {"cost_limit": 0, "net_cost_limit": 0, "max_retries": 0},
        "env": {
            "BENCH_SIDE": side,
            "BENCH_STEP_CAP": str(step_cap),
            "BENCH_PLUGINS": "/opt/plugins",
            # Every side does all of its work with the same model.
            "CLAUDE_CODE_SUBAGENT_MODEL": "claude-sonnet-5-6",
            "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
        },
    }
    path = WORK / f"{side}.yaml"
    path.write_text(json.dumps(agent, indent=2))
    return path


def build_image(agent: Path) -> None:
    """The runner's image with session.py and the plugin on top, under the tag that the runner looks for."""
    print("Building the image. The first build takes a while.")
    # Without --force-build, each run would stack a new layer on the last image.
    command = slop_code("docker", "build-agent", "--force-build", agent, ENVIRONMENT)
    subprocess.run(command, cwd=RUNNER, env=runner_env(), check=True)
    # Without its own name, it would stay on the disk as a nameless 7 GB image.
    subprocess.run(["docker", "tag", IMAGE, BASE_IMAGE], check=True)
    context = WORK / "image"
    shutil.rmtree(context, ignore_errors=True)
    plugins = context / "plugins"
    shutil.copytree(SKILLS / "plugins/rpi", plugins / "rpi")
    for name in (".claude-plugin", "agents", "scripts", "skills"):
        shutil.copytree(HERE.parent / name, plugins / "shaztack" / name)
    for name in ("Dockerfile", "session.py"):
        shutil.copy(HERE / name, context)
    subprocess.run(["docker", "build", "-q", "--build-arg", f"BASE={BASE_IMAGE}", "-t", IMAGE, context], check=True)
    # Only images without a name and with our label: the ones that this build replaced.
    subprocess.run(["docker", "image", "prune", "-f", "--filter", f"label={IMAGE_LABEL}"], check=True)


def start_side(agent: Path, problem: str, run_dir: Path, token: str) -> Job:
    # Not in .work, because the runner puts sockets here and their path must be short.
    temp = tempfile.TemporaryDirectory(prefix="scb-", ignore_cleanup_errors=True)
    command = slop_code(
        "run", "--agent", agent, "--model", "claude_code_oauth/sonnet-5.6", "--environment", ENVIRONMENT,
        "--prompt", "configs/prompts/just-solve.jinja", "--problem", problem, "--no-live-progress",
        "thinking=medium", f"save_dir={run_dir.parent}", f"save_template={run_dir.name}",
    )  # fmt: skip
    env = runner_env() | {TOKEN_NAME: token, "TMPDIR": temp.name}
    with open(f"{run_dir}.log", "w") as log:
        # Its own process group, so Ctrl-C reaches it only through stop().
        runner = subprocess.Popen(command, cwd=RUNNER, env=env, stdout=log, stderr=log, start_new_session=True)
    return Job(run_dir, runner, temp)


def slop_code(*args: str | Path) -> list[str | Path]:
    return ["uv", "run", "-q", "slop-code", "--quiet", *args]


def runner_env() -> dict[str, str]:
    # Some pinned packages of the runner have no build for newer Python versions.
    return os.environ | {"UV_PYTHON": "3.12", "SCBENCH_PROBLEMS_PATH": str(PROBLEMS)}


def stop(jobs: list[Job]) -> None:
    """Stops the containers of the jobs, then their runners, which save the log of the step when its session ends."""
    ignore_signals()
    listed = subprocess.run(["docker", "ps", "-q"], capture_output=True, text=True).stdout.split()
    ours = []
    for container in listed:
        sources = ["docker", "inspect", container, "--format", "{{range .Mounts}}{{.Source}}\n{{end}}"]
        mounts = subprocess.run(sources, capture_output=True, text=True).stdout
        if any(job.temp.name in mounts for job in jobs):
            ours.append(container)
    if ours:
        subprocess.run(["docker", "stop", "-t", "2", *ours], capture_output=True)
    alive = [job for job in jobs if job.runner.poll() is None]
    for sign in (signal.SIGINT, signal.SIGKILL):
        for job in alive:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(job.runner.pid, sign)
        deadline = time.monotonic() + 20
        for job in alive:
            with contextlib.suppress(subprocess.TimeoutExpired):
                job.runner.wait(timeout=max(0, deadline - time.monotonic()))
    # A runner that had to be killed did not remove them.
    if ours:
        subprocess.run(["docker", "rm", "-f", *ours], capture_output=True)
    for job in jobs:
        job.temp.cleanup()


def read_run(run_dir: Path, plan: Plan, code: int) -> Run:
    name = run_dir.name.replace("-", " ")
    metrics = run_dir / "checkpoint_results.jsonl"
    rows = [json.loads(line) for line in metrics.read_text().splitlines()] if metrics.exists() else []
    steps = [run_dir / plan.problem / step for step in plan.steps]
    measured = {row["checkpoint"] for row in rows if row.get("erosion") is not None}
    finished = [step for step in steps if step.name in measured and is_scored(step)]
    if code or len(finished) < len(steps):
        return Run(name, f"{len(finished)} of {len(steps)} steps finished, runner exit code {code}", {})
    numbers = {key: sum(row[key] for row in rows) for pair in TESTS for key in pair}
    numbers["erosion"] = max(rows, key=lambda row: row["idx"])["erosion"]
    numbers["strict"] = sum(row["passed_tests"] == row["total_tests"] for row in rows)
    numbers["cost"] = sum(map(step_cost, steps))
    numbers["minutes"] = sum(row["duration"] for row in rows) / 60
    numbers["sessions"] = sum(map(session_count, steps))
    return Run(name, "", numbers)


def is_scored(step: Path) -> bool:
    """A step that was cut off can say that it had no error, so its tests must also have run."""
    inference, evaluation = step / "inference_result.json", step / "evaluation.json"
    if not inference.exists() or not evaluation.exists():
        return False
    failed = json.loads(inference.read_text())["had_error"]
    return not failed and not json.loads(evaluation.read_text())["infrastructure_failure"]


def session_count(step: Path) -> int:
    [result] = log_entries(step, "result")
    return len(result["session_ids"])


def write_report(pairs: list[Pair]) -> str:
    """The report of one problem."""
    plan = pairs[0].plan
    good = [pair.runs for pair in pairs if not pair.error]
    status = "complete" if len(good) == plan.runs else "incomplete"
    lines = [
        f"# {plan.problem}: {', '.join(plan.sides)}",
        "",
        f"{status}: {len(good)} of {plan.runs} pairs",
        "",
        f"Counted ${spent(pairs):.2f} for all pairs. One pair can cost ${plan.worst_case:.2f} at most.",
        "",
    ]
    if good:
        means = [Run(f"{side}, mean", "", mean(runs)) for side, runs in zip(plan.sides, zip(*good))]
        lines += [
            "| Run | Strict steps | Tests passed | Core | Regression | Erosion | Cost | Time | Sessions |",
            "|---|---|---|---|---|---|---|---|---|",
            *(table_row(run) for run in [*means, *(run for runs in good for run in runs)]),
            "",
            "A strict step passes all of its tests, also those of earlier steps. Erosion is from the last step, and lower is better, "
            "but many small helpers can lower it too. The other numbers add up all steps.",
        ]
    if left_out := [f"- Pair {pair.number}: {pair.error}" for pair in pairs if pair.error]:
        lines += ["", "Left out of the table:", "", *left_out]
    return "\n".join(lines) + "\n"


def mean(runs: tuple[Run, ...]) -> dict[str, float]:
    return {key: fmean(run.numbers[key] for run in runs) for key in runs[0].numbers}


def table_row(run: Run) -> str:
    def short(key: str) -> str:
        return f"{run.numbers[key]:.1f}".removesuffix(".0")

    tests = [f"{short(passed)} of {short(total)}" for passed, total in TESTS]
    erosion, cost, minutes = (run.numbers[key] for key in ("erosion", "cost", "minutes"))
    cells = [run.name, short("strict"), *tests, f"{erosion:.3f}", f"${cost:.2f}", f"{minutes:.1f} min", short("sessions")]
    return f"| {' | '.join(cells)} |"


def spent(pairs: Iterable[Pair]) -> float:
    runs = [job.run_dir for pair in pairs for job in pair.jobs]
    return sum(step_cost(step) for run_dir in runs for step in run_dir.glob("*/checkpoint_*"))


def step_cost(step: Path) -> float:
    """The runner only has a low estimate for a step that was cut off, so the finished sessions in the log count too."""
    result = step / "inference_result.json"
    reported = json.loads(result.read_text())["usage"]["cost"] if result.exists() else 0.0
    return max(reported, sum(session["total_cost_usd"] for session in log_entries(step, "session_result")))


def log_entries(step: Path, kind: str) -> list[dict]:
    log = step / "agent/stdout.jsonl"
    lines = log.read_text().splitlines() if log.exists() else []
    entries = []
    for line in lines:
        # A stopped runner can leave half a line.
        with contextlib.suppress(json.JSONDecodeError):
            entries.append(json.loads(line))
    return [entry for entry in entries if isinstance(entry, dict) and entry.get("type") == kind]


def check_leaks(outs: list[Path], token: str) -> None:
    files = [path for out in outs for path in out.rglob("*") if path.is_file()]
    leaks = [str(path) for path in files if token.encode() in path.read_bytes()]
    if leaks:
        sys.exit("THE TOKEN IS IN THESE FILES. Delete them and revoke the token:\n" + "\n".join(leaks))


if __name__ == "__main__":
    main()
