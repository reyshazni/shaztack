# Project

For more than one reason to change, or too much for one review. Its result is a plan, and then one finished task after the other. It writes no code itself.

1. **Understand.** An idea or a PRD: `rpi`, up to the technical design. A repo that hurts: [Audit](audit.md). Work that is known already, such as several tickets: read the code that they touch. A new product without code: how people do it today.
2. **Cut it into tasks** by the reason to change, as [one reason, one place](../principles/one-reason-one-place.md) says, never by the layer or by the folder. "The same area" and "one deploy" are no reasons to join two. Each task is one merge request, and leaves the product working, also if the next one never comes. The phases of an `rpi` outline become tasks only if each has its own reason. The steps of a [migration](../principles/one-reason-one-place.md) are tasks if they need several reviews.
3. **Order them.** First harm that happens now, and it does not wait for the plan. Then a structure that makes the later ones smaller, then what is most uncertain. A bug that later tasks will meet, also one found on the way, is repaired before them as its own small task. If not, each new test writes down the wrong behavior, and all of them change again with the repair. Tasks that touch the same files run one after the other.
4. **Write the plan** with the [template](../templates/project.md), and show it to the user. What is hard to undo says so, and gets an `rfc` if there are two real options.
5. **Work.** `flow.py` names the next task. Each one is a normal task with its own folder, page and merge request, and gets what the plan knows. Start it from the newest main, after the ones that it needs are merged.
6. **After each task** look at the plan again. If a task is not needed anymore, write `Dropped: <task>: <why>` below the table. Each change of the plan needs a new yes, so say in one line what you learned and show the plan.

Show the state from the output of `flow.py <project>`, never from memory.
