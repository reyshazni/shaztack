# Slice

The brief of one slice.

For the `tester` and the `worker`, who know nothing of the chat. Write it in `.shaztack/<task>/slices/<number>.md` and give them the path. A slice works from end to end and can be reverted alone.

```markdown
# <what works after this slice>

## Goal
<the words of the user, and the part of it that this slice gives>
## Base
<the full hash, with the tests of this slice in it>
## Read first
<the paths of the design and the trace, not their text. TESTING.md of the repo. For the tester the path of the playbook tests.md, for Go the one of go-code.md, for a screen the parts that the frontend skill names>
## Promises
<the names of the rows from the page that must hold after it>
## Files
<the forecast>
## Check
<the one command>
## Free to decide
<what the builder may choose alone, and what must come back as a question>
```
