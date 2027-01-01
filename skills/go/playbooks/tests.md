# Tests

A failing test proves that a change did something. It does not prove that the test is right, when one agent writes the test, the code and the verdict. So three do it:

| Who | Does | May not |
|---|---|---|
| The user | Approves the promises on the page, before the code | |
| The `tester` | Turns the promises into tests, and sees them fail on the old code | See or write the new code |
| The `worker` | Makes them pass, and deletes its own helper tests | Change them |

## Promises

Each row of the table on the page is what a user, a caller or an operator can see: the input, what happens today, what happens after, and the words of the request.

- Take the results from the request, never from a run of the new code. If the request does not say it, ask.
- Put first where a wrong result looks right: an old, swapped or default value, a wrong order, a limit that is off by one. At least one row refuses something, and one good input stands next to it.
- "Today" and "After" are the same when something must stay. A refactoring has only such rows.
- Usually 3 to 12 rows. More is a sign of two tasks, or of logic with many cases, such as a parser or a permission rule. Then one row names the table or the data file with the cases.
- A bug is one row, with the input that failed.
- Ask for each row: which mistake does only this row show? No answer, no row.

## Where they run

- At the public entry: the route, the command, the queue, the configuration. Use as few entries as possible, the best is one. A function inside is an entry only if the page names it.
- One runner for the table, each case a row of data: name, input, result. Use the format that the project has. A stranger must be able to add a case without knowing the code.
- Outside the code that it tests, such as `package x_test` in Go, so that a move inside changes no test and old tests run on new code. The file uses no helper of the tests inside.
- With the real database if the repo can start one. A fake stands only for what belongs to others, and answers as the real one does.
- A promise about a race, a lock or a transaction needs the real store.

What only helps to build is scratch and never in the commit. No test for what a type, a library or a mock guarantees.

## When a test is missing later

The review, a planted bug or the trial finds a mistake that no row shows. First make an existing row sharper: change a value, so that the wrong result differs. Only if no row can show it, propose one new row, and the user sees the changed page.

## An old project with too many tests

1. Stop the growth: new tests only for promises. Touch an area only when work goes there.
2. Merge before you delete: tests of the same shape become rows of one table. The protection stays.
3. Delete without a replacement only a test without a real check, a test that checks the calls of own mocks, and a test of dead code.
4. Delete a repeated test only if a row at the entry checks the same input and the same result. Planted bugs or coverage alone are no reason: a set that catches all known bugs can miss many new ones.
5. Keep what protects access, money, stored data, races, and each bug that happened.
6. Changes of tests and changes of the product are two pull requests. There is no target number.

Stop when a move inside the package changes no test.
