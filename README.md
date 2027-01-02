<h1 align="center">shaztack</h1>

<p align="center">
  A software factory for Claude Code.<br>
  You bring a ticket and make the decisions. It brings a reviewed branch, with proof for every step.
</p>

<p align="center">
  <a href="#try-it">Install</a> ·
  <a href="skills/go/SKILL.md">How it decides</a> ·
  <a href="benchmark/README.md">Benchmark</a> ·
  <a href="SOURCES.md">Sources</a>
</p>

---

Agents skip steps, read half of the ticket, and say "done" too early. In shaztack you talk with one agent, and it gives the work to others. A plain script checks after each step if the evidence is there, and nothing is ready before that.

## How it works

```mermaid
flowchart LR
  you(["You: a ticket"]) --> know["Know<br/>how it works today"]
  know --> clear["Clear<br/>what has two meanings,<br/>checked by a second reader"]
  clear --> shape["Shape<br/>you approve the design<br/>and the promises"]
  shape --> build["Build<br/>a tester writes the promises as tests,<br/>workers make them pass"]
  build --> review["Review<br/>sentence by sentence,<br/>by a new agent"]
  review --> broken["Break it on purpose<br/>a test must catch each fault,<br/>a later change and the real app are tried"]
  broken --> text["Text<br/>for the pull request"]
  text --> ready(["READY"])
  shape -. "hard to undo" .-> rfc["RFC<br/>engineers defend and attack<br/>the options, you decide"]
  rfc -.-> shape
  review -. "a repair is a new commit" .-> build
```

[`flow.py`](scripts/flow.py) holds these steps. The evidence stays in `.shaztack/` in your repo, which git ignores, so the work goes on after a crash.

| You give | You get |
|---|---|
| A ticket | A design to approve, then a reviewed branch and the text of the pull request |
| Something with more than one reason to change | A plan to approve, then one pull request for each reason |
| A bug | A proven cause, and a repair |
| A screen to build or fix, with `/shaztack:frontend` | The change, looked at in a real browser on several screen sizes |
| An idea or a PRD | Research, a technical design and a plan, then its tasks one after the other |
| A big decision, with `/shaztack:rfc` | One page with the options, their price and what is still disputed |
| An alert or a support ticket | The cause with its evidence, in the chat. A report file if you ask |

## Try it

You need Claude Code, `git` and `python3` 3.9 or newer. In Claude Code:

```text
/plugin marketplace add reyshazni/shaztack
/plugin install shaztack@shaztack
/shaztack:go <your ticket>
```

## Change shaztack

```text
skills/        what the agents read
agents/        the workers, each with one job
scripts/       what the agents run: flow.py, faults.py, promises.py, prove.sh, kb.sh
  steps/       one file for each step: what it needs, and the rules that it prints
  notes/       reads the files of a task
  source/      reads git and the code
tests/         the same folders again, and texts/ for the links and names in the skills
benchmark/     compares plain Claude Code, rpi and shaztack
```

`make check` runs the linter and all tests in about a minute. It needs [uv](https://docs.astral.sh/uv/). `python3 tests/run.py <word>` runs only some tests.

## Good to know

- **You decide.** It stops before a new design and before anything that is hard to undo. It does not push, open a pull request or change infrastructure on its own.
- **It is slow on purpose.** In our first benchmark it took about four times as long as plain Claude Code and cost over three times as much. The code was much less complex, and it passed about as many hidden tests. That was one problem, and we also tuned on it, so it is no proof yet.
- **It uses your knowledge base.** If your repo is in a folder that [keel-kb](https://github.com/reyshazni/keel-kb) set up, it finds the notes by itself. Without one, it works the same.
- **It reads like it runs.** Every rule is a short markdown file in [`skills/`](skills). There are no other docs.

## Status

In work. Rules and names can change on any day.

It stands on [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan and the [skills of HumanLayer](https://github.com/humanlayer/skills). [SOURCES.md](SOURCES.md) says what comes from where, and what we changed. To work on it, run `python3 -m unittest discover tests -p '*_test.py'`.
