# Project memory

Context that should survive across Claude Code sessions. Two tiers:

| Tier | Path | Git | Use for |
|---|---|---|---|
| **Shared** | `memory/<project>/PROJECT.md` (this dir) | Committed | Team-wide context — architecture, key models, gotchas, contacts |
| **Personal** | `$PERSONAL_MEMORY_DIR/<project>/PROJECT.md` (default `~/Documents/memory`) | Outside the repo | Personal preferences, sensitive notes, anything that shouldn't be shared |

## Loading

`/load-memory` lists every project across both tiers and loads the ones you pick.

Memory is **opt-in**. A `SessionStart` hook counts the available files and reports the
number; it never loads them. Nothing enters context until you ask for it, which is the
whole point — a hub that silently replayed every project's history into every session
would be worse than having no memory at all.

`autoMemoryEnabled` is `false` for the same reason.

## Writing

Ask the session to save memory when something is worth keeping. It will ask which tier —
default to personal, and promote to shared only when the whole team benefits. Memory files
are created only when you explicitly ask for one.

Append, don't rewrite. Memory is a chronological log; corrections append with a date
marker rather than editing the history out.

## Sensitive data

Shared memory is committed to a public repository. Never put credentials, customer
identifiers, or personal data of any kind into `memory/` — that content belongs in the
personal tier, which lives outside the repo. When in doubt, personal.

## Conventions

- One directory per project. Subprojects get their own directory with multi-file context.
- `PROJECT.md` is the index; other `.md` files in the directory load alongside it. Split
  when one file gets unwieldy.
- New projects start from [`TEMPLATE.md`](TEMPLATE.md).
- Read the relevant project's memory before starting work on that project.
