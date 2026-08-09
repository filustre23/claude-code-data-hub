# Knowledge architecture: hub ↔ data-team-knowledge

Domain knowledge is deliberately **not** in this repo. It lives in
[data-team-knowledge](https://github.com/filustre23/data-team-knowledge), an
[OKF](https://github.com/GoogleCloudPlatform/knowledge-catalog/tree/main/okf) bundle
cloned as a sibling directory. The hub owns *behavior* (agents, skills, hooks,
policy); the knowledge repo owns *facts* (rules, models, landmines, glossary).

## How routing works

```
claude-code-data-hub/                      data-team-knowledge/
  CLAUDE.md ── @../data-team-knowledge/index.md ──► index.md          (auto-loaded, ~20 lines)
  .claude/skills/knowledge-lookup/                    ├─ claims-analytics/index.md   (on demand)
  .claude/settings.json                               │    └─ timely-filing-gate.md  (per task)
    └─ additionalDirectories:                         ├─ platform/index.md
       ["../data-team-knowledge"]                     └─ semantic-layer/  (decommissioned marker)
```

Three levels of progressive disclosure:

1. **Session start** — `CLAUDE.md` `@`-imports only the bundle's top-level `index.md`,
   a routing table mapping each domain to a "load this when…" description. Context
   cost: ~20 lines. No SessionStart hook, no sync job — the import resolves against
   the sibling clone, and `additionalDirectories` in `.claude/settings.json` lets the
   session Read/Grep it without prompts.
2. **Per task** — the agent follows the routing table to a domain `index.md`, then
   opens only the 1–3 concepts (30–80 lines each) the task needs.
3. **Targeted lookup** — `/knowledge-lookup <topic>` greps frontmatter
   (`title`/`description`/`tags`) across the bundle and loads the top matches.
   Decommissioned content (e.g. `semantic-layer/`) surfaces only as a
   `status: decommissioned` marker, so lookups steer away from it.

## Why a separate repo

- **Different change cadence and audience.** Knowledge changes when the business
  changes; the hub changes when the tooling changes. Analysts can PR a concept without
  touching agent plumbing.
- **Multiple consumers.** Any repo or agent can adopt the bundle by importing one
  index file. The bundle's self-containment rule (knowledge never links back to a
  consumer) is enforced by its CI validator, which also fails missing frontmatter,
  duplicate concepts, broken links, and concepts no index routes to.
- **Context discipline is structural, not aspirational.** Because only the index is
  imported, bulk-loading the bundle requires deliberately violating CLAUDE.md — the
  default path is always index → domain → concept.

## Division of authority

| Question | Answer lives in |
|---|---|
| "How should the agent behave?" (write safety, output policy) | Hub `CLAUDE.md` — always wins |
| "What is true about our systems?" (rules, taxonomies, landmines) | Knowledge bundle |
| "What does the code actually do?" | The source repo (e.g. dbt) — when bundle and code disagree, code wins and the bundle gets fixed |
