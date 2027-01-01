# Sources

shaztack starts from the work of others and changes it. This page says where each part comes from. All sources use the MIT license, and the license texts are in `licenses/`.

| Source | Author | Version | License |
|---|---|---|---|
| [pstack](https://github.com/cursor/plugins/tree/main/pstack), through the Claude Code port [pstack-claude](https://github.com/michael-denyer/pstack-claude) | Lauren Tan, port by Michael Denyer | [`eeeed4a`](https://github.com/michael-denyer/pstack-claude/tree/eeeed4a) | [pstack-claude.txt](licenses/pstack-claude.txt) |
| [cursor-team-kit](https://github.com/cursor/plugins/tree/main/cursor-team-kit), through the same port | Cursor | `eeeed4a` | [cursor-team-kit.txt](licenses/cursor-team-kit.txt) |
| [thermos](https://github.com/cursor/plugins/tree/main/thermos), through the same port | Cursor | `eeeed4a` | [thermos.txt](licenses/thermos.txt) |
| [HumanLayer skills](https://github.com/humanlayer/skills) | HumanLayer | [`4d69d20`](https://github.com/humanlayer/skills/tree/4d69d20) | [humanlayer-skills.txt](licenses/humanlayer-skills.txt) |

## Parts

"Changed" says what is different from the source. Update it in the same commit as the change.

| Part | Source | Changed |
|---|---|---|
| `skills/go/SKILL.md` | Ours, with the idea of one entry from pstack `poteto-mode` | Written again as a router |
| `skills/go/playbooks/trace.md`, `build.md`, `break.md`, `checks.md`, `libraries.md`, `pull-request.md`, `messages.md`, `try-it.md` | Ours | New |
| `skills/go/playbooks/audit.md`, `go-code.md`, `job-queues.md` | Ours, from the earlier skill `refactor-go` of the author. The names of smells are common, from Martin Fowler and refactoring.guru | Shorter, without the catalog of techniques and patterns |
| `skills/go/principles/public-contract.md` | Ours, from the earlier skill `api-design` of the author | Shorter |
| `skills/go/principles/system-design.md`, `platform-design.md` | Ours, from the earlier skill `principles` of the author | Shorter, without the names of teams |
| `skills/go/playbooks/levels.md`, `project.md`, `skills/go/templates/` | Ours | New |
| `skills/go/playbooks/tests.md`, `agents/tester.md` | Ours, after a comparison of how others work. The order of what stands in for something else, and the cases against the real one, are from [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch13.html). The three types follow the [guide of Kubernetes](https://github.com/kubernetes/community/blob/master/contributors/devel/sig-testing/testing.md), with another default. The sizes are our own measurement of the Go files, without generated ones. Tests that show the old result first: [LLVM](https://github.com/llvm/llvm-project/blob/main/llvm/docs/InstCombineContributorGuide.md). Cases as data: [Rust](https://github.com/rust-lang/rustc-dev-guide/blob/main/src/tests/ui.md), [Go](https://github.com/golang/go/blob/master/src/cmd/go/testdata/script/README), [curl](https://github.com/curl/curl/blob/master/tests/data/test1). Few agreed places: [Matt Pocock](https://github.com/mattpocock/skills). Why the builder does not write its own judge: [TDDev](https://arxiv.org/html/2605.17242), [tests that protect bugs](https://arxiv.org/html/2610.11835), [TDD in the agent loop](https://martinfowler.com/articles/exploring-gen-ai/tdd-in-the-agent-loop.html), [TDD instructions alone](https://arxiv.org/html/2603.17973). Why a small set is no proof: [test reduction](https://mir.cs.illinois.edu/gyori/pubs/issta18.pdf) | New |
| `skills/go/principles/one-reason-one-place.md` | Ours, on the published names of the smells and on the steps for migrations of Martin Fowler, Danilo Sato and Google. The file links them | New |
| `skills/data-design` | Ours, on the official docs of each store, the database guide of GitLab, and *SQL Antipatterns* by Bill Karwin for the names of cases. Each file names its sources | New |
| `skills/clarify` | Ours, with the rules for requirements with two meanings from kuli-code | New |
| `skills/go/playbooks/feature.md`, `opening-a-pr.md`, `resume.md` | pstack | Written again on the same idea |
| `skills/go/playbooks/bug-fix.md`, `refactoring.md`, `investigation.md`, `prototype.md`, `runtime-forensics.md` | pstack | Our worker, our names. Bug fix also proves that the repair is the reason |
| `skills/go/principles/` | pstack, 18 of its principles | Files of `go`, not skills of their own |
| `skills/architect` | pstack | Calls first, a fixed page, and always a stop for the user |
| `skills/arena`, `interrogate` | pstack | Two models, no settings sheet |
| `skills/arena/engineers/` | Ours. Each profile names its sources | New |
| `skills/rfc` | Ours, with rules from published practice: [Squarespace](https://engineering.squarespace.com/blog/2019/the-power-of-yes-if) for "yes, if", [RFC 7282](https://www.rfc-editor.org/rfc/rfc7282.html) for objections that count more than votes, [Amazon](https://www.sec.gov/Archives/edgar/data/1018724/000119312516530910/d168744dex991.htm) for one-way doors, [Google](https://www.industrialempathy.com/posts/design-docs-at-google/) for options with their price | New. The ready check has no source |
| `skills/how`, `why`, `blast-radius`, `correct`, `unslop`, `technical-writing`, `create-verification-skill`, `maintain-verification-skill` | pstack | Text for other agents removed |
| `skills/deslop` | cursor-team-kit | No |
| `skills/thermo-nuclear-code-quality-review` | thermos | Names only |
| `skills/rpi` | HumanLayer skills | Notes in `.shaztack/`, our agent names, no offer to open an editor |
| `agents/worker.md` | Ours. The rule of a worker with a complete brief is from pstack | New |
| `agents/thermo-nuclear-code-quality-review-subagent.md` | thermos | Names only |
| `agents/codebase-*.md`, `outline-implementer-agent.md`, `web-search-researcher.md` | HumanLayer skills | No |
| `skills/less-comments` | pstack `no-comments` and its agent `comment-sicko` | Written again: a comment that says why may stay, one agent, and a script checks the length |
| `skills/frontend` | kuli-code, by the author of shaztack, with ideas from [palletism](https://palletism.art), [mattpocock/skills](https://github.com/mattpocock/skills), [responsive-craft](https://github.com/kylezantos/responsive-craft), [web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines) and [pixelslop](https://www.npmjs.com/package/pixelslop). Each reference names its sources | Its parts belong to the steps of `go`, and the look is on the page that the user approves |
| `skills/diagram` | Ours, from the earlier skill `ascii-explainer` of the author | Shorter, same detail for each option, no fixed answer format |
| `skills/kb`, `skills/troubleshoot`, `scripts/` | Ours. The method of `troubleshoot` is from the earlier skills of the author | New |
| `benchmark/` | kuli-code, by the author of shaztack | Sides for `rpi` and shaztack in place of kuli-code, medium effort, strict steps, removes containers of a dead run |

A part that is not in this table is written for shaztack.
