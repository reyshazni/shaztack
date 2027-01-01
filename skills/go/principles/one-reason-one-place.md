# One Reason, One Place

A person without an AI can make the next change. They find the place by its name, they edit few files, and if they forget one, something fails and names it.

The goal is not few files. It is **one reason to change in one place**:

- One reason in many places: each change is a hunt, and the forgotten place is the next bug.
- Many reasons in one place: a giant file, where each change can break the others. Never merge files only to get a smaller number.

## Count the reasons, not the files

Put each file that changes under the reason why it changes. Then read the groups:

| You see | It means | Do |
|---|---|---|
| Two reasons that can ship alone | Two changes in one review | One pull request for each, in order. "The same area" and "one deploy" are no reasons to join them |
| The same edit in several files | A rule without an owner | Gather it first, as below |
| A new argument or result that each caller passes on | The callers know a step that is not theirs | One function owns the whole order, and the callers give only what differs |
| Many tests edited, and the behavior that they check is the same | The tests know the inside | Test through the public entry |
| Code with its test, its migration, its generated file | One reason | Nothing |
| A rename, or all callers of a removed function | One reason, made by a tool | Alone in its commit, without a change of behavior |

A forgotten place must not be silent. Best is no second place. Next is a compiler or a type that refuses, then a test that compares the places. A comment or a list in a document is none of them.

## Gather first, then change

**If the structure makes a change grow, repair the structure first.** Never add one more copy to a pattern that is already copied. If a rule stands in several places and must change now, do it in two commits: first move it to one owner with the same behavior, then change it there. Gather it only if the places always change together. Two pieces of code that look the same but change for different reasons stay apart.

To see what really changes together, ask the history and not the folders:

```sh
git log --format= --name-only --full-diff -- <file> | sort | uniq -c | sort -rn | head
```

## Migrate in this order

A migration touches many files. It stays safe if no step does:

1. **Gather.** All uses of the old thing go through one place, with the same behavior. Now one file knows the old thing.
2. **Add** the new one behind that place. Nobody uses it yet.
3. **Lock the door.** A check in the build refuses a new use of the old thing. It knows the places that are left, and that list only gets shorter.
4. **Move** the uses in groups. Each group is one review, works alone and can be reverted alone. Compare the results of old and new before each group. Repair no bug on the way: note it, and ship it apart.
5. **Delete** the old thing, the list, and the place in between if it now only forwards. This is a slice of the plan from the first day. A migration that stops before it leaves two ways to do everything, which is worse than the start.

If all of it fits in one review and you own each caller, skip this: [move all callers and delete the old one at once](migrate-callers-then-delete-legacy-apis.md). Stored data and public APIs always take the steps.

Sources: [Shotgun Surgery](https://refactoring.guru/smells/shotgun-surgery) and [Divergent Change](https://refactoring.guru/smells/divergent-change), [preparatory refactoring](https://martinfowler.com/articles/preparatory-refactoring-example.html), [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html), [Branch by Abstraction](https://martinfowler.com/bliki/BranchByAbstraction.html), [Large-Scale Changes](https://abseil.io/resources/swe-book/html/ch22.html) and [Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html) of Google.
