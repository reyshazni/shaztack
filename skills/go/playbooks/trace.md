# Trace

Nobody designs or edits before this is known. Write it to `.shaztack/<task>/trace.md`. The user sees the parts with a star on the page that they approve, so write those short, for a person.

Three new agents that only read do this at the same time. Give each one the full request and its skill, as printed below. For `small`, do 1, 2, 5 and 7 yourself.

1. **Ask the knowledge base**, if there is one, with the `kb` skill. Write under `## Known` the id and date of each note that you use and what it says, or the words that found nothing.
2. **How it works today**, with `how`. `## Path today` *: from the trigger to the result, with `file:line`. `## Owner`: who decides the rule. `## Run`: run the path once, and paste the output.
3. **Why it is so**, with `why`. `## Why it is so` *: the commit, pull request, ADR or ticket that made it like this, and what would come back if somebody undid it. If the record says nothing, write what you searched. A guess is marked as a guess.
4. **The example.** For a feature, name the most similar feature here, and judge it before anybody copies it: would you want ten more like it? If yes, follow it. If not, name a better example, or repair this one first in its own slice. In a new project, follow an established project and read its code.
5. **What it can break**, with `blast-radius`. The agent for this did not do step 2. `## Who else uses it` *: each user of each place that will change, with what they see. Look also where a search for the name finds nothing: stored data, an API that others read, a flag, a job, a dashboard. Below it these lines:
   - `Safe because:` the one fact that this change depends on
   - `Proven:` the command and its result, or `unproven: <why, and what will show it>`
   - `Other repos:` which ones you searched and what uses it there, or `not searched: <why>`
6. **`## Not known`** *: each open point that can change the design, and how it gets settled. Settle it now if a small run or a question can do it. Nobody knows everything, so "nothing" needs a reason.
7. **`## Forecast`**: the files that will change. If the project has an app and no `verify` skill, offer it as [Try it](try-it.md) says.

In a new project without code, 2 describes how people do the work today, and 3 and 5 can say `Not needed: no code yet`.

The orchestrator reads the code at the places that decide, and does not only pass on the reports. If two reports disagree, a run decides. If the new part does not fit, repair the structure first, in its own commit. Never add a flag to get around it.
