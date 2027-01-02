---
name: clarify
description: Questions the wish itself, finds what is unclear in a request, decides what may be decided, and asks the user the rest in one message, most harmful first. Use before a design, a PRD or a build, and when a ticket, PRD or RFC can be read in two ways.
---

# Clarify

Do not ask what the code, the knowledge base or a small run can answer.

## Against the wish

The user can be wrong, and wants to hear it. Before you agree, look for the strongest reason against the wish: a harm, a premise that is false, or a better way to the same goal.

- **Who:** you, before you agree. For each kind but `small` also the second reader, from the request alone.
- **When:** at once, as a question, before a design. Look again at a wish that comes later, yourself and without a second reader. Write it down here only if you object. Otherwise it goes under `## Changes in the build` in `design.md`.
- **How:** only with evidence and a better option. Say it once. Then the user decides, and you do it. Only new evidence makes a new objection.
- **Never invent one.** "No objection", with what you checked, is a full answer. "As you wanted" is never a reason for a choice.

Write the result in `.shaztack/<task>/unclear.md`, for each kind. Each objection gets its own answer, after the user said it:

```markdown
## Against the wish
Objection: <the reason, the proof, and a better option>
Answer: "<the words of the user>"
```

Without one, write `No objection: <what you checked>` under the same heading. The user sees this part first on the page or the plan. Work without notes, such as a question or an investigation, says it in the line "Against your wish" of the [question form](../go/playbooks/messages.md).

## Who decides

- **One-way door:** hard to undo, or wrong without anybody seeing it. Data, money, access, secrets, public contracts, outage, a wrong result that looks right. The user decides.
- **Two-way door:** easy to see and to undo. You decide, and say so in one line.

## What to ask

Sort what is open by the harm of a wrong answer:

| | A wrong answer changes | Do |
|---|---|---|
| P1 | Structure, stored data, a contract, security, money | Always ask |
| P2 | What the user or a caller sees | Ask if there is room |
| P3 | A detail that is easy to change | Decide, and write it down |

Ask in one message, P1 first, 10 at most, each one in the [question form](../go/playbooks/messages.md). The user can answer "ok" to all. Do not ask what the code, the knowledge base or a small run can answer. More than 10 P1 questions mean that the task is too large, so split it.

## Requirements with two meanings

Code and tests that agree on the wrong meaning look finished. Look for them on purpose: where a count starts, what an empty value means, what type a result has, what is inclusive, which of two rules wins. Two rules in different places can touch the same thing, so search the whole request for each one. Write for each: `Words:` every sentence that touches it, quoted whole. `Chosen:` your meaning. `Other:` the other one. `Example:` where they differ. `Breaks:` the sentence that is no longer true with your choice, or "nothing". If your choice breaks a sentence and the other one breaks none, take the other one. When the work extends something, read the earlier choices about it first: `.shaztack/*/unclear.md`, the ADRs and the code. A new sentence or example can prove an earlier choice wrong. Quote it next to the old words, and correct the choice and its code. Also ask what the new part shares with the old one, such as stored entries, names and limits. Ask about the ones that change a result. If nobody can answer:

- Every word counts. If your meaning stays the same without a word, you skipped that word.
- A limit on where an input applies also limits its checks.
- Refuse an input only if the words say so. When they are silent, accept it.
- An example in the request is a test. Run it as it is written.
- A spelling or a form that the request uses in one place is valid in each place where it can stand.

## Second reader

You wrote the choices, so you will not see what you missed. For each kind but `small`, give them to a new agent before the design. It gets the full request and the path of `unclear.md`, and nothing about your reasons:

> Read only the request first, and judge the wish before you open the choices. What is the strongest reason against it? Look for it in the code, in the docs or with a run. Give the reason, the evidence and a better option, or say that you found none and what you checked. Never invent one.
>
> Then open the choices. For each choice, search the whole request yourself for every sentence that touches the same thing, also in lists, examples and comments. Quote them whole. Is one of them false under the choice, although it says "Breaks: nothing"? Does the other meaning keep all of them true? Then name what the request says about one thing in two places and the list does not have. About the choices, report only what is wrong or missing, with the quotes.

Copy each objection of the second reader to `## Against the wish`, where the user sees it. One that you did not have goes to the user, as [above](#against-the-wish). Correct the choices. Then write a table under `## Second reader` in `unclear.md`: what it found, and what you changed. "Found nothing" is valid only if it names the sentences that it searched.
