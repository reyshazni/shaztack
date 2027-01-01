# Testing page

How one project tests, for a person and for an agent. It is `TESTING.md` at the top of the repo, committed, and at most about 80 lines. `flow.py` reads it: a new test file or a new fake that it does not name is refused, and so is a name that does not exist.

```markdown
# Testing

## Commands
| You want | Command | It needs |
|---|---|---|
| One test while you work | <with a real example> | |
| All that must pass before a merge | <the same command as in CI> | <it starts by itself what it needs> |

## Where a test goes
| It shows | Type | File | Copy this case |
|---|---|---|---|
| <what a caller of the API sees> | integration | `<folder or file>` | <the name of a good one> |
| <a rule with many cases> | unit | `<folder or file>` | <the name of a good one> |

## One whole case
<a real case that somebody can copy as it is, with the command that runs only this one>

| Field | Meaning |
|---|---|
| <each part of the case> | <what to write, and when to leave it out> |

<what each case starts with: people, accounts, data, short names. What keeps it apart from the other cases. How to read a case that fails>

## What stands in for others
| System | File | Compared with the real one by |
|---|---|---|
| <name> | `<the one fake>` | <command> |

## We do not
<short: what somebody could try here, and what to do instead>
```

- It says what the project does, not what a book says. The [playbook](../playbooks/tests.md) has the reasons.
- Write a folder with a slash at the end. Each row is a place for many cases, so a new case needs no change here.
- In an old project write the one way that stays. A test that goes another way is old, and nobody copies it. Say so under "We do not".
- "One whole case" is for somebody who does not know the project and has no AI. A case that is clear without the table of its fields needs no table.
- Something planned has "does not exist yet" in its row. Everything else that the tables name exists.
- A new page is tried, as [Tests](../playbooks/tests.md) says.
- The project can add its own headings. A link in `README.md` or `CLAUDE.md` leads to the page.
