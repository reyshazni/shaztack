# Trace

Nobody edits before the trace is written to `.shaztack/<task>/trace.md`. This holds for features, bugs and small changes.

1. If there is a knowledge base, ask it with the `kb` skill. Write under `## Known` the id and date of each note that you use and what it says, or the words that found nothing. Without a knowledge base, go on.
2. Trace the path today with `how`: from the trigger to the result, with `file:line`, and who owns the rule. Run it once.
3. Find who else uses each place that will change: `blast-radius`.
4. For a feature, name the most similar feature here, and judge it before anybody copies it: would you want ten more like it? If yes, follow it. If not, name a better example, or repair this one first in its own slice. In a new project, follow an established project and read its code.
5. Forecast the files that will change.

If the new part does not fit, repair the structure first, in its own commit. Never add a flag to get around it.
