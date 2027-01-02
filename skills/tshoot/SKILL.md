---
name: tshoot
description: "Finds the proven cause of an alert, incident, support ticket or strange behavior in a running system, with the tools that the knowledge base names and read-only checks. Use for a pasted monitoring alert (FIRING, RESOLVED, CrashLoopBackOff, OOMKilled, ImagePullBackOff, node pressure), a ticket, an error, high latency, 'fast alone but slow under load', or a question why something is slow, down or wrong. Use it also when the user pastes only an alert or a ticket and says nothing else."
---

# Troubleshoot

Reading runs on its own. A change to a running system never does, also not a "safe" one: a restart, a scale, a configuration, a rollback, a silenced alert, a load test. Propose each one as a [plan for a change](reply.md#plan-for-a-change), and wait for its own yes. Then read again before you propose the next one.

A knowledge base can be confidential: nothing from it goes into code, commits, pull requests, web searches or another public place without the yes of the user.

## 1. Say what fails

What, since when, for whom, and what was measured. Then treat it as what it is:

| Input | It needs |
|---|---|
| Alert | Read each label: name, state, severity, cluster, namespace, pod, value, time. It brings no measurements, so get them yourself. If it is resolved, or it fires and resolves again and again, it is not an active incident: say so, and ask if the goal is the cause or prevention |
| Ticket | Write down every number with its unit, what changed, and what the reporter tried. Copy each question word for word, also from pictures and comments. Each one gets an answer |
| Chat | Say the problem again in one or two sentences. Ask only what you need to treat it as an alert or a ticket |

## 2. Ask the knowledge base

Use `kb`: architecture, owners, SOPs, and past incidents with the same sign. If a past case fits, test its cause first.

## 3. Find the tools

Send no query to a monitoring tool before this step is done.

1. `sh "${CLAUDE_PLUGIN_ROOT}"/scripts/kb.sh source` lists the cards of the tools.
2. Choose by scope: the card that covers this cluster, system or environment. A similar name is not enough.
3. `kb.sh get <id>` shows the card. Read it, and the notes that it links.
4. Follow its rules, and start from its example queries. A login, a network or another access step that the card names and allows is fine. A change is not.

If the command names several knowledge bases, ask the user which one. If there is none, or no card fits, say so in one line. Then use the tools of this session, only to read. If none fits, ask the user. When only the card is missing, offer to write it with `kb` at the end.

The logs of a container are gone after a restart or a rollout. Use the log store that a card names first, and `kubectl logs` only if there is none.

## 4. Trace, calculate, look for changes

- **Trace the path** of the request from start to end: each part, its owner, and what scales it. Read the code and the configuration that make the symptom, and cite `file:line`. If a part is unknown, name it and ask.
- **Do the math before dashboards,** on the numbers that you have, and show it. Compare the load with what the system can carry. From about 80% on, it is full and not broken. [Latency](latency.md) has the formulas. For an alert from Kubernetes, [Kubernetes](kubernetes.md) says what to read.
- **What changed** just before: deploys, configuration, traffic, dependencies. Compare the times with the start of the symptom.
- For a process that hangs, leaks or is slow, take the live signal as in [runtime forensics](../go/playbooks/runtime-forensics.md). Only read there: injected code, a hotfix or a dump that pauses the process is a change, so propose it.

## 5. Rank the causes

Most likely first. Each gets one small test that can prove it wrong. Test one thing at a time, and change one thing at a time.

## 6. Compare with normal

One time window proves nothing: a peak can be the daily peak. Run the same query for the incident with an hour around it, and for the same hours one day and seven days earlier. Take 30 days too if it looks chronic. Then name the signal:

| Name | It means |
|---|---|
| Abnormal | It differs from normal, and that starts before the symptom or with it. It can support a cause |
| Expected | It looks the same without the symptom. It is not the cause alone |
| Chronic | It was bad before. Report it on its own, or prove what made it hurt now |
| Unknown | Nothing to compare with. Say so, and do not call it abnormal |

Keep the step equal in all windows, because a wide step hides short peaks. If a long range does not allow it, take the maximum inside each step, such as `max_over_time`. Compare with traffic: twice the errors at twice the traffic is the same rate. An empty result is not a zero: check the labels, the names and how long data is kept.

## 7. Try to disprove your cause

Look for the same sign without the problem, and for the problem without the sign. If one exists, go on.

Confidence is 100% only when each link from the symptom to the cause has direct evidence: a value next to its normal value, a log line, a configuration, `file:line`, or math. "Usually it is this" is no evidence. Below 100%, give the percent, what is missing, and the exact query or command that gives it.

## 8. Answer

Answer in the chat, in the form that [reply](reply.md) gives for your evidence. Only when the user asks for a report or a file, write `report.md` with [the template](report.md), where the user wants it. Without a wish, use the folder that `sh "${CLAUDE_PLUGIN_ROOT}"/scripts/notes/folder.sh` gives, because git ignores it. Outside a repo it gives none, so ask where.

- **Each claim from a metric or a log has a link** that opens the panel or the filled query, with the absolute time range. Look for a panel that exists first. Take the base address from the tool or the card, never guess it. Never create or change a dashboard.
- Repair the cause and not the symptom. If the system must first come back, offer the quick relief and the repair as two separate things. A repair in code goes to the Bug fix playbook of `go`.
- A repair is proven only under the load and the conditions that failed.

Then offer the lesson to the knowledge base with `kb`.
