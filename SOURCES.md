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
| `skills/go` | pstack, `poteto-mode` with 10 of its playbooks | Renamed |
| `skills/architect`, `arena`, `interrogate`, `how`, `why`, `blast-radius`, `correct` | pstack | No |
| `skills/no-comments`, `unslop`, `technical-writing`, `show-me-your-work` | pstack | No |
| `skills/create-verification-skill`, `maintain-verification-skill` | pstack | No |
| `skills/principle-*` | pstack, 18 of its principles | No |
| `skills/deslop` | cursor-team-kit | No |
| `skills/thermo-nuclear-code-quality-review` | thermos | No |
| `skills/rpi` | HumanLayer skills | No |
| `agents/poteto-agent.md`, `comment-sicko.md` | pstack | No |
| `agents/thermo-nuclear-code-quality-review-subagent.md` | thermos | No |
| `agents/codebase-*.md`, `outline-implementer-agent.md`, `web-search-researcher.md` | HumanLayer skills | No |
| `benchmark/` | kuli-code, by the author of shaztack | A side for `rpi`, medium effort |

A part that is not in this table is written for shaztack.
