# Opening a PR

Adapted from pstack. The end of each playbook that changes code.

1. **Clean.** A new agent that did not write the code does this on the diff of the branch: `deslop` for the code, `less-comments` for the comments, each one run and not only named. Behavior stays the same. The cleaning is its own commit. Prove it again, and revert it if a check fails. Write what it removed under `## Cleaning` in `.shaztack/<task>/review.md`.
2. **Try it** in the running app, as in [Try it](try-it.md): the changed feature, and each one that the change can break.
3. **Review.** Run `thermo-nuclear-code-quality-review`, only on this diff. For a one-way door also run `interrogate`. If the diff touches access, secrets, input from outside, or personal data, a new agent with [this profile](../../arena/engineers/security.md) attacks it, and its findings count like the others. A finding counts with a command and its output, with a line and an input that goes wrong, or with a later change and the places that must change together for it. Write each one under `## Findings` as `Finding: <what>`, and below it how it ended: `Fixed: <commit>`, or `Refused: <why the repair costs more than the later change that it helps>`. Open is no end. Two places that decide the same thing are never refused: merge them, or add a test that fails when they disagree. Ask these questions too:
   - Read the request sentence by sentence, not the design. Which sentence has no test that proves it? Write one row for each sentence under `## Request sentence by sentence`: its words, quoted, and the test that stays and proves it, or why a run by hand is enough. Open the test: would it fail if the sentence were false? Never put several rules in one row, because a missing one hides there.
   - Which input does the code refuse, although no words demand it? List each value, spelling and form that the request shows, also in its examples, comments and defaults. Try each one in the other places where it can stand. Write one row for each try under `## Refused input`: the input, the place, the result, and the words that demand a refusal. A refusal without such words is a bug.
   - Who else reaches the changed place, and does it still work there? Compare the diff with `## Who else uses it` and `Safe because:` in `trace.md`. A changed place that is not there gets the same questions now.
   - Is there now a second place that decides the same thing?
   - Does the diff store, copy or delete something, in any store, that the design does not show under `## Data`? That is a finding, and the design comes first.
   - Which new tests are left that failed in no log of the [faults](break.md)? Write under `## Tests` each one that you removed or merged, and each one that stays with the words of the request that it explains.
   - Did an existing test lose an assertion?
4. **Prove** the last commit: `sh "<scripts>/prove.sh" <commit> '<check command>'`. Skip this if the same commit already passed the same check. A repair after the review is a new commit, so the reviewer looks at it too. Then write its full hash as `Commit: <hash>` in `review.md`.
5. **Write the text** to `.shaztack/<task>/pr.md`, and run `unslop` on it. Open [the template and its rules](pull-request.md) first, and follow them.
6. Check that nothing from a knowledge base is in the diff or in the text without the yes of the user.
7. Show the text to the user. Push and open the pull request only when they ask.
