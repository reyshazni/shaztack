"""Run with: python3 -m unittest discover benchmark"""

import contextlib
import io
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path
from unittest import mock

import run
import status

HERE = Path(__file__).resolve().parent


class SessionTest(unittest.TestCase):
    """What session.py starts for one step, and what it reports to the runner."""

    def test_plain_is_one_session_with_the_task(self):
        step = run_step("plain", [{"cost": 0.5}])
        self.assertEqual((step.prompts, step.budgets, step.with_plugin), (["TASK"], ["4.00"], [False]))
        self.assertEqual((step.cost, step.tokens, step.outcome), (0.5, 10, "success"))

    def test_rpi_is_a_new_session_for_each_phase(self):
        step = run_step("rpi", [{"cost": 0.5}] * 4)
        self.assertEqual((step.cost, step.tokens, step.outcome), (2.0, 40, "success"))
        self.assertEqual(step.budgets, ["4.00", "3.50", "3.00", "2.50"])
        self.assertEqual(step.with_plugin, [True] * 4)
        self.assertEqual(step.flags, [["--model", "sonnet"]] * 4)
        for prompt in step.prompts:
            self.assertRegex(prompt, r"(?s)\A/rpi:rpi .+ \.agents/artifacts/step-1\n.+TASK\Z")

    def test_shaztack_is_one_ticket_that_the_user_merges(self):
        """Background agents give one session several results, and each one has the whole cost."""
        step = run_step("shaztack", [{"cost": 1.5, "results": 3, "branch": "feat/work"}])
        self.assertEqual((step.cost, step.reported, step.outcome), (1.5, 1.5, "success"))
        self.assertRegex(step.prompts[0], r"(?s)\A/shaztack:go .+TASK\Z")
        self.assertEqual(step.git("branch", "--show-current"), "main")
        self.assertEqual(step.git("log", "--format=%s", "main"), "work\nchore: add given files\nchore: start")
        self.assertEqual(step.git("worktree", "list").count("\n"), 0)

    def test_a_failed_session_fails_the_step(self):
        cases = [
            ("an error", "plain", [{"cost": 0.5, "subtype": "error_during_execution"}], 0.5,
             "the plain session ended with error_during_execution"),
            ("a crash counts as the whole step cap", "plain", [{"crash": True}], 4.0,
             "claude ended without a result, exit code 3"),
            ("an unknown cost counts as the whole step cap", "plain", [{"cost": None}], 4.0,
             "unexpected output of claude, TypeError"),
            ("a crash of a later phase", "rpi", [{"cost": 1.0}, {"crash": True}], 4.0,
             "claude ended without a result, exit code 3"),
            ("the step cap", "rpi", [{"cost": 4.1}], 4.1, "the step cap of $4.00 is reached before design"),
        ]  # fmt: skip
        for name, side, sessions, cost, outcome in cases:
            with self.subTest(name):
                step = run_step(side, sessions)
                self.assertEqual(step.cost, cost)
                self.assertIn(outcome, step.outcome)


