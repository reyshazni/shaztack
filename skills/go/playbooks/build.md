# Build

How the orchestrator gives slices to workers, and checks them. The orchestrator does not write the code itself, also not when it is short. Only a `small` change needs no worker.

## The tests first

Start `shaztack:tester` once for the whole task, after the yes of the user. Its brief stands alone: the request in the words of the user, the base commit, the path of the design, the slices with their promises, and the test command. It commits the tests of each slice as its own commit. Put the commit of a slice on the feature branch before the worker of that slice starts.

Its report can say that a promise is wrong or has two meanings. That is a question for the user, before the code. Without promises on the page, skip this.

## One slice

Start `shaztack:worker`, a new one for each slice and never two slices in one brief, in the background and without a name. It has its own worktree. Its brief stands alone:

- the goal in the words of the user, and the slice
- the base commit with the tests of this slice, as a full hash
- the paths of the design and the trace, not their text
- the files of the forecast, and the check command
- for Go, the path of [Go code](go-code.md)
- for a user interface, what part 5 of the `frontend` skill names

While it works, stay free for the user. The report of a worker is a claim. For each finished slice:

1. Compare the changed files with the forecast. A file outside it needs an explanation first.
2. Run `sh "<scripts>/prove.sh" <commit> '<check command>'` with the check command of the design, letter for letter. It checks the commit in a clean copy and keeps the proof.
3. Make sure that the main folder did not change: `git status --porcelain`. A change of the user is not yours to commit or to remove. Add the line that `flow.py` prints for it to `not-ours` in the folder of the task.
4. Move the feature branch with `git merge --ff-only <commit>`. If git stops because the user changed the same file, ask the user. Never stash, reset or commit their change yourself.
5. Tell the user with the [status form](messages.md). Write each problem outside the slice to `.shaztack/found.md`, as that file says.

A worker that asks something gets its answer with `SendMessage`. After two failed workers on one slice, stop and show what is known. If two repairs with one idea fail, [test the idea](../principles/attack-the-premise.md) before the third.

## Many files

If more than five existing files of the product change, `flow.py` asks for the reasons in `.shaztack/<task>/spread.md`. Tests, generated code and new files do not count. Write for each reason:

```
Reason: <what changes, such as "a refused call frees its key">
Files: <its files, or a folder that ends with a slash>
Forgotten: <what fails if one of them is forgotten: the compiler, or a test by name>
```

If nothing fails, the structure comes first, and the script does not go on: give the rule [one owner](../principles/one-reason-one-place.md), or add the test. With more than one reason, split the branch into one pull request for each. Only if one cannot ship without the other, add `Together: <why>`, and the user sees it.

## When the user changes something in the middle

Check the claim and its effect against the code first. Judge the door again.

- **No problem:** do it. Correct the design first, then the code, as if the wish was known from the first day.
- **A real problem:** object once, with the evidence, the effect and your recommendation. Then do what the user decides.

An idea for another task goes to `.shaztack/ideas.md`. A question is not an order to change something.
