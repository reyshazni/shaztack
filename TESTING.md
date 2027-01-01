# Testing

## Commands
| You want | Command | It needs |
|---|---|---|
| One test while you work | `python3 tests/run.py <word of its name or file>` | `git`, `python3` 3.9 or newer |
| All that must pass before a commit | `make check` | [uv](https://docs.astral.sh/uv/) too, for the linter |

## Where a test goes
| It shows | Type | File | Copy this case |
|---|---|---|---|
| What a step of `flow.py` asks for | integration | `tests/steps/` | `test_a_task_has_one_reason_to_change` |
| What a command does for the one who calls it | integration | `tests/commands/` | `test_what_counts_as_caught` |
| How a note or the code is read | integration | `tests/notes/`, `tests/source/` | `test_a_file_is_named_by_its_path_the_end_of_it_or_its_folder` |
| Links, names and templates in the texts | unit | `tests/texts/` | `test_each_link_goes_somewhere` |

Each test runs the real script in a repo that lives for that test. `FlowCase` in `tests/flow_case.py` makes a finished task, and the test takes one thing away.

## What stands in for others
| System | File | Compared with the real one by |
|---|---|---|
| The `keel` command | `tests/throwaway_repo.py` | Nothing yet |

## We do not
- Call a function of a step directly, if the output of `flow.py` can show it.
- Start `git` more often than needed. That is where the time goes.
