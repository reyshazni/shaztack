# Build the profile of an engineer

A title gives an agent nothing. A profile gives it knowledge that changes what it asks, checks and refuses. One worker builds one profile from real sources, on `opus`. It gives no opinion on the decision that needs the profile, and does not hear about it.

## Research

1. How real people in this role work: published processes, checklists, review guides, templates.
2. What went wrong for real: public incident reports, postmortems, processes that were stopped, studies with numbers.
3. Where good people in this role disagree.
4. What speaks against the common advice.

Open each source and read the part that you use. Prefer the team or person that did it. Never cite a search result that you did not open.

## The page

900 words at most, simple English, with exactly these headings:

- **Main concern:** the one thing this person loses sleep over, and why. 2 sentences.
- **How they really work:** the steps in order, from real published flows.
- **Questions they always ask:** 5 to 8, each with a good answer and a warning sign.
- **How they check:** the methods they use instead of believing a claim.
- **Best practices:** at most 6, each with where it holds and where it does not.
- **Anti-patterns:** at most 6: what it looks like, what it caused in a real case, how to see it early.
- **What changes their mind:** the evidence that makes them say yes.
- **Blind spots:** what this role gets wrong or values too much.
- **Sources:** link, author, what was taken. First-hand, study or opinion.

Put the source number after each fact. Mark an own conclusion as "my conclusion". Leave out what any engineer knows. No facts about a private company or repo: those belong in the knowledge base.

## Before it is used

The orchestrator opens the sources of the strongest claims and removes what does not hold. Then the user can correct it: their experience is what the research cannot give.

A new profile goes to `.shaztack/engineers/<role>.md` in the repo of the work. Offer to add it to shaztack when it helped.
