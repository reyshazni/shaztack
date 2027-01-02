# Task

The page that the user approves.

The headings are fixed, so that the user finds the same thing in the same place each time. The answers are free: any pattern, any number of files, any drawing, table or code under a heading. Think and compare first, and fill this in last. Never pick a shape because it fits the page.

Write it in `.shaztack/<task>/design.md`:

```markdown
# <what the user or the caller gets>

## Input and output
| Promise | Input | Today | After | Words |
|---|---|---|---|---|
| <one-word> | <route, command or setting, with real values> | <the result now, "nothing" if it is new> | <the result then> | "<of the request>" |

Runner: <unit, integration or end-to-end>: <the test file that holds these rows, and the one function that runs them. One line for each type>
## Files
<each file that is new or changes, tests too, grouped by the part>
Reason: <the one reason why they change. Two reasons are a project, or a line "Together: <why one cannot ship without the other>">
Rule: <one rule that this work changes or adds>
Places: <each file that holds or repeats it today, with commas, or "none yet">
First: <only with several places: the slice that gives it one owner, before the change>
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
- The table is the whole budget of tests, as [Tests](../playbooks/tests.md) says: no row, no test. A row is a promise to somebody outside, never a step inside. If nothing of this work can run in a test, such as Terraform or a text, write `No promises: <why, and what proves it instead>`.
- Search the code for the places of each rule, never answer from memory. Steps that each caller repeats in the same order are a rule too. If there are several, the structure comes first: slice 1 gathers them with the same behavior, and the change comes after it in one place. If that is too large, it is its own task and pull request, and this one waits. Why places stay apart is for the user to judge, so it stands on the page.
- If stored data changes, in any store, add `## Data` with a drawing, as the `data-design` skill says. It comes right after the input and output. In a new project, show it and ask about it before you work out the rest.
- For a user interface, add `## Look` as the `frontend` skill says. It becomes the last part of the page.
- Add your own heading if something important has no place. The script puts it on the page, after the fixed ones.
- If a part makes no sense for this work, write `Not needed: <why>` under its heading. Never invent something to fill it.
- Below it, for you and the script: `## Later changes`, and the lines `Check:`, `Lint:`, `Door:`, `Data:`, and in a new project `PRD:`.

When all of it is there, `flow.py` prints the page with its version. On top it puts from `unclear.md` what speaks against the wish, and from `trace.md` how it works today, why it is so, who else uses it with the proof that the change is safe, and what is not known. Do not write those again in the design. Show the user this page as it is, and end with the one question that they must decide. A summary or a link is not enough, because then they approve something that they did not see. After their answer, add `Approved: "<words of the user>"` and `Page: <version>`.

A change of the page during the build needs a new yes. A detail that does not change it goes under `## Changes in the build`, with who accepted it.
