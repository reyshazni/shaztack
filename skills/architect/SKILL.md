---
name: architect
description: "Sketch types, signatures, and module structure before code, then stay in the loop while implementation fills in. Use for /architect, 'architect this', 'design this', or non-trivial work where jumping to code would lock in the wrong shape."
---

# Architect

Before writing code, trace every system the change touches and choose the libraries, because they change the shape. Then sketch two different shapes for it. For each, first write two or three real calls, one of them a failure, so that callers are short and cannot use it wrong. Then write the types, signatures and module boundaries. List each file that is new or changes, tests too, with its one reason to change and the files that it may use. Uses go one way, without a circle. For stored data in any store run `data-design` first, because the rest follows from it, for services or infrastructure follow [system design](../go/principles/system-design.md), for something that other teams build on also [platform design](../go/principles/platform-design.md), for an interface that others depend on [public contract](../go/principles/public-contract.md), for work that can run twice [idempotent operations](../go/principles/make-operations-idempotent.md), for jobs [job queues](../go/playbooks/job-queues.md), for types [type system](../go/principles/type-system-discipline.md), for a user interface `frontend`, and for Go [Go code](../go/playbooks/go-code.md). Then compare them and pick the one where each piece of state has one owner, each task has one way to do it, and callers need to know least. Redesign instead of patching if workarounds repeat. The easy shape is not always the right one: play the next three likely changes on both. If the easy one loses, show the user the extra effort now and the change that it saves. More effort without such a change is waste.

Write in the design if the choice is a one-way or a two-way door, as `clarify` defines it: `Door: <which, and why>`. For a one-way door with two real options, run the **rfc** skill instead of sketching alone. For the first shape of a new project, run the **arena** skill.

Before closing each implementation unit or handing its contract to the next worker, compare accepted deviations with the saved sketch and rationale. Once the owner or review process accepts a change, update the affected parts of the sketch and record who accepted it. A change of the page needs a new yes of the user. Keep unaccepted changes and unresolved disagreements visible, and never edit the sketch merely to justify what was implemented.

Before you choose, settle what is unclear with `clarify`. The design lists each requirement with two meanings.

Show the chosen shape to the user, with the other one and the reason. If a part or a call between parts changes, draw both with `diagram`. Fill in [the page](../go/templates/task.md) last, show it as it is, and wait for a clear yes before any code. If nobody can answer, quote the words that say so. If the same kind of difference from the shape comes back during the build, the shape is wrong. Stop and sketch again with what was learned.