class RunTest(unittest.TestCase):
    """What run.py checks and cleans up around the runner."""

    def test_token(self):
        cases = [
            ("the variable wins", "from-env", "from-keychain", "from-env"),
            ("the Keychain is second", "", "from-keychain", "from-keychain"),
            ("a line break is not part of it", "from-env\n", "", "from-env"),
            ("neither", "", "", "No token. Run `claude setup-token`"),
        ]
        for name, variable, keychain, expected in cases:
            with (
                self.subTest(name),
                tools(security=f"echo {keychain}"),
                mock.patch.dict(os.environ, {run.TOKEN_NAME: variable}),
            ):
                self.assertRegex(outcome(run.read_token), rf"\A{re.escape(expected)}(\Z|,)")

    def test_a_token_in_a_saved_file_is_reported(self):
        out = Path(temp_dir(self))
        (out / "clean.log").write_text("nothing here")
        self.assertEqual(outcome(run.check_leaks, [out], "secret"), "None")
        (out / "agent.log").write_text("env: secret")
        self.assertIn("agent.log", outcome(run.check_leaks, [out], "secret"))

    def test_a_leak_during_a_run_ends_with_an_error(self):
        with program(self) as root, tools(uv=f"echo ${run.TOKEN_NAME}"):
            self.assertIn("THE TOKEN IS IN THESE FILES", outcome(run.main))
        [plan] = root.glob("results/shop/*/plan.json")
        self.assertEqual(json.loads(plan.read_text())["pair_cap"], 45.0)

    def test_a_second_signal_does_not_stop_the_cleanup(self):
        """The second SIGTERM comes just before the cleanup, and `docker ps` sends Ctrl-C during it."""
        stop = run.stop

        def signal_then_stop(jobs):
            signal.raise_signal(signal.SIGTERM)
            stop(jobs)

        both_started = 'until [ "$(wc -l < "$pids")" -ge 3 ]; do sleep 0.05; done'
        with (
            program(self) as root,
            mock.patch.object(run, "stop", signal_then_stop),
            tools(
                uv=f"pids={root}/pids\necho $$ >> $pids\n{both_started}\nsleep 0.5\nkill -TERM $PPID\nexec sleep 60",
                docker='if [ "$1" = ps ]; then kill -INT $PPID; sleep 0.2; fi',
            ),
        ):
            outcome(run.main)
        pids = (root / "pids").read_text().split()
        self.assertEqual(len(pids), 3)
        for pid in pids:
            with self.subTest(pid), self.assertRaises(ProcessLookupError):
                os.kill(int(pid), 0)
        [report] = root.glob("results/shop/*/report.md")
        self.assertIn("- Pair 1: stopped before both sides finished", report.read_text())

    def test_only_one_benchmark_at_a_time(self):
        with program(self), run.only_one():
            self.assertIn("Another benchmark is running", outcome(run.main))

    def test_preflight(self):
        cases = [
            ("ready", "exit 0", 3 * 10**9, "None"),
            ("disk almost full", "exit 0", 3 * 10**9 - 1, "Only 3.0 GB of disk is free. A run needs 3 GB."),
            ("Docker is off", "exit 1", 3 * 10**9, "Docker is not running."),
        ]
        for name, docker, free, expected in cases:
            with self.subTest(name), tools(docker=docker), mock.patch("shutil.disk_usage") as disk:
                disk.return_value.free = free
                self.assertEqual(outcome(run.preflight), expected)

    def test_build_removes_only_its_own_old_images(self):
        folder = Path(temp_dir(self))
        (folder / "skills/plugins/rpi").mkdir(parents=True)
        with (
            mock.patch.multiple(run, WORK=folder, RUNNER=folder, SKILLS=folder / "skills"),
            tools(docker=f'echo "$@" >> {folder}/calls', uv="exit 0", git="exit 0"),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            run.build_image(folder / "plain.yaml")
        tag, build, prune = (folder / "calls").read_text().splitlines()
        self.assertEqual(tag, f"tag {run.IMAGE} {run.BASE_IMAGE}")
        self.assertIn(f"--build-arg BASE={run.BASE_IMAGE} -t {run.IMAGE}", build)
        self.assertEqual(prune, "image prune -f --filter label=shaztack.benchmark=slopcodebench")
        self.assertIn("LABEL shaztack.benchmark=slopcodebench", (HERE / "Dockerfile").read_text())

    def test_stop_leaves_other_containers_alone(self):
        restore_signals(self)
        calls = Path(temp_dir(self)) / "calls"
        docker = f"""case "$1 $2" in
          "ps -q") echo ours other ;;
          "inspect ours") echo /private/tmp/scb-ours/work ;;
          stop*|rm*) echo "$@" >> {calls} ;;
        esac"""
        runner = subprocess.Popen(["sleep", "60"], start_new_session=True)
        with tools(docker=docker):
            temp = mock.Mock()
            temp.name = "/tmp/scb-ours"
            run.stop([run.Job(Path(), runner, temp)])
        self.assertEqual(calls.read_text(), "stop -t 2 ours\nrm -f ours\n")
        self.assertIsNotNone(runner.poll())

    def test_spend_of_a_cut_off_step(self):
        """The runner's own number misses finished sessions when no final result line came."""
        step = Path(temp_dir(self))
        (step / "agent").mkdir()
        (step / "inference_result.json").write_text('{"usage": {"cost": 0.01}}')
        session = json.dumps({"type": "session_result", "total_cost_usd": 0.5})
        (step / "agent/stdout.jsonl").write_text(f"not json\n{session}\n{session}\n{session[:-5]}")
        self.assertEqual(run.step_cost(step), 1.0)

    def test_agent_config(self):
        with mock.patch.object(run, "WORK", Path(temp_dir(self))):
            plain, rpi = (json.loads(run.write_agent(side, 4.0).read_text()) for side in ("plain", "rpi"))
        self.assertEqual(rpi["cost_limits"]["max_retries"], 0)
        self.assertEqual(rpi["env"].pop("BENCH_SIDE"), "rpi")
        self.assertEqual(plain["env"].pop("BENCH_SIDE"), "plain")
        self.assertEqual(plain, rpi)

    def test_a_pair_above_the_cap_does_not_start(self):
        """The one step of `shop` can cost $4 on each of the 3 sides."""
        cases = [("11.99", "One pair of shop can cost $12.00, more than the $11.99 cap."), ("12", "incomplete")]
        for cap, expected in cases:
            with self.subTest(cap), program(self, "--cap", cap), tools(uv="exit 1"):
                self.assertIn(expected, outcome(run.main))

    def test_report(self):
        broken = {
            "a step has an error": {"had_error": True},
            "a step was never scored": {"evaluation": None},
            "the tests could not run": {"evaluation": {"infrastructure_failure": True}},
            "the code was not measured": {"erosion": None},
            "the runner failed": {"code": 1},
        }
        for name, damage in broken.items():
            with self.subTest(name):
                report = run_benchmark(self, cost=3.0, rpi_2=damage)
                self.assertEqual(report.status, "incomplete: 2 of 3 pairs")
                self.assertEqual(
                    list(report.rows), [*(f"{side}, mean" for side in run.SIDES), *(f"{side} {n}" for n in (1, 3) for side in run.SIDES)]
                )
                self.assertIn("- Pair 2: rpi 2 failed", report.text)

        report = run_benchmark(self, cost=3.0, rpi_3={"passed": 5})
        self.assertEqual(report.rows["plain 1"], "3 | 30 of 30 | 12 of 12 | 9 of 9 | 0.250 | $3.00 | 6.0 min | 3")
        self.assertEqual(report.rows["rpi, mean"], "2.7 | 28.3 of 30 | 12 of 12 | 9 of 9 | 0.250 | $3.00 | 6.0 min | 9")
        self.assertNotIn("test_secret", report.text)

    def test_ctrl_c_saves_the_spend(self):
        report = run_benchmark(self, cost=3.0, rpi_1={"interrupt": True})
        self.assertEqual(report.status, "incomplete: 0 of 3 pairs")
        self.assertIn("Counted $9.00", report.text)
        self.assertIn("- Pair 1: stopped before both sides finished\n- Pair 2: not started, the benchmark", report.text)

    def test_problems_run_at_the_same_time(self):
        benchmark = Benchmark(self, cost=1.0)
        reports = benchmark.run(problems=("cart", "mail", "shop"), parallel=3)
        self.assertEqual([report.status for report in reports], ["complete: 3 of 3 pairs"] * 3)
        self.assertEqual(benchmark.most_active, 9)
        first = [f"{problem} {side}-1" for problem in ("cart", "mail", "shop") for side in run.SIDES]
        self.assertEqual(benchmark.starts[:9], first)

    def test_a_full_disk_lets_the_active_runs_finish(self):
        preflight = mock.Mock(side_effect=[None, SystemExit("Only 1.0 GB of disk is free.")])
        [report] = Benchmark(self, cost=1.0).run(parallel=2, preflight=preflight)
        self.assertEqual(report.status, "incomplete: 1 of 3 pairs")
        self.assertIn("- Pair 2: not started, the benchmark stopped", report.text)

    def test_ignored(self):
        for path in (".work/runner/README.md", "results/dag_execution/1/report.md"):
            with self.subTest(path):
                ignored = subprocess.run(["git", "check-ignore", "-q", HERE / path], cwd=HERE)
                self.assertEqual(ignored.returncode, 0)


class StatusTest(unittest.TestCase):
    def test_status(self):
        root = Path(temp_dir(self))
        folder = root / "results/shop/1"
        save_step(folder / "plain-1/shop", 1, "plain", 1.5, {})
        (folder / "plain-1/result.json").touch()
        (folder / "plan.json").write_text(json.dumps({"problem": "shop", "runs": 2}))
        (folder / "rpi-1/shop/checkpoint_1").mkdir(parents=True)
        self.log(folder / "rpi-1/shop/infer.log")
        (root / "shop").mkdir()
        (root / "shop/checkpoint_1.md").touch()
        now = datetime(2026, 1, 1, 10, 6, 30, tzinfo=UTC)
        with mock.patch.object(run, "PROBLEMS", root):
            shown = status.show(root / "results", True, now)
            stopped = status.show(root / "results", False, now)
        self.assertEqual(
            shown,
            """\
shop, started 1
  plain 1: finished, step 1 of 1
    step 1: 2.0 min, $1.50, 9 of 10 tests (plain 2.0 min $1.50)
  rpi 1: running, step 1 of 1
    step 1: session 2, build, 6.5 min, about $0.75, last activity 30 s ago
            "Tests pass"
  shaztack 1: waiting
  plain 2: waiting
  rpi 2: waiting
  shaztack 2: waiting""",
        )
        self.assertIn("rpi 1: stopped", stopped)
        self.assertIn("plain 2: not started", stopped)

    def log(self, path: Path) -> None:
        """The log of a step whose design session is over and whose build session works."""
        payload = {"event": "Received payload"}
        events = [
            ("10:00:00", {"event": "agent.claude_code.start"}),
            ("10:00:01", payload | {"type": "session_start", "content": "design"}),
            ("10:02:00", {"event": "Received step", "cost": 0.5}),
            ("10:03:00", payload | {"type": "session_result", "content": "{}"}),
            ("10:03:01", payload | {"type": "session_start", "content": "build"}),
            ("10:05:00", payload | {"type": "assistant", "content": '[{"type": "text", "text": "Tests pass'}),
            ("10:06:00", {"event": "Received step", "cost": 0.25}),
        ]
        lines = [json.dumps(event | {"timestamp": f"2026-01-01 {time}"}) for time, event in events]
        path.write_text("\n".join([*lines, '{"event": "half a li']))


# Helpers

FAKE_CLAUDE = """#!{python}
import json, subprocess, sys
from pathlib import Path
home = Path({home!r})
number = len(list(home.glob("call-*")))
(home / f"call-{{number}}").write_text(json.dumps(sys.argv[1:]))
plan = json.loads((home / "plan.json").read_text())[number]
if "branch" in plan:
    for command in (["switch", "-qc", plan["branch"]], ["commit", "-q", "--allow-empty", "-m", "work"], ["worktree", "add", "-q", "-b", "worker", ".claude/worktrees/w1"]):
        subprocess.run(["git", *command], check=True)
if "crash" in plan:
    sys.exit(3)
subtype = plan.get("subtype", "success")
print("not json")
for _ in range(plan.get("results", 1)): print(json.dumps({{
    "type": "result", "subtype": subtype, "is_error": subtype != "success", "session_id": f"id-{{number}}",
    "total_cost_usd": plan.get("cost", 0), "result": "",
    "usage": {{"input_tokens": 10, "output_tokens": None}},
}}))
"""


class StepRun:
    def __init__(self, workspace: Path, calls: list[list[str]], output: str):
        self.workspace = workspace
        self.prompts = [call[-1] for call in calls]
        self.budgets = [call[call.index("--max-budget-usd") + 1] for call in calls]
        self.with_plugin = ["--plugin-dir" in call for call in calls]
        self.flags = [call[:2] for call in calls]
        lines = [json.loads(line) for line in output.splitlines() if line.startswith("{")]
        [self.result] = [line for line in lines if line["type"] == "result"]
        self.cost = self.result["total_cost_usd"]
        self.reported = sum(line["total_cost_usd"] or 0 for line in lines if line["type"] == "session_result")
        self.tokens = self.result["usage"]["input_tokens"]
        self.outcome = self.result["result"] if self.result["is_error"] else self.result["subtype"]

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.workspace, capture_output=True, text=True).stdout.strip()


