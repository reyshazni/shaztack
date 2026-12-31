# shaztack

Skills for Claude Code that take an idea, a ticket or an alert to a checked result, and keep the code easy to change. You talk with one agent. It gives the work to others and shows you the progress.

It joins the best of [pstack](https://github.com/cursor/plugins/tree/main/pstack) and [HumanLayer](https://github.com/humanlayer/skills), and connects to [keel-kb](https://github.com/reyshazni/keel-kb) for what your team knows. [Where each part comes from](SOURCES.md).

Status: in work, not ready for others.

## Use it

It needs Claude Code, `git` and `python3` 3.9 or newer.

```sh
git clone https://github.com/reyshazni/shaztack
claude --plugin-dir ./shaztack
```

```text
/shaztack:go <an idea, ticket, PRD, bug, alert or question>
```

| You give | You get |
|---|---|
| One sentence or a PRD | Research, a PRD, a technical design, and then the build |
| A ticket | The shape to approve, then a reviewed branch and the text of the pull request |
| A bug | A proven cause, and a repair |
| A big technical decision, with `/shaztack:rfc` | One page with the options, their price and what engineers still dispute. You decide |
| An alert or a support ticket | A report with the cause and its evidence |

It stops for you at decisions that are hard to undo, and before it builds a new shape. It does not push, open a pull request or change infrastructure on its own.

## Connect a knowledge base

Optional. If your repo is in a folder that `keel workspace` set up, shaztack finds the knowledge base by itself. Without one, it works the same.

To choose another one, or to turn it off for a repo:

```sh
git config shaztack.kb ~/path/to/my-kb
git config shaztack.kb none
```

## Work on it

```sh
python3 -m unittest discover tests -p '*_test.py'
python3 -m unittest discover benchmark
```
