# Benchmark

[SlopCodeBench](https://www.scbench.ai/) as it is: its problems, its hidden tests, its scores. Each problem grows in steps, and each step changes the code of the step before. So it shows if code stays easy to change.

Three sides get the same model, effort, prompt and cost cap: plain Claude Code, HumanLayer `rpi`, and shaztack.

## The loop

1. **Prepare.** All tests of shaztack pass, and no known problem is open.
2. **Run** a tuning problem. The first round runs all sides, three times each. Later rounds run only `--side shaztack`, because the other sides do not change.
3. **Look** at three things: did each step of the flow happen, which hidden tests failed, and how does the code look (`quality.py`).
4. **Find the cause** of each lost test and of each worse number. Ask if it is general, or only true for this problem.
5. **Change** shaztack only for a general cause, with a test where one is possible. Keep a copy of the version before.
6. **Run again.** Keep the change if it helps, and take it back if it does not.

A tuning problem is good when shaztack fails fewer hidden tests than each other side in the last step, as a mean, its erosion is not higher, and each step of the flow happened in each run.

Stop, and report what is known, after two rounds in a row without a gain, or after four rounds on one problem. When both tuning problems are good, run the proof problems once.

| Use | Problems |
|---|---|
| Tuning | `dag_execution`, `datagate` |
| Proof | `file_merger` (4 steps), `log_query` (5), `mvvault` (6) |

Nobody reads the text or the tests of the proof problems before the run. If we change shaztack because of a proof problem, it becomes a tuning problem, and we pick a new one.

## The rule, written on 31 December 2026, before any proof run

Three runs for each side and problem. shaztack is better than another side if both are true:

- It fails fewer hidden tests in the last step, as a mean, in at least 2 of the 3 problems.
- In no problem are all of its runs worse than all runs of the other side.

If the runs of one side differ more than the gap between the sides, the answer is "not proven". We also report strict steps, erosion, test lines, time and cost, and we report a loss like a win.

## Limits

- Nobody answers questions, so shaztack must take its own recommendations. Real use can be better.
- Small Python programs, started from zero. It says nothing about old repos, Go or infrastructure.
- Erosion can also go down because of many small helpers.

## Run it

You need Docker, [uv](https://docs.astral.sh/uv/), about 10 GB of disk, and a token from `claude setup-token`, in `CLAUDE_CODE_OAUTH_TOKEN` or in the macOS Keychain:

```sh
security add-generic-password -a "$USER" -s scbench-oauth -w
```

```sh
python3 benchmark/run.py --problem dag_execution --runs 1 --step-cap 8 --cap 80
python3 benchmark/status.py --watch
```

`--parallel` sets how many rounds run at the same time. A run costs real money or uses up your plan. Press Ctrl-C once to stop it. The results are in `benchmark/results/`, and git ignores them, because the authors ask that the tests stay out of training data.
