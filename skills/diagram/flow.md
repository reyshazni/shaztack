# System flow

For a request that crosses clusters, services or teams.

## Layout

- Main path runs top to bottom on the left. Number each hop: `1. HTTPS`.
- A service that the path calls sits to the right, with one arrow out and one arrow back.
- Background calls run on a separate line on the right. Give them letters: `A. get keys :443`.
- Each cluster or system is an outer box. Put its real name and owner in the top border.
- Each hop label names the protocol and port. Write only what a source confirms.
- Mark what does not exist yet with `[new]`.
- Put a routing rule or policy inside the component that applies it, not in its own box.
- Last line is the legend.

## Example

```
┌─ user in a browser ──────────────────────────────────────────────┐
│ https://app.example.com/                                         │
└─────┬────────────────────────────────────────────────────────────┘
      │  1. HTTPS :443
┌─────┼─ cluster-a (Team A) ───────────────────────────────────────┐
│     ▼                                                            │
│  ┌─ gateway ─────────────────┐        ┌─ auth ────────────────┐  │
│  │ route rule for /app [new] ├── 2 ──▶│ verify JWT            │  │
│  │ calls auth first          │◀── 3 ──┤ 200, else 403         │  │
│  └──┬────────────────────────┘        └───────────┬───────────┘  │
│     │  4. HTTP :80, only after 200                │              │
│     ▼                                             │              │
│  ┌─ app pod ─────────────────┐                    │              │
│  │ serves /app               │                    │              │
│  └───────────────────────────┘                    │              │
└───────────────────────────────────────────────────┼──────────────┘
                                                    │ A. get keys :443
                                                    ▼
┌─ identity provider (external) ───────────────────────────────────┐
│ publishes public keys                                            │
└──────────────────────────────────────────────────────────────────┘
  1 to 4: every request.  A: background.  [new]: does not exist yet.
```
