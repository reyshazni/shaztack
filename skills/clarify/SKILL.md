---
name: clarify
description: Finds what is unclear in a request, decides what may be decided, and asks the user the rest in one message, most harmful first. Use before a design, a PRD or a build, and when a ticket, PRD or RFC can be read in two ways.
---

# Clarify

Do not ask what the code, the knowledge base or a small run can answer.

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

> Read the request first, and only then the choices. For each choice, search the whole request yourself for every sentence that touches the same thing, also in lists, examples and comments. Quote them whole. Is one of them false under the choice, although it says "Breaks: nothing"? Does the other meaning keep all of them true? Then name what the request says about one thing in two places and the list does not have. Report only what is wrong or missing, with the quotes.

Correct the choices. Then write a table under `## Second reader` in `unclear.md`: what it found, and what you changed. "Found nothing" is valid only if it names the sentences that it searched.
