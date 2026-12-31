---
name: diagram
description: "Draws one small text diagram that a person can judge faster than a page of text, and checks its lines with a script. Use before the user approves a shape, for the options of an RFC, when the user asks how something works, or says 'explain visually', 'show me' or 'I don't get it'. Not for a small change or the text of a pull request."
---

# Diagram

A diagram earns its place only if the reader decides faster with it. If two sentences say the same, write the two sentences.

## Before you draw

1. **The question.** Write the one question that the diagram answers. A second question is a second diagram.
2. **The facts.** Draw only what the code, a run or the user confirmed. Mark a guess with `?` and what does not exist yet with `[new]`.
3. **Where.** Decide where each step runs: a process, a pod, a cluster, another company. Those are the outer boxes. A flow without them shows how, but not where.
4. **The kind:**

| The thing has | Draw |
|---|---|
| Steps in order | A line of boxes with arrows |
| States and events | State machine: `[open] --paid--> [closed]` |
| Parents and children | Tree |
| Two sets that relate | Table |
| A request that crosses services | [System flow](flow.md) |

## Draw

- One main thing and at most six boxes. A system flow can have ten.
- At most 30 lines, 50 for a system flow. No line over 98 columns.
- Use the names of the code and of the user. One fact in each line.
- An arrow that leaves an outer box crosses a real border, such as the network. Say what goes over it.
- Put a note at the right of the line that it explains.
- One style of lines: `─ │ ┌ ┐ └ ┘ ├ ┤ ┬ ┴ ┼ ▶ ◀ ▲ ▼`. No emoji, because their width differs between terminals.
- **To compare options,** draw each one with the same boxes, the same size and the same detail. Only the difference may look different.
- **To show a change,** draw it once and mark what is new or gone.

## Check and show

1. Write it to a file outside the repo and run `python3 "${CLAUDE_PLUGIN_ROOT}/skills/diagram/check.py" <file>`. Repair each line that it names until it prints `OK`. It checks the lines, not the facts.
2. Cover the text around it. If the diagram does not answer the question alone, repair its labels.
3. Show it in a code block. If the tools `html_preview` and `html_render` exist, make a page with `sh "${CLAUDE_PLUGIN_ROOT}/skills/diagram/to_html.sh" <file>`, look at the preview, and render it instead.
4. Below it, say only what the diagram leaves out and what is not confirmed. If the user believes something that is not true, say that first, in one line.
