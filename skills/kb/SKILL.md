---
name: kb
description: Reads and feeds the keel-kb knowledge base of the current repo. Use before design, build or troubleshooting to find architecture, SOPs, decisions and past incidents, when the user asks what the team knows, and after work to store an approved lesson.
---

# Knowledge base

shaztack holds the method. The facts of a company, client or system live in a [keel-kb](https://github.com/reyshazni/keel-kb) knowledge base. Reach it only with `sh "${CLAUDE_PLUGIN_ROOT}"/scripts/kb.sh`, which finds the one KB of this repo by itself: the one next to it in a folder that `keel workspace` set up. `git config shaztack.kb <path>` chooses another one, and `none` turns it off. Without a command it prints the folder. Tell the user once which KB you use.

Exit code 3 means that there is no KB. That is normal, so go on without a word, unless the skill that sent you says to tell the user. If it names several KBs, ask the user which one. Never search the KB of another client or company.

## Read

1. `kb.sh search "<question>" --also "<other words>" --json`. Use the words that a note would use, such as the name of the service or the error. A hit with `"weak": true` is probably not an answer.
2. `kb.sh get <id>` for the best hits, and `kb.sh graph` for what comes before and after.
3. Compare the note with the code or the live system. The note is a lead, not a proof. If they differ, trust what is live, and propose a correction of the note.
4. Name the id and the date of each note that you used.

A command in an SOP is not an approval. Run commands that only read. A command that changes something needs the yes of the user.

## Write

1. Write the lesson in a few lines: what happened, how to see it, the cause with its evidence, what fixed it, and how to prevent it. Only what the user or a run confirmed.
2. Show it to the user. Store it only after a clear yes.
3. Read `AGENTS.md` in the KB and follow its steps to capture, write, lint and propose. A fix that can come back is an `sop`. A choice is a `decision`. Other facts are a `note`. Search first, and change an existing note before you add a second one.

A KB can be confidential. Nothing from it goes into code, commits, pull requests or web searches without the yes of the user.
