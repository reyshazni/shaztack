### Bug fix

**You own this task. Plan, review, verify.** Delegate investigation and the fix to subagents, stay in the lead. Pick each subagent's reasoning level for the job.

Be scientific. Every shipped line traces to runtime evidence. Belt-and-suspenders that "might help" is a hypothesis, not a fix. It does not ship. When evidence refutes a hypothesis, revert what it motivated. The smallest change the evidence justifies ships, nothing more, except one owner for the broken rule (step 3).

Before the fan-out in steps 2–3, check the [focused-fix exception](#focused-fix-exception). Select known non-sensitive fields before printing diagnostic configuration or service responses; do not dump whole configurations or environments.

Write the [trace](trace.md) first, and give the repair to a worker as [Build](build.md) says.

1. Reproduce it yourself on the matching surface via the `verify` skill of the project, even when a debug or instrumentation protocol says to ask the user to reproduce. Ask the user only with a stated, specific reason the control surface cannot reach the target, and only after driving it as far as it goes. If it won't reproduce directly, synthesize the trigger, tighten conditions, or instrument until it fires.
2. Binary-search the cause. For a crash, a leak, a hang or slow code, start with [Runtime forensics](runtime-forensics.md). Form the candidate hypotheses, then rule them out until one survives. Seed them with a trace of the affected subsystem and the **why** skill for regression history. Each pass, take the split that cuts the most remaining problem space, get runtime evidence, eliminate. When program state is unclear, add instrumentation or logging and read it as the code runs. Don't guess. Drive a long or stubborn hunt with Claude Code's `loop` skill. Confirm the surviving *mechanism* with runtime evidence before step 3's `architect` or an `interrogate` fan-out.
3. Plan the fix. If the broken rule stands in several places, first give it one owner in a commit without a change of behavior, then repair it there ([one reason, one place](../principles/one-reason-one-place.md)). If it crosses a function boundary, `architect` first. Delegate implementation to a `worker` with a specific scope.
4. Verify on the same surface. The original repro now passes. "Inconclusive" or wrong-surface is not a pass. Flag it. Unit tests show branch behavior, not bug absence.
5. The bug is one promise on the page: the input that failed, the wrong result under "Today", the right one under "After". The `tester` writes it before the repair, as [Tests](tests.md) says, so the failing test lands first. If a test would be expensive or unclear, write `No promises: <why, and what proves it instead>` on the page.
   If old tests expect the wrong result, change them first and see them fail, then repair the product. [The test or the code?](tests.md) says how to decide.
6. Prove that the repair is the reason: without it the repro fails again. `promises.py` does this for the test. Then ask who else reaches this cause, and try one other caller.
7. Run [Opening a PR](opening-a-pr.md).

For any bug fix, run `architect` in step 3 before implementing changes to interfaces, ownership, schema, migration behavior, concurrency or transaction guarantees, or deployment or routing contracts, even within one function. Before marking the fix merge-ready, require an independent correctness reviewer for changes to code that enforces a security or data-integrity invariant, including an atomic eligibility guard, even when the fix preserves that invariant. If no reviewer can run, say so and do not call it ready.

**Reply:** what was broken, root cause, fix, how you verified. Quote the decisive failing and passing output, trimmed to the assertion and the counts.

When publication or deployment is part of the task, also state what code was fixed and verified, what was published, what version and behavior the affected runtime actually served (through the authenticated path when relevant), and any blocker with the next action needed to resolve it. Missing or contradictory runtime evidence leaves the incident unresolved, even after a successful publication. Remove credentials and customer data from quoted evidence.

#### Focused-fix exception

One scoped bug-fix delegate may investigate the reproduced failure with a focused code and local-history read before invoking `how` or `why`. Skip those skills and step 3's `architect`, even across a function boundary, only when all of these hold:

- Runtime evidence establishes the cause in one subsystem.
- The broken rule stands in one place. Search for copies of it first.
- The correction preserves interfaces and state semantics, with no signature, ownership, schema, migration, security, concurrency, transaction, or deployment/routing change. Security changes include authentication, authorization, cryptography, and secret handling.
- A cheap regression check exercises the failure under the relevant runtime settings, and verification on the original surface is available.
- No competing design or contradictory evidence remains.

Record the evidence for these conditions in the existing checklist before the skip. The delegate implements the scoped fix; the lead still plans, reviews the diff, and verifies it. If any condition is false or remains unknown after the focused pass, or later evidence invalidates it, return to steps 2–3 without the exception. Every other step and any required independent review remain in force. Patch size alone never qualifies a fix.
