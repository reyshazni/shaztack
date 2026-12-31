---
name: troubleshoot
description: Finds the proven cause of an alert, incident, support ticket or strange behavior in a running system, with the knowledge base and read-only checks. Use when the user pastes an alert or error, or asks why something is slow, down or wrong.
---

# Troubleshoot

Reading runs on its own. A change to a running system never does: show the command and its effect, and wait for the yes.

1. **Say what fails:** what, since when, for whom, and what was measured. Copy each question of the reporter. A resolved alert is not an active incident, so ask if the goal is the cause or prevention.
2. **Ask the knowledge base** with `kb`: architecture, SOP, past incidents with the same sign. If a past case fits, test its cause first.
3. **Trace the path** of the request from start to end, with the owner of each part. Read the code and the configuration that makes the symptom. Cite `file:line`.
4. **Do the math** on the numbers that you have, before dashboards. Compare the load with what the system can carry.
5. **What changed** just before: deploys, configuration, traffic, dependencies.
   For a process that hangs, leaks or is slow, take the live signal as in [runtime forensics](../go/playbooks/runtime-forensics.md).
6. **Rank causes,** most likely first. Each gets one small test that can prove it wrong. Change one thing at a time.
7. **Compare with normal.** A value counts only next to the same hours one day and seven days before. An empty result is not a zero.
8. **Try to disprove your cause.** Find the same sign without the problem, or the problem without the sign. If one exists, go on.

The cause is proven when each link from the symptom to it has direct evidence. Otherwise give your confidence in percent, and the exact command that would settle the rest.

Repair the cause and not the symptom. If the system must first come back, offer the quick relief and the repair as two separate things. A repair in code goes to the Bug fix playbook of `go`.

Write `.shaztack/<task>/report.md` with [the template](report.md). Then offer the lesson to the knowledge base with `kb`.
