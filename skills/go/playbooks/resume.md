# Resume

Adapted from the pause and pickup playbooks of pstack.

## Continue

1. Read `.shaztack/*/progress.md`. If more than one task is open, ask which one.
2. Compare the notes with git: branch, last commits, worktrees, open changes. The notes are a claim and git is the fact. If they disagree, trust git and correct the notes.
3. Workers of an earlier session are dead, but a command that they started can still run and commit. For each old worktree, run `lsof -t +d <worktree>` and wait until it prints nothing, or stop what still runs there after a minute. Then read git again. Save open changes of their worktrees as a commit on their own branch. Do not trust it and do not delete it.
4. Run `python3 "<scripts>/flow.py" <task>`. It names the first step without evidence. Do not repeat finished work.
5. For a step that cannot be undone, look at what really happened before you go on. If you cannot see it, ask.
6. Build the task list again from the notes, tell the user in one line where you are, and go on from the last good commit.

## Pause, when the user asks

Finish or undo the current small step. Stop the workers. Commit nothing half done to the feature branch. Write the next step to `progress.md`, and tell the user what is on disk.
