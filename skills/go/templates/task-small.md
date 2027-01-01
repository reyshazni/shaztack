# Task, small

For one clear place that is easy to undo. There is no page, and the user gets the result with its proof. Two short files in `.shaztack/<task>/` are enough:

```markdown
# trace.md
## Path today
<from the trigger to the result, with file:line>
## Owner
<who decides the rule>
## Run
<the path run once, and its output>
## Who else uses it
<each user of this place>
Safe because: <the one fact that this change depends on>
Proven: <the command and its result>
## Forecast
<the files>
```

```markdown
# unclear.md
None: <why nothing has two meanings>
```

If it is a bug, one planted fault is the old code: undo the repair, and the test must fail.

If it needs more than this, it is no small task. Say so and change the kind.
