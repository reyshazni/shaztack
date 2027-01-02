---
name: rfc
description: "Settles one big technical decision. Engineers with researched knowledge first understand the same problem, then each defends an option, attacks the others with proof, and the user decides from one page. Use for /shaztack:rfc, 'RFC war', 'compare the options properly', or a one-way door with two or more real options. Not for a two-way door."
---

# RFC

The user decides from one page. You prepare, pass on and report. You never write, defend or attack an option.

## Does it deserve an RFC?

Yes if all four are true, or if the user asks for it. Otherwise use `architect`, and write the line `No RFC: <why>` in `design.md`.

1. It is a one-way door, as `clarify` defines it.
2. Two real options can meet the must-haves, and no single run settles the choice.
3. The next slice depends on it.
4. A user can answer. Without one, nobody can confirm the problem or decide.

Work in `.shaztack/<task>/rfc/`. Subagents do not see the chat, so each prompt gives the absolute path of this folder and of the repo, and forbids changes in the repo. Experiments run in a copy outside it. Make a task for each part, with the current step in its title.

## Part 1: get ready

Nobody writes an option in this part.

**1. Pack.** Trace the code and ask `kb`. Then write `pack.md`, without an option and without a favorite, also not the favorite of the user:

- `## Problem`: what hurts, who has it, why now, what happens if nothing is built
- `## Today`: how it works, each fact with a code line or a command and its output
- `## Must-haves`: each with a check that passes or fails
- `## Criteria`: three to five, the most important first, no points
- `## Fixed`: what is decided already and by whom, and what is out of scope
- `## Words`: each word that two people can read in two ways, with its one meaning here
- `## Scenarios`: three to five real cases, with one failure, one misuse and one later change
- `## Open facts`: each with who or what can answer it

If you or the user prefer an option, write it only in `progress.md`. Do not tell an agent.

**2. Engineers.** Ask what can go wrong with this decision, and choose the three who would see it. Their profiles are in `${CLAUDE_PLUGIN_ROOT}/skills/arena/engineers/` and in `.shaztack/engineers/`. A title without a profile is not an engineer. If a profile is missing, a worker builds it first, as [how-to-build](../arena/engineers/how-to-build.md) says.

**3. Ready check.** Spawn the three as `general-purpose` agents in one message, two on `opus` and one on `sonnet`. Keep their IDs for the whole RFC.

> Read your profile <path>. Its concerns, questions and ways to check are yours. Then read <pack.md> and the parts of the repo that your profile makes you look at. Do not suggest an option. Write <ready-n.md>: the problem in your own words, 3 sentences. The must-have that is hardest to meet. What you check first. Then each question or error in the pack that would change your work, with what depends on the answer. "No questions" is valid only if you say what you checked.

**4. Answers.** Answer from the code, the KB or a run. Send the rest to the user in one message, as `clarify` says. Put each answer in the pack and send all three the changed parts. Repeat until this is true:

- The three describe the same problem.
- No open question can change a must-have or remove an option.
- Each other open fact has a written assumption.

**5. Confirm.** Show the user the problem, the must-haves and the order of the criteria. After a yes, add the line `Confirmed: "<words of the user>"` to the pack. It is now frozen.

A question that comes up later goes only to you, and all three get the same answer. If the answer changes the pack, stop and go back to step 4.

## Part 2: the options fight

**6. Propose.** Continue the three with `SendMessage`. If that fails, spawn them again with their profile and files.

> Write <option-n.md>: the option that you would defend, 500 words at most, with exactly these headings. Do not read the other options. Each claim has a code line, a command with its output, or a link that you opened. Without that, write "not checked".
> `## Calls` two real ones and one that fails. `## Shape` a small diagram, one owner for each state. `## Scenarios` what happens in each one of the pack. `## Work` what changes here, elsewhere, and who gets more work. `## Downsides` two or more, the worst first. `## Way back` how to undo it, and what stays. `## Wrong if` the fact that would make this the wrong choice.

Options with the same calls, owners of state and running parts are one option. The engineer whose option is dropped defends the strongest different one. If all three agreed, the page says that nobody chose the other option by themselves.

**7. Attack.** One round.

> Read all options. Attack each one, your own too, 1 to 3 times. Write <attack-n.md>, one line each: id, option, what breaks, proof. No proof, no attack. Leave out style. "Nothing found" is valid if you say where you looked. Do not agree to be polite.

**8. Check.** One new agent on `opus` gets the pack, the options and the claims that decide, without names and without who leads:

> Try to prove each claim wrong. Run it in a copy, or read the code or the official docs. Write <checks.md>: id, claim, TRUE, FALSE or OPEN, proof. Without proof it is OPEN, with the check that would settle it.

**9. Answer.**

> Read the attacks and the checks. For each attack on your option: fixed (how, and what it costs), accepted (now a downside) or wrong (proof). Update your option. Then write <final-n.md>: the option that you back now, what you still object to, and the check that changed your mind. Without such a check, keep your position.

A fix that the choice depends on goes to the checker once. Then the round ends, also without agreement.

## Part 3: the user decides

**10. Recommend.** Continue the checker. It drops each option that fails a must-have, then goes down the criteria until there is a real difference. The number of engineers behind an option is not a reason. Only arguments from the round count.

**11. Page.** Write `brief.md`, 700 words at most. Each engineer corrects the text about their option. Draw the options with `diagram`, all with the same detail. The words in a diagram do not count for the limit. Then show the full page in the chat, as normal Markdown. The code block here only marks the template, so leave it out:

```markdown
# Decide: <question>
**Recommended: <option>**, because <reason with proof>. **Its price:** <worst downside>.
**It is wrong if:** <fact>, <checked, or how to check it>.

## Options            one column each, the same rows: how it works, each must-have, each criterion,
                      worst failure, extra work and for whom, way back. No empty cell.
                      One line: what happens if nothing is built.
## Who took part      background, model, chose first, backs now, still objects. They are AI agents, so no names.
## What they fought about   the point, and what settled it, or open
## Not proven         what the choice depends on and nobody checked
## Your answer        what each of the three answers starts
```

**12. Answer of the user.** Silence, or an answer to another question, is not a yes.

- **Yes:** put the option into `design.md` with the words of the user. Write the decision, the rejected options and the downsides as an ADR in the repo, without links to `.shaztack/`.
- **Yes, if:** the condition becomes a check in `design.md`. If it changes the shape, it goes through steps 7 to 9 first.
- **Not yet:** build nothing that depends on it. Get what is missing, and repeat only the steps that depend on it.
