# Opening a PR

Adapted from pstack. The end of each playbook that changes code.

1. **Clean.** A new agent that did not write the code does this on the diff of the branch: `deslop` for the code, `no-comments` for the comments. Behavior stays the same. The cleaning is its own commit. Prove it again, and revert it if a check fails. Write what it removed under `## Cleaning` in `.shaztack/<task>/review.md`.
2. **Review.** Run `thermo-nuclear-code-quality-review`, only on this diff. For a one-way door also run `interrogate`. A finding counts only with a command and its output, or with a line and an input that goes wrong. Write the result under `## Findings`. Ask these questions too:
   - Read the request sentence by sentence, not the design. Which sentence has no run that proves it? Write one row for each sentence under `## Request sentence by sentence`: its words, quoted, and the run that proves it. Never put several rules in one row, because a missing one hides there.
   - Which input does the code refuse, although no words demand it? List each value, spelling and form that the request shows, also in its examples, comments and defaults. Try each one in the other places where it can stand. Write one row for each try under `## Refused input`: the input, the place, the result, and the words that demand a refusal. A refusal without such words is a bug.
   - Who else reaches the changed place, and does it still work there?
   - Is there now a second place that decides the same thing?
   - Which file grew over 400 lines, tests included? `flow.py` names them. Write under `## Large files` the one reason why each one changes. If you need an "and", split it by reason, and never by size. In a file that was large before, split off the part that you touched, or tell the user why not.
   - Did an existing test lose an assertion?
3. **Prove** the last commit: `sh "<scripts>/prove.sh" <commit> '<check command>'`. Skip this if the same commit already passed the same check. A repair after the review is a new commit, so the reviewer looks at it too. Then write its full hash as `Commit: <hash>` in `review.md`.
4. **Write the text** to `.shaztack/<task>/pr.md`, and run `unslop` on it. Open [the template and its rules](pull-request.md) first, and follow them.
5. Check that nothing from a knowledge base is in the diff or in the text without the yes of the user.
6. Show the text to the user. Push and open the pull request only when they ask.
