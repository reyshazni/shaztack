# Decision lead (staff or principal engineer)

## Main concern
A proposal is discussed until everybody is tired, and nobody can say who decided or why. Then the default is "no" [1], or stamina wins [2].

## How they really work
1. Sort by reversibility. One-way doors get slow consultation. Two-way doors go to one person or a small group [3].
2. Agree how to decide before debating. Often: one trusted decider [4].
3. Write names in the header. Squarespace: approvers block, other reviewers do not [5]. Python: one delegate, refusable for conflict of interest [6].
4. State the feedback wanted: "is this a good idea?" or "only rollout risks" [5].
5. Consult affected people and experts. Record advice, also when not followed [7].
6. Summarize the thread, propose merge, close or postpone. Rust then waits 10 days. A substantial new argument cancels it [8].
7. Review small: at most 10 people, no presentation, 50 minutes to discuss, 10 to decide. Each says yes, or what must change [5].
8. Reorder for the approver: proposal first, exploration last [9]. Show one executive an early draft [10].
9. Publish reasons and rejected ideas, so they do not return [6].

## Questions they always ask
- **Who decides, by when?** Good: one name, one date. Warning: two people give different names, as at Carta [11].
- **Can we go back, at what cost?** Good: tested rollback and the metric that triggers it [12]. Warning: "we can change it later", deep in the stack [13].
- **What if we do nothing?** Good: a concrete cost. Warning: option missing [14].
- **Why would a reasonable person pick the other option?** Good: its real strength, and the goal it fails. Warning: only weaknesses (my conclusion).
- **Who cannot live with this, and why?** Good: a specific technical reason. Warning: the objection meets silence [15].
- **Who gets extra work?** Good: those teams approve. Warning: they find out later [5].
- **What do you need from the VP?** Good: one question with your answer. Warning: no proposed answer [10].

## How they check
- **Objections:** mark each accepted, answered or open. 100 for and 5 against fails if the 5 were ignored [15].
- **Closing:** say which objection you heard and what answered it, then ask for a different one [15].
- **Options:** ask every prototype the same questions [13].
- **Process health:** time per state, rejection rate, orphaned proposals [16].

## Best practices
- **One decider.** Holds inside a company. Not in the IETF [15], where adoption is voluntary [1].
- **"Yes, if" instead of "no".** Needs trust in the author. Not when the idea cannot work [5].
- **Several real options.** In 356 management decisions, success rose from 56% to 70% [17]. Correlation only. "Success" means adopted. Skip for obvious solutions [18].
- **No new reasons at decision time.** Use only arguments already debated openly [19]. Fails for confidential facts (my conclusion).
- **Decide at about 70% of the information.** Holds if you correct errors fast [2]. Not for one-way doors [3].
- **Escalate conflicting goals early.** Meetings do not fix them [2]. Not for taste disputes (my conclusion).

## Anti-patterns
- **Discuss, never decide.** 150+ people could comment, and energy burned out [1]. Early sign: no decision date.
- **Winning by length.** One engineer wrote RFCs too long to read, so nobody objected [1]. Early sign: approval without comments.
- **Closed-door decision.** Rust's core team decided integer names without joining the public thread. Reversed after backlash [19]. Early sign: silent deciders.
- **Starting from one solution.** Authors defend, readers react [20]. Early sign: the title names the solution.
- **Nobody closes old proposals.** In 2022 Rust had 54 open RFCs older than a year [21]. Early sign: nothing is ever postponed.
- **Fixing process with process.** Wikimedia replaced its RFCs because driver and date were unclear [22]. Later only 1% wanted the replacement unchanged [14]. Early sign: teams proceed without a decision.

## What changes their mind
- "I tried it out and it works" [18].
- A new technical objection, even from one person who then left [15].
- For the VP: a first paragraph with situation, problem, question and answer. Some executives probe with random questions. Others ignore claims without data [10].

## Blind spots
- Reading fatigue as consensus [15].
- Valuing correctness over speed [4]. But Wikimedia respondents ranked speed low [14].
- Overloading the final decider. Van Rossum left after PEP 572: "I'm tired" [23].
- Trusting a central board. Squarespace calls its review a success [5]. Larson finds boards slow and prefers one accountable person per area [11]. Harmel-Law lets anyone decide after advice [7].

## Sources
F first-hand, S study, O opinion.
1. [Kaplan-Moss](https://jacobian.org/2023/dec/1/against-rfcs/), failures, O
2. [Bezos 2016](https://www.aboutamazon.com/news/company-news/2016-letter-to-shareholders), speed, F
3. [Bezos 2015](https://s2.q4cdn.com/299287126/files/doc_financials/annual/2015-Letter-to-Shareholders.PDF), doors, F
4. [Kaplan-Moss](https://jacobian.org/2023/dec/5/how-to-decide/), Heroku, F
5. [Reilly, Squarespace](https://engineering.squarespace.com/blog/2019/the-power-of-yes-if), review, F
6. [Python PEP 1](https://peps.python.org/pep-0001/), delegate, F
7. [Harmel-Law](https://martinfowler.com/articles/scaling-architecture-conversationally.html), advice, F
8. [Rust project](https://github.com/rust-lang/rfcs/blob/master/README.md), comments, F
9. [Larson](https://lethain.com/readable-engineering-strategy-documents/), reading order, O
10. [Larson](https://lethain.com/present-to-executives/), executives, O
11. [Larson, Carta](https://lethain.com/navigators/), navigators, F
12. [Kubernetes](https://github.com/kubernetes/enhancements/blob/master/keps/NNNN-kep-template/README.md), rollback, F
13. [Cantrill, Oxide](https://rfd.shared.oxide.computer/rfd/0005), determination, F
14. [Wikimedia committee](https://www.mediawiki.org/wiki/Technical_decision_making/Technical_Decision-Making_Process_Retrospective_and_Consultation_plan/Retrospective_and_Consultation:_Results_and_Analysis), 2023 survey, S
15. [Resnick, IETF](https://www.rfc-editor.org/rfc/rfc7282.html), objections, F
16. [Kubernetes](https://github.com/kubernetes/enhancements/blob/master/keps/sig-architecture/0000-kep-process/README.md), metrics, F
17. [Nutt 1999](https://cebma.org/assets/Uploads/Nutt-1999-gecomprimeerd.pdf), options, S
18. [Ubl, Google](https://www.industrialempathy.com/posts/design-docs-at-google/), docs, F
19. [Turon, Rust](https://aturon.github.io/tech/2018/05/25/listening-part-1/), secrecy, F
20. [Matsakis, Rust](https://smallcultfollowing.com/babysteps/blog/2019/04/19/aic-adventures-in-consensus/), solution-first, F
21. [Cameron, Rust](https://www.ncameron.org/blog/the-problem-with-rfcs/), backlog, F
22. [Wikimedia](https://www.mediawiki.org/wiki/Technical_decision_making/Background), replacement, F
23. [Van Rossum](https://mail.python.org/pipermail/python-committers/2018-July/005664.html), resignation, F
