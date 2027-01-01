# The page that the user approves

The headings are fixed, so that the user finds the same thing in the same place each time. The answers are free: any pattern, any number of files, any drawing, table or code under a heading. Think and compare first, and fill this in last. Never pick a shape because it fits the page.

Write it in `.shaztack/<task>/design.md`:

```markdown
# <what the user or the caller gets>

## Input and output
<two or three real examples with values, one of them a failure. For a change: today and after>
## Files
<each file that is new or changes, tests too, grouped by the reason to change. More than one reason: why not one pull request for each>
## Main functions
<name, input, output, and which rule or state it owns>
## Who uses whom
<a small drawing or a list, one way only>
## Libraries
<the problem, the library and why, or what was searched>
## Slices
<in order, each with its proof>
## Not chosen
<the other shape, and why it lost>
## Does not fit here
<what matters and has no place above, or "nothing">
```

- Write each part for a person who decides in two minutes: real names, short, no reasons that repeat.
- If stored data changes, in any store, add `## Data` with a drawing, as the `data-design` skill says. It comes right after the input and output. In a new project, show it and ask about it before you work out the rest.
- For a user interface, add `## Look` as the `frontend` skill says. It becomes the last part of the page.
- If a part makes no sense for this work, write `Not needed: <why>` under its heading. Never invent something to fill it.
- Below it, for you and the script: `## Later changes`, and the lines `Check:`, `Lint:`, `Door:`, `Data:`, and in a new project `PRD:`.

When all of it is there, `flow.py` prints the page with its version. On top it puts from `trace.md` how it works today, why it is so, who else uses it with the proof that the change is safe, and what is not known. Do not write those again in the design. Show the user this page as it is, and end with the one question that they must decide. A summary or a link is not enough, because then they approve something that they did not see. After their answer, add `Approved: "<words of the user>"` and `Page: <version>`.

A change of the page during the build needs a new yes. A detail that does not change it goes under `## Changes in the build`, with who accepted it.
