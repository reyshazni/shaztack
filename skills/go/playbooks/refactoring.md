### Refactoring

**You own the contract. The structure changes. The behavior does not.** Distinct from Feature, which adds behavior, and Bug fix, which corrects it.

If the cleanup reveals a missing feature or a real bug, split it out and ship the structural change first against the pinned contract. A redesign is allowed, but name it and route to Feature. Large or cross-cutting structural work needs an approved shape first: run `architect`, then the Feature playbook. This playbook is the focused-to-medium change.

For a whole repo, or if the user does not know where to start, do an [audit](audit.md) first. For Go, the target follows [Go code](go-code.md).

If the tests are what you clean up, follow "An old project with too many tests" in [Tests](tests.md), also for one file.

Write the [trace](trace.md) first, and give the moves to a worker as [Build](build.md) says.

1. Pin the behavior contract first. Trace the affected subsystem to learn the contract, then write it as promises where "Today" and "After" are the same, as [Tests](tests.md) says, before any structure moves. If the tests at the entry already hold a behavior, the row takes the name of that test and nothing new is written. If the area has no coverage, write the pin before touching structure. Type check and lint are not a pin.
2. Name the structure the code is missing per [model-the-domain](../principles/model-the-domain.md). Boring code stays when the shape is already clear and local. The reshape must delete branches or invalid states, not add indirection.
3. Name the target shape. State what the module layout, types, and call graph should be if built today ([foundational-thinking](../principles/foundational-thinking.md), [redesign-from-first-principles](../principles/redesign-from-first-principles.md)). If the target crosses a function boundary, run the **architect** skill for the shape before the move.
4. Subtract before you add. Delete dead code, collapse one-caller wrappers, drop redundant validators, and remove orphan references before introducing the new shape ([subtract-before-you-add](../principles/subtract-before-you-add.md)). The smallest change that reaches the target shape ships ([laziness-protocol](../principles/laziness-protocol.md)). A speculative cleanup that "might help" gets reverted.
5. Move in small behavior-preserving steps, each keeping the pin green. For API reshapes, migrate every caller and delete the old API in the same wave ([migrate-callers-then-delete-legacy-apis](../principles/migrate-callers-then-delete-legacy-apis.md)). A refactoring changes no test. If one breaks, it knows the inside: move its case to the entry in a commit before the move, or tell the user. No compatibility shims, no parallel old-and-new paths. If that is too much for one review, or stored data or a public API changes, it is a migration: follow its order in [one reason, one place](../principles/one-reason-one-place.md), with the delete as the last slice. Spot-check every rename against the actual files. Renames silently miss usages in strings, prose, and back-references. Delegate the mechanical edits to a `worker` with a specific scope (file paths, the names being moved, the behavior to hold). Pick each subagent's reasoning level for the job.
6. Prove behavior is unchanged on the real artifact, not "it compiles" ([prove-it-works](../principles/prove-it-works.md)). For larger reshapes, run an equivalence check: a script that diffs old-vs-new outputs, a recorded baseline replayed against the new code, or a smoke run on the matching surface via the `verify` skill of the project.
7. Confirm the change is worth keeping. The success measure is reduced reader load ([minimize-reader-load](../principles/minimize-reader-load.md)). If the diff does not lower reader load somewhere, revert it.
8. Rebase into small ordered commits. A subtraction commit, then the reshape, then any follow-on cleanup. Shape them with [sequence-verifiable-units](../principles/sequence-verifiable-units.md), so each behavior-preserving slice stays green before the next. Run [Opening a PR](opening-a-pr.md).

**Reply:** the structure that changed, the pin you held it against, the equivalence proof, the reader-load delta, what shipped and what got reverted. No new behavior.