def run_step(side: str, sessions: list[dict]) -> StepRun:
    """Runs session.py as the runner does, with a fake `claude` that plays the given sessions."""
    root = Path(tempfile.mkdtemp())
    unittest.addModuleCleanup(subprocess.run, ["rm", "-rf", root])
    workspace = root / "workspace"
    workspace.mkdir()
    (workspace / "given.txt").write_text("from the problem")
    (root / "plan.json").write_text(json.dumps(sessions))
    (root / "claude").write_text(FAKE_CLAUDE.format(python=sys.executable, home=str(root)))
    (root / "claude").chmod(0o755)
    env = os.environ | {"PATH": f"{root}:{os.environ['PATH']}", "BENCH_SIDE": side, "BENCH_STEP_CAP": "4"}
    env |= {"BENCH_PLUGINS": "/opt/plugins", "GIT_CONFIG_GLOBAL": "/dev/null"}
    env |= {f"GIT_{who}_{what}": "bench" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")}
    command = [sys.executable, HERE / "session.py", "--model", "sonnet", "--print", "--", "TASK"]
    output = subprocess.run(command, cwd=workspace, env=env, capture_output=True, text=True, check=True).stdout
    calls = [json.loads(path.read_text()) for path in sorted(root.glob("call-*"))]
    return StepRun(workspace, calls, output)


class Report:
    def __init__(self, text: str):
        self.text = text
        self.status = next(line for line in text.splitlines() if "complete: " in line)
        cells = [line.strip("| ").split(" | ", 1) for line in text.splitlines() if line.startswith("| ")]
        self.rows = {name: numbers for name, numbers in cells if name != "Run"}


class Benchmark:
    """Pairs of 3 steps with a $4 step cap, so one pair can cost $36. The runs are fake and end after one look."""

    def __init__(self, test: unittest.TestCase, cost: float, **damage: dict):
        """`rpi_2` changes the last step of the second rpi run."""
        self.root, self.cost, self.damage = Path(temp_dir(test)), cost, damage
        self.starts: list[str] = []
        self.active = self.most_active = 0

    def run(self, problems: tuple[str, ...] = ("shop",), parallel: int = 1, preflight=None) -> list:
        for problem in problems:
            (self.root / "problems" / problem).mkdir(parents=True)
            for number in (1, 2, 3):
                (self.root / "problems" / problem / f"checkpoint_{number}.md").touch()
            (self.root / problem).mkdir()
        plans = [run.Plan(problem, runs=3, pair_cap=45.0, step_cap=4.0) for problem in problems]
        pairs = [run.Pair(plan, number, self.root / plan.problem) for number in (1, 2, 3) for plan in plans]
        with (
            mock.patch.multiple(
                run, PROBLEMS=self.root / "problems", start_side=self.start_side, POLL_SECONDS=0,
                preflight=preflight or (lambda: None), stop=lambda jobs: None,
            ),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
            contextlib.suppress(SystemExit),
        ):  # fmt: skip
            run.run_pairs(pairs, dict.fromkeys(run.SIDES, self.root), "token", parallel)
        return [Report((self.root / problem / "report.md").read_text()) for problem in problems]

    def start_side(self, agent: Path, problem: str, run_dir: Path, token: str) -> run.Job:
        side, number = run_dir.name.split("-")
        change = self.damage.get(f"{side}_{number}", {})
        for step in (1, 2, 3):
            save_step(run_dir / problem, step, side, self.cost / 3, change if step == 3 else {})
        self.starts.append(f"{problem} {run_dir.name}")
        self.active += 1
        self.most_active = max(self.most_active, self.active)
        looks = iter([None])

        def poll() -> int | None:
            if "interrupt" in change:
                raise KeyboardInterrupt
            for look in looks:
                return look
            return change.get("code", 0)

        def cleanup() -> None:
            self.active -= 1

        return run.Job(run_dir, mock.Mock(poll=poll), mock.Mock(cleanup=cleanup))


def run_benchmark(test: unittest.TestCase, cost: float, **damage: dict) -> Report:
    [report] = Benchmark(test, cost, **damage).run()
    return report


@contextlib.contextmanager
def program(test: unittest.TestCase, *flags: str):
    """Lets run.main() work in an empty folder, on a problem with one step and without clones or images."""
    root = Path(temp_dir(test)).resolve()
    (root / "runner/configs/models").mkdir(parents=True)
    (root / "problems/shop").mkdir(parents=True)
    (root / "problems/shop/checkpoint_1.md").touch()
    (root / "sonnet-5.6.yaml").touch()
    restore_signals(test)
    with (
        mock.patch.multiple(
            run, HERE=root, WORK=root, RUNNER=root / "runner", PROBLEMS=root / "problems",
            read_token=lambda: "dummy-secret", preflight=lambda: None, checkout=lambda folder: None,
            build_image=lambda agent: None, remove_orphans=lambda: None, commits=dict,
        ),
        mock.patch.object(sys, "argv", ["run.py", "--problem", "shop", *flags]),
    ):  # fmt: skip
        yield root


def save_step(problem_dir: Path, number: int, side: str, cost: float, change: dict) -> None:
    """Writes the files that the runner leaves for one step."""
    step = problem_dir / f"checkpoint_{number}"
    (step / "agent").mkdir(parents=True)
    inference = {"had_error": change.get("had_error", False), "usage": {"cost": cost}, "elapsed": 120}
    (step / "inference_result.json").write_text(json.dumps(inference))
    counts = {"pass_counts": {"Core": 4, "Error": 5}, "total_counts": {"Core": 5, "Error": 5}}
    evaluation = change.get("evaluation", counts | {"infrastructure_failure": False, "tests": ["test_secret"]})
    if evaluation:
        (step / "evaluation.json").write_text(json.dumps(evaluation))
    sessions = ["id"] * (3 if side == "rpi" else 1)
    output = [{"type": "result", "session_ids": sessions}]
    if side == "plain":
        output += [
            {"type": "session_start", "message": {"content": {"text": "plain"}}},
            {"type": "session_result", "duration_ms": 120000, "total_cost_usd": cost},
        ]
    (step / "agent/stdout.jsonl").write_text("\n".join(map(json.dumps, output)))
    row = {
        "idx": number, "checkpoint": step.name, "duration": 120, "erosion": change.get("erosion", 0.25),
        "passed_tests": change.get("passed", 10), "total_tests": 10,
        "core_passed": 4, "core_total": 4, "regression_passed": 3, "regression_total": 3,
    }  # fmt: skip
    with open(problem_dir.parent / "checkpoint_results.jsonl", "a") as rows:
        rows.write(json.dumps(row) + "\n")


@contextlib.contextmanager
def tools(**scripts: str):
    """Puts fake command line tools first in PATH."""
    with tempfile.TemporaryDirectory() as folder:
        for name, script in scripts.items():
            path = Path(folder) / name
            path.write_text(f"#!/bin/sh\n{script}\n")
            path.chmod(0o755)
        with mock.patch.dict(os.environ, {"PATH": f"{folder}:{os.environ['PATH']}"}):
            yield


def restore_signals(test: unittest.TestCase) -> None:
    for sign in run.STOP_SIGNALS:
        test.addCleanup(signal.signal, sign, signal.getsignal(sign))


def temp_dir(test: unittest.TestCase) -> str:
    folder = tempfile.TemporaryDirectory()
    test.addCleanup(folder.cleanup)
    return folder.name


def outcome(function, *args) -> str:
    """The returned value, or the message that the program exits with."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return str(function(*args))
    except SystemExit as stop:
        return str(stop.code)


if __name__ == "__main__":
    unittest.main()
