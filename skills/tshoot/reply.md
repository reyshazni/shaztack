# Forms for the answer in the chat

Send each form as normal Markdown, as it stands here, never in a code block. Only a command or a query that the user copies goes into one. Keep the blank lines, because Markdown joins lines that follow each other.

| You have | Form |
|---|---|
| Proof from metrics or logs | Evidence thread |
| Only code, configuration, math or the output of a command | 5 Whys |
| A change to propose | Plan for a change, below the answer |

Send the form first. Below it comes only what applies:

- One line for each question of the reporter.
- The math with its units, if the cause rests on it.
- A chronic problem that you found on the way.
- That there is no knowledge base or no card, and the offer to store the lesson.

## Evidence thread

The user posts it as a chat thread, one message for each point, and puts an own picture under it.

**[<Component> Issue Troubleshoot]**

**Confidence:** <percent>

1. [Dashboard](<link>) shows <finding>

   [screenshot: <panel>, <from> to <to>]

2. [Logs](<link>) shows <finding>

   [screenshot: <the query in a few words>, <from> to <to>]

3. [<Name> Metrics](<link>) shows <finding with numbers>, but [<name> metrics](<link>) shows <finding that rules something out>

   [screenshot: <first graph>, <from> to <to>]

   [screenshot: <second graph>, <from> to <to>]

**Root cause:** <one sentence, or "not proven yet, suspected <cause>">

**Next step:** <the repair, or whom to ask and what>

**To reach 100%:** <only below 100%: the missing evidence, and the exact query or command>

- Go from the symptom to the cause, one step deeper with each point. Use as many points as the evidence needs.
- Start each point with its source: `Dashboard` for a panel that exists, `Logs` or `<Name> Metrics` for a filled query. Then "shows" and the finding, in one plain sentence.
- Each link is real and opens at the time of the finding. If you cannot build one, give the tool and the raw query, and say so.
- Write one `[screenshot: ...]` line for each link, as plain text. The user takes the pictures. Never make one, and never say that one is attached.
- Give the normal value and the value of the incident: "from 0.2s to 5s". If another time window decides, name and link it too.
- "Code shows" with `file:line` and "Config shows" with the command are points too, without a picture.
- A cause that you only suspect stands under Root cause as suspected, never in a point.

## 5 Whys

**Confidence:** <percent>

1. <the symptom>
2. <why>
3. <why>
4. <why>
5. <the root cause>

**Fix:** <what removes the cause in the last point>

**To reach 100%:** <only below 100%: the missing evidence, and the exact query or command>

- One sentence for each point, with its proof on the same line.
- Never guess to reach five. Mark a point without proof as `(unproven)`, and name what is missing under "To reach 100%".
- A restart, more replicas, a higher limit or a silenced alert is only relief. Name it after the fix.

## Plan for a change

One for each change, also for one that the user asks for. If the evidence speaks against it, say that first, as [clarify](../clarify/SKILL.md#against-the-wish) says. Run it only after the yes for this one.

**Action <number>:** <the exact command or change>

- **Tests or fixes:** <the possible cause, or the fix>
- **Expected effect:** <what you will see if the cause is right>
- **Who is affected:** <who and what, and for how long>
- **Way back:** <the exact command>
