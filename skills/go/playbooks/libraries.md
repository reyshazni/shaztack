# Libraries

Do not rebuild what others already solved. For each part of the work, ask if other projects had the same problem: parsing, retries, dates, login, caching, queues, validation, command lines. If yes, use what exists. The own code is only what makes this product different.

Take the first one that fits:

1. What this repo already uses, or the standard library of the language.
2. An established library, module or tool. For infrastructure: the official module or chart.
3. Own code, only for one of these reasons:
   - You need a very small part of it, about 50 lines or less, that will not grow.
   - A throwaway run shows that nothing fits. Try the best one on the hardest case of the request. "It does not fit" without a run is not a reason.
   - Nothing passes the checks below.

A library that fits most of the problem still wins: use it, and write only the rest.

## Before you add one

| Check | How | Refuse if |
|---|---|---|
| No known vulnerability | `curl -s https://api.osv.dev/v1/query -d '{"package":{"name":"<name>","ecosystem":"<PyPI, npm, Go, crates.io, Maven>"},"version":"<version>"}'` | It lists one for this version, and no fixed version exists |
| Maintained | The last release and the open issues in its repository | No release and no answer for a year, or an archived repository. A small finished library with no open bugs is fine |
| Used by others | Which known projects depend on it | Nobody does |
| License | The license file | It does not fit the license of this repo |
| Its own weight | What it installs with it | It brings much more than the problem needs |

Read the real code of the part that you depend on. Pin the version, and commit the lock file if the language has one.

## Write it down

Under `## Libraries` in `design.md`, one row for each problem that others had too: the problem, the library with its version, the checks with their result, or the reason for own code with the run and its output. If there is no such problem, say which ones you looked for.

If a check cannot run, for example without a network, write that. Do not write that it passed.
