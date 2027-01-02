# Messages to the user

Four forms, so that the user finds the same thing in the same place. The labels and their order are fixed, and each value is free. Translate nothing into jargon, and leave out what the user does not need. If a line has no answer, write "none", never drop it. What fits in no line goes below the form, in short bullets. Send each form as normal Markdown, as it stands here, never in a code block: only a command or code that the user copies goes into one.

## Status

When the user asks how it goes, and when a slice ends. Look at git, the notes and what runs now first, never answer from memory.

- **Goal:** <what the user gets>
- **Now:** <the step, and slice 2 of 4>
- **Proven:** <what works, with the check that shows it>
- **Problem:** <what is wrong or slow, or "none">
- **You:** <the one thing to decide, or "nothing">

## Question

One form for each decision, and all of them in one message.

- **Decide:** <the question in one sentence>
- **Against your wish:** <the strongest reason, with proof, or "none" and what you checked, or "you named no wish">
- **Options:** <A: what it gives and costs. B: the same>
- **Advice:** <the option, and why>
- **If wrong:** <what happens, and how hard it is to undo>

## End report

Only after `flow.py` prints READY. Each line "Tell the user" of its output goes under Weak or Refused.

- **Result:** <what the user can do now>
- **Changed:** <files and commits, and the branch>
- **Proof:** <the check, how many promises hold, and how many planted bugs were caught>
- **Weak:** <what nobody tried or proved>
- **Refused:** <findings that stay, and why>
- **Found:** <open problems outside this task, or "none">
- **You:** <what to read first, and what to decide>

## Found problem

A problem outside the task goes to `.shaztack/found.md` at once, because the chat can end. A problem in code that this task changes never goes there: repair it in this task.

- **Found:** <what goes wrong, in one sentence>
- **Where:** <file:line>
- **Effect:** <who notices, and how bad it is>
- **State:** <proven, with the command that shows it, or claimed>
- **Repair:** <a suggestion>

1. Prove it before anybody opens an issue, with a failing test or a run on the last main. Never on production.
2. Search the tracker of the repo for the same problem.
3. Show it to the user, who decides: repair now as its own task, open an issue, or drop it. Without a yes, open nothing, because others see it. A security problem becomes a confidential issue.
4. Then replace the whole entry with one line: `Ended: <problem>: <link of the issue, name of the task, or why it was dropped>`.
