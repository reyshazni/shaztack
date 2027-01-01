# Feature

Adapted from the feature playbook of pstack.

1. Play three likely later changes and list the files that each one touches. One of them adds one more of a kind that this work brings, such as one more option, type or rule. Another agent will [build it](break.md) on the finished code with only these files. If a small change touches many places, choose another shape, as [one reason, one place](../principles/one-reason-one-place.md) says.
2. Group the files by their reason to change. Two reasons that can ship alone are a [project](project.md) with two tasks. Cut the task into slices. If a rule stands in several places, the first slice gives it one owner and changes no behavior. Each slice works end to end and can be reverted alone. The first one crosses the riskiest part. A one-way door gets its own slice.
3. Name the promises of each slice. The [tests](tests.md) come before its code, from another agent.
4. In a new project, the user also reads the code of the first slice, because later slices copy it.
5. In a new project, the first slice also adds the [check command](checks.md) and [TESTING.md](../templates/testing.md). If it has an app, a slice adds its `verify` skill, as [Try it](try-it.md) says.
6. [Build](build.md) the slices. Slices that touch the same files run one after the other.
7. After each slice, look at its diff for the smells below. Clean only when you find one, and only what this slice touched.
8. If the same kind of difference from the shape comes back, stop. Go back to the shape with what you learned.

## Smells

Name the smell, the line, and the next change that it makes harder. Without all three, drop it.

- A file or function with more than one reason to change
- A new flag, a second boolean, one more branch in a chain
- One small change that touches many files
- Two places that decide the same thing
- A function, type or interface that only forwards
- Data that passes through steps that do not use it
- Plain values that belong together in a type
- Own code for what a library does
- A failure that becomes an empty or normal answer
- A test that knows the inside of the code
- A test file for more than one part of the product
