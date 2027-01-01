# Try it in the app

Tests check parts. This checks what the user gets, and if something else broke. After the review and its repairs, on the last commit, at the same time as the [faults](break.md).

1. **Which features:** the one that changed, and each one that `## Who else uses it` in `trace.md` names. All features of the map for access, money, stored data, or a large refactoring.
2. **How:** follow `.claude/skills/verify/SKILL.md` of the project: launch, doctor, drive, evidence, cleanup. It holds the real commands and a map of the features. Without it, find the commands in the repo and do the same steps by hand. Never use production or an account of a customer.
3. **Do what the user does,** and then look at the result where they see it: the screen, the answer, the stored row. For a bug, do the steps that showed it. Save the evidence in `.shaztack/<task>/tried/`. Use the scripts of `verify`, and add a new one there if the next task needs it too, never only in `.shaztack/`. After a repair, try only what it touches.
4. **Compare old and new.** Start the program from before the task next to the new one. Give both the same configurations and requests: the examples of the docs, each documented setting, the promises, and what the users of this place really send. What the old one accepted and the new one refuses, or another result, is a finding, if no promise says so. Write into `review.md` `Compared: <what you gave them>: <each difference, or none>`, or `Not compared: <why>`.
5. Write under `## Tried in the app` in `review.md`, one line for each feature:
   - `Tried: <feature>: <what you did, what you saw, the evidence>`
   - `Not tried: <feature>: <why, and what shows it instead>`. The user sees this line.
6. If something is wrong, it is a finding. Repair it. If it must never come back, make a row sharper or propose one, as [Tests](tests.md) says.

A library, Terraform or a text has no app: one line `Not tried: <why>` with the test or the plan that shows it.

## Keep the manual true

- If a slice changes how a feature is reached or what it shows, the same commit changes its file in the map.
- If the project has an app and no `verify` skill, offer once to make it with `create-verification-skill`. Ask together with the other questions, never stop for it. In a new project it is a slice, as soon as there is something to start.
- If `verify` itself is wrong, repair the part that you used. If more is wrong, offer `maintain-verification-skill`, because it tries everything and costs more.
