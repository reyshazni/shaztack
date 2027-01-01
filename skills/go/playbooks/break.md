# Break it on purpose

A test that cannot fail proves nothing, and a forecast that nobody tried is a guess. It comes after the review and its repairs, because each later repair costs a new round. A new agent that did not build this does both parts on the last commit, in its own worktree. It gets the full request, the diff and the path of the design. A bug needs only the first part. For `small`, do only the first part, yourself.

## Faults

1. List the rules of the request that the changed lines carry. Put first where a wrong result looks right: an old, swapped, lost or default value, a wrong order, a limit that is off by one. Refused input comes last.
2. Break one rule for each fault, in the changed code or in what uses it. `flow.py` says how many, about one for each 100 new lines. More than 20 are refused: choose the ones that matter, because each one is written, run and read. For a bug, one fault is the old code: undo the repair, and the new test must fail. If the code already does the wrong thing, you found a bug, not a fault.
3. Save each one as `.shaztack/<task>/faults/<name>.patch`. Above the output of `git diff` stand `Rule: "<words of the request>"` and `Test: <name of the test that must fail, as the test run prints it>`. It breaks the product, never a test, and it still compiles.
4. Run `python3 "<scripts>/faults.py" <task> <commit> '<test command>'`. It tries each fault in a clean copy and keeps the record. Each fault runs the whole command, so give it only the new tests and the ones that the faults name, never the whole suite. The script refuses a plan of more than 10 minutes. Add `--slow` only if the command cannot be narrower, and tell the user the time first. The output must name only the tests that fail, such as `pytest -q`.
5. A missed fault means a test that is too weak. Change a value in an existing case first, so that the wrong result differs from the right one and from the default. Add a case only if none can show it. Never delete a missed fault to pass. If no user could see the difference, replace it.
6. Read the logs. A new test that failed under no fault, or only next to another one that shows the same, is removed or merged into a table. It stays only if it explains a rule of the request: the review then quotes the rule next to its name, and `flow.py` lists the ones without a rule. Write under `## Tests` in `review.md` each one that you removed or merged, and each one that stays with the words of the request that it explains. Before you remove a test, think of one fault that only it would catch. If there is one, add the fault and keep the test. Then run the command again: all caught with fewer lines is the goal.

If the project has a mutation tool, run it on the changed files to find more faults. Do not add one.

A change that no test can run, such as Terraform, text or a manifest, gets no invented tests. Program code always gets a fault, also in a project that had no tests. Compare the plan or the diff with the request, and write `No faults: <why, and what proves it instead>` in `.shaztack/<task>/faults.md`. The user sees this line.

## Trial of a later change

1. Take the later change of the design that adds one more of a kind, such as one more option, type, rule or environment. Give the new one the behavior of one that exists, under a new name: a twin.
2. Change only the files that the design names for it under `## Later changes`. `flow.py` compares them, without the tests. Then run the existing cases of the original with the name of the twin, above all where it meets other features. Where the result differs, other code knows the name of the original.
3. Each such place is a finding, and a wrong result without an error is the worst one. Repair the product: one owner answers the question, and the others ask it. If two places must stay, one test fails when they disagree. If a place must stay, write `Also touched: <file>: <why, and what fails if it is forgotten>` in the design, and the user sees it. Never add a file to the forecast only to pass.
4. Save the twin with its cases as `.shaztack/<task>/trial.patch`, with `git add -A && git diff --cached --binary`. It never goes into the product. If nothing in this work comes in kinds, write `No twin: <why>` in the design, and the user sees it. `flow.py` prints the command that proves it on the last commit.

## After a repair

1. Collect the repairs of both parts and of [Try it](try-it.md) in one commit, so that this happens once.
2. Prove the commit. The reviewer reads only the diff since the commit that `review.md` names, and then writes the new one there.
3. Run the same two commands again. `faults.py` keeps what was caught before, and tries again only the faults whose files changed, or where a test next to their test changed. Write no new faults, except one for a rule that the repair added.
4. Try again in the app only what the repair touches.
