---
name: less-comments
description: "Removes comments that say what the code does, and keeps the few that say why. Works on the current diff, on named files, or on a whole repo. Use for /shaztack:less-comments, 'too many comments', 'clean the comments', and before each pull request."
---

# Less comments

Code says what it does. A comment may only say why, when nobody can see the reason in the code. Everything else goes, because it gets old without anybody noticing.

## What stays

One line, at most 120 characters, that answers "why is it like this?" and would save the next reader from a wrong change:

| Stays | Example |
|---|---|
| A reason that the code cannot show | `Two tries only, because the third one locks the account.` |
| A rule that something outside forces | `The controller reads only the status code.` |
| A danger that looks harmless | `Order matters: revoke first, or the old token still works.` |
| A link to a decision or an issue, with its point | `ADR-007: one auth call for each Ingress.` |

These stay too, in the form that their reader needs: a license, instructions for a tool such as `//go:build` or `# noqa` with a reason, and docs for a public interface that the repo or its linter requires.

## What goes

- What a function returns, what an empty value means, what a parameter is. Say it in the code: `(member Change, others RemovedAccess, err error)` with names, a type, or two functions.
- The same comment in several places. The code under it belongs in one function with one comment.
- What the next line does, what a name already says, headings and separators, old code, history that git has.
- A reason that is not true any more, or that nobody can confirm.
- "Do not change", "important", "for now" without the reason. Find the reason with `why`. If there is none, it goes.

## Do it

A new agent that did not write the code does this. It gets the scope: the diff of the branch if nobody names another one. For a whole repo, go folder by folder, with one commit for each.

1. Cover each comment and read the code. Write down the mistake that the next reader would make now: "They swap the two calls, and the old token still works." If you find none, the comment goes. "They would not know what it returns" is no mistake but a bad name.
2. Before you keep one, try to make it needless: a better name, a type, or a test that fails when somebody breaks the rule. Do this only if it is small and inside the scope. Otherwise keep the comment.
3. **Never lose a real reason.** Shorten it to its point. If it needs more than one line, it is a decision: write an ADR and leave the link. If you are not sure that a security, data or money reason is old, keep it and list it for the user.
4. Check a claim about an outside tool in its docs or its code. Correct it if it is wrong.
5. Apart from the small changes of step 2, change only comments. Prove it: without comments, the code differs before and after only by them, and the check command passes.

In a task of `go`, write one line for each new comment that stays into `.shaztack/<task>/stays.md`: `Stays: "<its words>": <the mistake>`. `flow.py` compares them with the diff, so one sentence for all of them does not count.

Report how many comments went, each one that stayed with its reason, each reason that moved and where, and what the user must decide.
