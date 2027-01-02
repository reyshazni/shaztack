# Tests

A failing test proves that a change did something. It does not prove that the test is right, when one agent writes the test, the code and the verdict. So three do it:

| Who | Does | May not |
|---|---|---|
| The user | Approves the promises on the page, before the code | |
| The `tester` | Turns the promises into tests, and sees them fail on the old code | See or write the new code |
| The `worker` | Makes them pass, and deletes its own helper tests | Change them |

Each row of the table on the page is one [promise](../templates/promise.md). The template says how to write one.

## One way in each project

`TESTING.md` at the top of the repo says how this project tests: the commands, where a test goes, which case to copy, and the one fake for each system of others. [The template](../templates/testing.md) shows the form.

- **Read it before you write a test.** Use the runner, the helper and the fake that it names. A new case is a new row in an existing place.
- **Never a second way,** also if it would be nicer: no other runner, no other library for tests, no own fake for a system that has one. `flow.py` refuses a new test file or fake that the page does not name.
- **If no way fits,** it is a decision of the user and not of the agent: `New way of testing: <what, and why no existing one works>` on the page, and a new row in `TESTING.md` in the same commit.
- **Without the page,** the task writes it first, from the best way that the project has today. If there are several, name them, advise one, and the user picks.
- **Try a new page.** A new agent reads only this page and writes three cases: one that works, one that is refused, and one that it picks. It may not read the runner. Correct what it had to guess, and write in `review.md`: `Tried: TESTING.md: <what it wrote, what it got wrong>`.
- **Keep the page true.** A task that moves or deletes what the page names changes the page in the same commit. A clearer sentence needs no decision of the user. A new place, or a rule that goes away, does.

## Which type

Three types, by what really runs. **Integration is the default.** Go through the questions from the top, and stop at the first yes. Each promise has one type, and no case stands at two levels.

| Question | Put it in | What runs |
|---|---|---|
| 1. Can a type, the compiler, a constraint of the database or the linter refuse it? | No test | |
| 2. Is it a rule with many cases and without a store or a network, such as a parser, a price or a permission? | **Unit**: one table at the function that owns the rule. The page names it | One package |
| 3. Can one running program show it? | **Integration**: one table at the route, the command or the queue | The real server with its real database. A fake only for what belongs to others |
| 4. Does it need several programs of ours, and would the business stop without it? | **End-to-end**: one test for each main path, at most about five in the whole project | Everything real |
| 5. Does somebody have to look and judge, or is it only for this change? | No test: [Try it](try-it.md) | The real app, by hand |

What people often put in the wrong place:

| It is about | It belongs to |
|---|---|
| A handler with a fake of our own store | Integration. The fake hides the errors of the store |
| A query, a mapper, a helper that one place uses | The integration row that needs it. Never its own test |
| Refused input | One table for each entry, with one row for each rule |
| A race, a lock, a transaction | Integration, as its own test and not as a row |
| A log line, a metric, an audit record | Only if somebody reads it, as one more column of the row that causes it |
| Load, security, a contract with others | The goal of a test, not one more type. It takes the lowest type that can show it |

## How they look

- One table with one small runner for each entry. A case is a row: name, input, result. If a case needs a loop, a condition or a field of its own, it is a normal test. Use the table of the language, no own format and no new library for it.
- Each case starts from the same data, and passes alone and in any order. Cases with their own project or account can run at the same time. Cases that share something, such as one list for the whole database, run one after the other, and before each one everything goes back to the start data, not only the table under test.
- A text that many rows expect, such as the answer for a refused role, has one name in one place. Then a new wording is one edit.
- Outside the code that it tests, such as `package x_test` in Go, so that a move inside changes no test and old tests run on new code. The file uses no helper of the tests inside.
- The server starts inside the test process, so that a debugger and the coverage work.
- The commands have the names that people of this language expect. In Go that is `make test` for the unit tests, `make test-integration`, and `make test-all` for both, with `PKG=` and `RUN=` for one package or one test. An existing project keeps its good names.
- A person, an agent and CI use the same commands. They work on a fresh clone, and start by themselves what they need. If something is missing they fail, and never skip. The check before a merge runs all.
- While you work, run only the test of your change. Run all once at the end, and print only what fails.
- Never retry until it is green, never put logic for tests only into the CI file, and never pipe the output so that the exit code gets lost.

