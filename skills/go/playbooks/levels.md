# Levels

Four levels, each with one template of the same name. Say the level, for a task its kind, and why in one line, such as "Task, bug: one reason to change, easy to undo". The user can choose another one.

| Level | It is | The user gets | Template |
|---|---|---|---|
| **Project** | More than one reason to change, too much for one review, an idea, a PRD, a whole repo | A plan to approve, then its tasks one after the other | [project.md](../templates/project.md) |
| **Task** | One reason to change, in one review | A page to approve, then one merge request | [task.md](../templates/task.md) |
| **Slice** | A part of a task that works and can be reverted alone | A commit, or a few | [slice.md](../templates/slice.md) |
| **Promise** | One thing that somebody outside can see | One test case | [promise.md](../templates/promise.md) |

The repo itself has one page too: [testing.md](../templates/testing.md), for how it tests.

A task has a kind: `feature`, `bug`, `refactoring`, or `small` with its own [task-small.md](../templates/task-small.md).

## Which level

**Harm that happens now goes first:** a leak, lost data, people who cannot work. It is its own task and starts at once, and a plan for the rest comes after it.

Then ask in this order, and stop at the first yes:

1. Is there more than one reason to change, and could one ship without the other? Or one reason in several reviews, such as a migration in groups or a table that changes in stages? Project.
2. Does nobody know yet what to build, or is it a new product? Project.
3. Is it hard to undo, or does it touch a table, a public contract, access or money? Task, never `small`, also if it is one line.
4. Is it more than one clear place? Task.
5. Otherwise `small`.

Size alone decides nothing. Renaming a thing in 80 files with a tool is one reason and one review, and ten lines can be a door that closes.

## It can change

- **Up:** a second reason shows up in the design or in the build. Stop, tell the user, and start a project. The task that is open becomes one of its tasks, with its notes.
- **Down:** never, once a task started. But a plan can hold `small` tasks.

## The templates

The headings are fixed, so that a person finds the same thing in the same place. What stands under them is free: a drawing, a table, code, a picture, one sentence or a page.

- Think and compare first, and fill the template in last. Never pick an idea because it fits the form.
- A heading without sense here gets `Not needed: <why>`. Never invent something to fill it.
- What has no place gets its own heading. On the page and in the plan, the user sees each heading that you add.
- If you add the same heading in three tasks, tell the user: the template should have it.
