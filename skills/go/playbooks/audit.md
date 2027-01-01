# Audit

Finds what makes a whole repo or a large area hard to change, and puts it in order. It changes no code. For one clear place, use [Refactoring](refactoring.md) directly.

1. **Base.** Note the commit, and run the build, the linter and the tests. If the tests fail or skip because something is missing, that is the first finding. Nobody refactors on red tests.
2. **Read everything in the area,** tests too, without generated code. For more than about 5000 lines, give parts to new agents that only read. Look yourself for what crosses the parts: one change that touches many files (the history shows it, see [one reason, one place](../principles/one-reason-one-place.md)), the same rule in two places, uses that go in a circle.
3. **Follow the two most used paths** from the entry to the end. Count the files that a reader opens.
4. **Look for** the smells in [Feature](feature.md), and in the tests what [test-behavior-not-implementation](../principles/test-behavior-not-implementation.md) names. For Go also [Go code](go-code.md), and with a job queue [Job queues](job-queues.md).
5. **Write each finding** with `file:line`, the later change that it makes harder, the repair in small steps, and the test that would notice a mistake. No proof, no finding. If no test checks the result at a stable place, such as a route or a public function, the first step is one test there that pins what happens today, bugs included.
6. **Sort** them: hides a bug or causes one, one change needs many edits, hard to read, noise. In each group, the one that touches the most callers comes first.
7. **Name each part that you read and found clean.** A part without a line was not read, and the audit is not finished.

A repair that changes a public name, an error, a stored field or a metric is no refactoring. List it apart, with everyone who uses it.

Write it to `.shaztack/<task>/audit.md`. Show the user the numbers for each group, the first five, and one recommendation where to start. Each finding that they choose becomes its own task of the kind `refactoring`, and its own pull request. Never join findings because they are in the same area or go out in one deploy. First comes what makes the later ones smaller: one owner for a rule before the changes of that rule, and fewer tests before the code that they pin.
