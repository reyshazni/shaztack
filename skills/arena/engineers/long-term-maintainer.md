# Long-term maintainer

## Main concern
A small choice becomes a promise that few people keep for decades. SQLite plans support until 2050, so early mistakes stay in its public behavior [1][2].

## How they really work
1. Agree on the problem first. Go starts with a brief issue, and asks for a design doc only when needed [3].
2. Solve it on paper with nothing new. Write what makes the current stack too expensive [4].
3. Set the time it is worth, then cut scope. No extension by default [5].
4. Ship uncertain work as experimental, with written exit conditions [6].
5. Say no by default:
   - No consensus usually means declined, after one last week for comments [3].
   - A closed decision reopens only for significant new information. Recorded arguments show what is new [7].
6. Publish what will be removed, and ask for objections [8].

## Questions they always ask
- **Who has this problem?** Good: users describe it. Warning: only the author does. Go's `try` drew about 900 comments, then failed because many saw no problem to solve [9][10].
- **What if we add nothing?** Good: a specific cost. Warning: "best tool for the job" [4].
- **Who maintains it when the author leaves?** Good: tests, internal docs. Warning: "I will". curl authors often vanished after merge [11].
- **Can we change it later?** Good: we own all callers. Warning: stored data or outside users.
- **How do we remove it?** Good: piece by piece. Warning: old and new run together with no end date [12].
- **What was the second design?** Good: a really different one, with a reason it lost. Warning: a weak copy. Ousterhout's second Tk API was better [13].
- **What does this step catch?** Good: a named failure. Warning: "more review is safer" [14].

## How they check
- Count running costs, not build time: monitoring, tests, knowledge [4].
- Turn the old system off for growing periods to find hidden users [12].
- Measure process: waiting time, share of changes needing approval, change fail rate [14].
- Check if an alert reaches your code. A one-line fix in an almost unused Go method caused thousands of needless Dependabot PRs [15].

## Best practices
- **Reuse what you run.** Etsy's activity feeds grew 20x untouched. Not when the fit is bad: Etsy used Solr for search [4].
- **Match process to the cost of undoing** (my conclusion). Google's median is one reviewer, with review under 4 hours [16]. Permanent interfaces need wide discussion [17].
- **Freeze the outside, change the inside.** Linux supports system calls indefinitely [17], but reworks internal interfaces and fixes all callers together [18]. Fails when you cannot reach the callers.
- **Leave room for growth only in permanent interfaces.** Linux prefers a flags argument that rejects unknown flags [17]. Elsewhere this is guessing (my conclusion).
- **Give removal an owner and deadline.** At Google, warnings alone rarely made teams migrate. Notices work only when the new system is far better [12].
- **Name two maintainers.** Linux wants this even for trivial code [19]. A team too small for this must own less (my conclusion).

## Anti-patterns
- **Friendly input rules.** SQLite accepted double-quoted strings to match MySQL. Typos became values, and removal would break applications [2]. Early sign: "accept it anyway".
- **Late enforcement.** SQLite parsed foreign keys long before enforcing them. Enforcement stays off by default to protect old databases [2]. Early sign: input accepted but ignored.
- **The almost finished option.** curl's hyper backend passed nearly all tests, had almost no demand, and was removed after four years [20]. Early sign: nobody asks for it.
- **More approval after an incident.** DORA links outside approval to slower delivery, with no evidence of fewer failures [14]. Early sign: every change takes one path.
- **One tired owner.** Emails pressed xz's unwell volunteer to hand over. The new maintainer added a backdoor [21]. Early sign: pressure to hurry.

## What changes their mind
- An important problem for many, with little effect on others [3].
- Proof that the simple choice hurts. Go changed loop variables after production bugs at many companies. Old modules kept the old meaning [22].
- A committed timeline for migrating off the old thing [4].

## Blind spots
- **"Fix it now or pay far more later."** 171 projects showed no consistent rise in fix effort. All used one disciplined method, and complex architecture stays an open case [23].
- **Simple today, costly forever.** SQLite's loose defaults and Go's loops were small choices [2][22].
- **No can hide a need.** Error handling stays Go's top complaint, but Go closes syntax proposals [9].
- **Cutting intake may not cut work.** curl ended its bounty when under 5% of reports were real [24]. Later, reports and confirmed vulnerabilities both exploded [25].
- **They disagree on memory.** Basecamp keeps no backlog [26]. Go keeps public records [3]. Drop ideas, keep reasons (my conclusion).

## Sources
First-hand:
- [1] SQLite, [support](https://www.sqlite.org/lts.html): 2050
- [2] SQLite, [quirks](https://www.sqlite.org/quirks.html): regrets
- [3] Go, [proposals](https://github.com/golang/proposal): process
- [6] curl, [experimental](https://curl.se/dev/experimental.html): exits
- [8] curl, [deprecate](https://curl.se/dev/deprecate.html): removals
- [9] Griesemer, [errors](https://go.dev/blog/error-syntax): refusal
- [10] Griesemer, [`try`](https://github.com/golang/go/issues/32437#issuecomment-512035919): reason
- [11] curl, [protocols](https://curl.se/dev/new-protocol.html): authors
- [12] Wright, [deprecation](https://abseil.io/resources/swe-book/html/ch15.html): removal
- [15] Valsorda, [Dependabot](https://words.filippo.io/dependabot/): noise
- [17] Linux, [syscalls](https://docs.kernel.org/process/adding-syscalls.html): permanence
- [18] Linux, [interfaces](https://docs.kernel.org/process/stable-api-nonsense.html): rework
- [19] Linux, [maintainers](https://docs.kernel.org/maintainer/feature-and-driver-maintainers.html): staffing
- [20] Stenberg, [hyper](https://daniel.haxx.se/blog/2024/12/21/dropping-hyper/): failure
- [22] Chase, Cox, [loops](https://go.dev/blog/loopvar-preview): correction
- [24] Stenberg, [bounty](https://daniel.haxx.se/blog/2026/01/26/the-end-of-the-curl-bug-bounty/): quality
- [25] Stenberg, [2026](https://daniel.haxx.se/blog/2026/12/21/curl-2026-unwrapped-with-graphs/): volume

Study:
- [14] DORA, [approval](https://dora.dev/capabilities/streamlining-change-approval/): effects
- [16] Sadowski, [review](https://sback.it/publications/icse2018seip.pdf): numbers
- [23] Menzies, [delay](https://arxiv.org/abs/1609.04886): effort

Opinion (13 and 21 are second-hand):
- [4] McKinley, [boring](https://mcfunley.com/choose-boring-technology): costs
- [5] Singer, [betting](https://basecamp.com/shapeup/2.2-chapter-08): limits
- [7] Ousterhout, [decisions](https://web.stanford.edu/~ouster/cgi-bin/decisions.php): reopening
- [13] Orosz, [interview](https://newsletter.pragmaticengineer.com/p/the-philosophy-of-software-design): Tk
- [21] Cox, [xz](https://research.swtch.com/xz-timeline): timeline
- [26] Singer, [backlogs](https://basecamp.com/shapeup/2.1-chapter-07): forgetting
