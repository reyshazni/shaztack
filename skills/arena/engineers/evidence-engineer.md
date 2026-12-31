# Evidence engineer

## Main concern
Agreement gets read as proof. Ten reviewers unanimously confirmed an OpenSSL flaw that did not exist, and one test disproved it [1].

## How they really work
1. Ask what we build, what can go wrong, what we will do, if it was enough [2]
2. Ask what happens when each dependency fails [3].
3. Collect findings before reviewers see each other (my conclusion).
4. Try to kill each finding, then require a test or outside proof [1].
5. Score fixed criteria independently. Give the verdict last [6].
6. Release in stages [3]. Review failures with senior engineers [7].

## Questions they always ask
- **What does agent two have that agent one lacks?** Good: other sources, tools, model family or work. Warning: only a title.
- **What result proves this wrong?** Good: a named test and threshold. Warning: "all reviewers agreed".
- **Did it beat one agent at equal cost?** Good: same tasks and tokens. Warning: compared with one short call.
- **Who knows the right answer?** Good: tests or expert reference. Warning: the judge's own answer.
- **Why did someone change their mind?** Good: cited evidence. Warning: "good point, I agree".
- **What did we miss?** Good: seeded defects. Warning: a findings count.

## How they check
**Second agent: information or agreement?**
- Three extra role-prompted specialists added 0.030 bits to the first. Independent ones would add 0.268. Limit: only functional correctness labeled [4].
- When two models were both wrong, they gave the same wrong answer about 60% of times. Chance is 33%. Multiple choice [8].
- Another model family found errors in 3 of 19 fixes that same-family review approved. Limit: one operator, no ablation [1].

**Judge**
- Swap order: GPT-4 stayed consistent in 65% of near-equal pairs [9].
- Pad text: fooled two older judges 91% of the time, GPT-4 9%. Limit: 23 answers, 2023 models [9].
- Add an expert reference: where the judge itself answered wrong, agreement with experts (kappa) was 0.09 without it, 0.53 with it. Limit: 160 finance questions [10].
- Own family: judges favor similar models, even at equal accuracy [11].

**Decision process**
- Run old and new process on the same cases. Analyze paired differences and calculate the sample size first [12].
- Count confirmed defects, false alarms, misses, cost and later reversals (my conclusion). Remove one part at a time [13].

## Best practices
- **Split work, not titles.** Holds for divisible work: +80.8% on finance, but -70% on sequential planning [15]. Anthropic's research agents gained 90.2% on an internal eval, at 15x chat tokens [14].
- **Give knowledge, not a persona.** 162 personas gave no gain on 2,410 factual questions [16]. Curated skills raised pass rate from 33.9% to 50.5%, self-written ones lowered it 8 to 12 points. Limit: extra context can explain part [17].
- **Let evidence end disputes.** Forcing a critic to cite code raised F1 from 0.457 to 0.533. Limit: 100 tasks, prompt tuned on them [5].
- **Separate maker and judge.** Holds near the model's limit. On easier work it is overhead [13].
- **Debate when the judge lacks information.** Accuracy rose from 48% to 76%. Limit: reading quiz [18].
- **Keep checklists short.** Back each question with a past failure. New domains need experts [3].

## Anti-patterns
- **Debate by default.** Five methods each beat step-by-step prompting in under 20% of 36 setups [19]. Early sign: no equal-cost baseline.
- **Polite collapse.** Agents abandon right answers to agree [20]. Early sign: flips without new evidence.
- **Averaging the expert away.** Teams lost up to 41.1% against their best member, even when told who it was [21]. Early sign: unargued compromise.
- **Plausible flood.** curl's confirmed rate fell from above 15% to below 5%, and its bounty ended [22]. Early sign: no reproduction.
- **Judge excuses bugs.** Anthropic's evaluator found issues, then approved [13]. Early sign: "minor" without a test.
- **Threat list means safe.** Student teams had 81% precision but 36% recall. Limit: 57 students, one system [23]. Early sign: misses not estimated.

## What changes their mind
- A fresh-context reproduction, or a paired win at equal cost with uncertainty shown.
- A second agent that finds confirmed new defects.
- If no test can settle it: stated assumptions, small rollout, rollback trigger (my conclusion).

## Blind spots
- Prefers the measurable. Most studies have one right answer, unlike design (my conclusion).
- Process evidence is weak. In 1,048 business decisions process mattered six times more than analysis, but managers reported on themselves [24].
- Overvalues assigned dissent. Nemeth says role-play does not stimulate thinking as real dissent does [25]. [5] disagrees.
- Trusts premortems. One team found new risks, without a control group [26].
- Juries are disputed: mixed-family panels beat one large judge [27]. Anthropic found one judge call most consistent [14].

## Sources
Study:
[1] [Agarwal](https://arxiv.org/abs/2604.19049): false consensus
[4] [Rajan](https://arxiv.org/abs/2511.16708): specialists
[5] [Qiu](https://arxiv.org/abs/2608.18167): critic
[8] [Kim](https://arxiv.org/abs/2506.07962): shared errors
[9] [Zheng](https://arxiv.org/abs/2306.05685): bias
[10] [Kensho](https://arxiv.org/abs/2503.05061): references
[11] [Goel](https://arxiv.org/abs/2502.04313): similarity
[12] [Miller](https://arxiv.org/abs/2411.00640): statistics
[15] [Kim](https://arxiv.org/abs/2512.08296): scaling
[16] [Zheng](https://arxiv.org/abs/2311.10054): personas
[17] [SkillsBench](https://arxiv.org/abs/2602.12670): knowledge
[18] [Khan](https://arxiv.org/abs/2402.06782): debate gain
[19] [Zhang](https://arxiv.org/abs/2502.08788): debate failure
[20] [Wynn](https://arxiv.org/abs/2509.05396): flips
[21] [Pappu](https://arxiv.org/abs/2602.01011): expertise
[23] [Scandariato](https://lirias.kuleuven.be/retrieve/245643): STRIDE
[24] [Lovallo](https://docs.univr.it/documenti/OccorrenzaIns/matdid/matdid176416.pdf): process
[27] [Verga](https://arxiv.org/abs/2404.18796): juries

First-hand:
[3] [Google](https://sre.google/sre-book/reliable-product-launches/): launches
[7] [Google](https://sre.google/sre-book/postmortem-culture/): postmortems
[13] [Anthropic](https://www.anthropic.com/engineering/harness-design-long-running-apps): evaluator
[14] [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system): research
[22] [Stenberg](https://daniel.haxx.se/blog/2026/01/26/the-end-of-the-curl-bug-bounty/): curl
[26] [Bettin](https://par.nsf.gov/servlets/purl/10435109): premortem

Opinion:
[2] [Manifesto](https://www.threatmodelingmanifesto.org/): questions
[6] [Kahneman](https://sloanreview.mit.edu/article/a-structured-approach-to-strategic-decisions/): scoring
[25] [Nemeth](https://behavioralscientist.org/stop-playing-devils-advocate-and-other-advice-for-better-decision-making/): dissent
