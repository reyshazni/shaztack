# Go code

What a new or changed Go file follows, unless the repo has its own rule. From the [Go review comments](https://go.dev/wiki/CodeReviewComments), the [Google style guide](https://google.github.io/styleguide/go/best-practices) and the [module layout](https://go.dev/doc/modules/layout).

## Structure

- A package is one concept that a caller can name, such as `invoice`, never a layer such as `models`, and never `util`, `common` or `helpers`. Packages that always change together become one.
- Inside it, one file for each use case, with its types and steps. Not one file for all arguments and one for all workers. Many files with under 40 lines are as hard to read as one with thousands.
- A handler only decodes, calls the use case and encodes. The use case takes plain values and knows no HTTP. Storage imports neither HTTP nor access rules.
- Split a type that serves every table by the entity that owns the rows.
- Build everything in `main`, and pass it in. No global state that changes, no `init()` with effects. Read the environment only there.

## Interfaces

- The package that uses an interface declares it, with only the one to three methods that it calls. Return concrete types.
- No interface without a second implementation or a test that needs a fake. For one method without state, pass a function.
- Fakes stand only where the process ends: network, clock, cloud. For a database that the repo can start, test with the real one.

## Code

- Return early, so that the normal path stays at the left.
- Handle or return each error, with `fmt.Errorf("read config: %w", err)`. Compare with `errors.Is` and `errors.As`. A sentinel error exists only if a caller decides on it. `panic` is only for a bug of the programmer.
- `context.Context` is the first parameter and never a field.
- Each goroutine has an owner that stops it and waits for it. To guard a value, a mutex is simpler than a channel.
- Give domain values a type, such as `type UserID string`. Many parameters become a struct. Functional options are only for a public constructor with many optional settings.
- Look in the standard library first: `slices`, `maps`, `cmp`, `errors.Join`, `sync.OnceValue`.
- `user.Service`, not `user.UserService`. `Name()`, not `GetName()`.
- Embed a type only if you want every one of its methods.

The runner of the promises is `package x_test`, with a table and `t.Run(<name of the promise>, ...)`. Run the tests with `-race`. A test that skips because a variable is missing fails in CI instead.
