# Promise

One thing that a user, a caller or an operator can see. It is one row of the table under `## Input and output` in the [task](task.md), and becomes one test case, as [Tests](../playbooks/tests.md) says.

```markdown
| Promise | Input | Today | After | Words |
|---|---|---|---|---|
| unknown-project | `GET /projects/none` | 500 | 404, and the answer names the project | "an unknown project is not our mistake" |
```

- Take the results from the request, never from a run of the new code. If the request does not say it, ask.
- Put first where a wrong result looks right: an old, swapped or default value, a wrong order, a limit that is off by one. At least one row refuses something, and one good input stands next to it.
- "Today" and "After" are the same when something must stay. A refactoring has only such rows.
- Usually 3 to 12 rows. More is a sign of two tasks, or of logic with many cases, such as a parser or a permission rule. Then one row names the table or the data file with the cases.
- A bug is one row, with the input that failed.
- Ask for each row: which mistake does only this row show? No answer, no row.
- Its type is unit, integration or end-to-end, and stands in the line `Runner:` below the table. [Tests](../playbooks/tests.md) says which one. Integration is the default. The file is one that `TESTING.md` of the project names.
- The name is one word with dashes, because the test prints it when it fails.
- A cell is free: a value, a sentence, or a link to a file with the whole answer.