What only helps to build is scratch and never in the commit.

## What stands in for something else

Take the first that works:

1. **The real thing,** if it is fast and gives the same answer each time. Our own code and our own database are always real.
2. **A fake,** a small version that works, at the edge where the system of others begins. One fake for each system, used by all tests.
3. **A fixed answer,** to force an error that the fake cannot make.
4. **A mock,** which checks the call, only if the call itself is the promise, such as "one email is sent".

A fake can become different from the real system, and then all tests are green and wrong. So each fake has a few cases that also run against the real one, by one command, such as `make test-real`. Run them when the fake changes and before a release. If nobody can reach the real one, say so under `Not tried:`.

A snapshot is for a result that a user receives, never for the inside. A changed one is read like code, and never accepted in bulk.

## How much is normal

`flow.py` prints at the end how large the tests are next to the product code. Large Go projects, measured by size in January 2027: Dex 0.5, Loki, Consul, SpiceDB and etcd 1.3, Prometheus 1.5, Kubernetes 1.8, OpenFGA 2.5. Above about 2, ask why: mostly one function for each case, and the same case at two levels. The number is a question and never a goal, because a goal is reached by deleting the wrong test.

## When a test is red: the test or the code?

Find out which one is wrong **before you change either**. The way to green is never the reason.

1. **Say what is right, without looking at the code or the test.** It stands in the request, the promise, the API document, an ADR, or in what the callers depend on. What the program prints today is no source.
2. **See it in the real program.** Send the same input by hand, and compare the result with step 1.
3. **Decide:**

| What you see | Wrong is | Do |
|---|---|---|
| The program gives the wrong result | The code | Repair the cause in the product. The test stays as it is |
| The program is right, the test expects something else | The test | Correct what it expects, with the source from step 1 |
| The request changes this behavior | Neither, the test is old | Change it, and name the promise |
| Red only sometimes, alone or in another order | Not known yet | Find the cause first. A race in the product is a bug, shared data in the test is not |
| No source says what is right | Not known | Ask the user, with both readings |

**Never go around it:** no looser check, no changed expected value without a source, no skip, no retry, no longer wait, no fake that hides the error, and no special case in the product for the input of the test.

**A test never calls a bug right.** If you find today's result wrong while you write a test, stop and show it to the user. The repair goes first, as its own small task. Only with the yes of the user a row expects the wrong result for now, and then `.shaztack/found.md` and the plan name the row and its repair.

If a line of an old test changes or goes, write the reason in `.shaztack/<task>/old-tests.md`, one line for all files with the same reason. The user sees each one:

```
Old test changed: <files, or a folder/>: test wrong: <the source that says what is right>
Old test changed: <files, or a folder/>: behavior changed: <the promise, or the words of the request>
Old test changed: <files, or a folder/>: moved: <where the same input and the same result are checked now>
```

## When a test is missing later

The review, a planted bug or the trial finds a mistake that no row shows. First make an existing row sharper: change a value, so that the wrong result differs. Only if no row can show it, propose one new row, and the user sees the changed page.

## An old project with too many tests

1. Stop the growth: new tests only for promises. Touch an area only when work goes there.
2. Merge before you delete: tests with the same flow, where only the data differs, become rows of one table. A case that needs its own flow stays a normal test. The protection stays.
3. Delete without a replacement only a test without a real check, a test that checks the calls of own mocks, and a test of dead code.
4. Delete a repeated test only if a row at the entry checks the same input and the same result. Planted bugs or coverage alone are no reason: a set that catches all known bugs can miss many new ones.
5. Show that the new tests protect at least as much as the old ones:
   - A separate agent plants bugs, and sees neither the old nor the new tests. Run the same ones on both, before you delete.
   - Compare the coverage of the product code before and after the deletion, and explain each line that lost its test.
   - Compare each old test with its row before it goes: the same input, and each thing that it checks. What has no row stays.
   - The score is the one from before anybody made a row sharper for a bug that they saw.
6. Keep what protects access, money, stored data, races, and each bug that happened.
7. Changes of tests and changes of the product are two pull requests. There is no target number.

Stop when a move inside the package changes no test.
