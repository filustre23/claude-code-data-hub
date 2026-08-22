# Data Claude Hub

A Claude Code **skill hub** for data practitioners: 51 skills, a few safety hooks, and a
routing table into a sibling knowledge bundle. Launch Claude from this repo and work on
your own projects via `additionalDirectories`.

There are no custom sub-agent definitions here. The session does the work itself — skills
tell it *how*, the knowledge bundle tells it *what's true*, and Claude Code's built-in
sub-agents (`Explore`, `Plan`, `general-purpose`) get spawned when a task needs broad
research kept out of the main context. That is the whole architecture.

## Context Discipline

A hub like this can easily poison every session by front-loading everything it knows.
This repo is built the opposite way: **the default state of everything is referenced,
not loaded** — the session starts near-empty and each token has to be earned by an
actual task.

What the main session holds at startup: `CLAUDE.md`, one ~20-line knowledge index, and
one-line skill descriptions. Everything else is a pointer.

- **Exactly one eager import.** `CLAUDE.md` `@`-imports only the knowledge bundle's
  top-level `index.md` — a routing table, not content. Domain indexes load when a task
  follows a route; concepts (30–80 lines each) load one at a time after that. Dead
  knowledge stays marked, not loaded — decommissioned content (see the bundle's
  `semantic-layer/` marker) collapses to a `status: decommissioned` stub, so agents
  stop suggesting it at zero context cost.
- **Skills are one-line ads until invoked.** At startup the model sees each skill's
  `name` and `description` frontmatter only — that's why CI fails any `SKILL.md` missing
  them. The body loads when the skill is invoked, and heavier material lives in
  `references/` files inside the skill directory, loaded later still (see
  `looker-*-conventions` for the pattern).
- **Fan-out happens in someone else's window.** When a question means sweeping fifty
  files, the session delegates to a built-in `Explore` sub-agent, which reads in its own
  context and returns a conclusion. A fifty-file investigation costs the main thread a
  paragraph.
- **Docs are pointers.** The Reference list in `CLAUDE.md` is plain paths, opened on
  demand — deliberately *not* `@`-imported, since `@`-imports load eagerly.
- **Memory is opt-in.** `autoMemoryEnabled: false`; a `SessionStart` hook counts available
  project memories and reports the number. `/load-memory` loads the ones you pick, when
  you ask.
- **Hooks run out-of-band.** Session-start work (git pull, `uv sync`, init checks) happens
  in shell; successful hook output goes to logs, not into the conversation.
- **The statusline keeps you honest.** It shows context used/remaining, so bloat is
  visible the moment it starts instead of when the session degrades.

The test of the design: ask one domain question and watch what loads — the index was
already there, one domain index, one or two concepts. Everything else stayed on disk.

## How Knowledge Stays Current

Context discipline only pays off if what loads is *true*. The knowledge bundle stays
fresh through two lanes into the same gate — humans editing what they touch, and a
sync agent sweeping the sources of drift — with CI and a human review between every
change and `main`:

```
                     the sync agent's periodic sweep
  ┌────────────────────────────────────────────────────────────────┐
  │  dbt repo                BigQuery                 merged PRs / │
  │  model changes since     INFORMATION_SCHEMA       tickets since│
  │  the last sweep          schema probes (hashed)   the last     │
  │                          vs the stored state      sweep        │
  └───────────────┬─────────────────┬────────────────────┬─────────┘
                  └─────────────────┼────────────────────┘
                                    ▼
                     anything drift? draft concepts from
                     the evidence — every draft carries
                     status: draft, generated:, sources:
       humans                       │
  add / fix / "prune                │
  as you touch"                     │
        │ PR                        │ weekly PR
        ▼                           ▼
  ┌──────────────────────────────────────────────────────┐
  │       CI — data-team-knowledge validate_okf.py       │
  │  frontmatter · known types · duplicate type+title    │
  │  broken relative links · orphaned concepts           │
  └──────────────────────────┬───────────────────────────┘
                             │ human review + merge
                             │ (drafts promoted: drop `draft`,
                             │  add `verified:` — never self-verified)
                             ▼
                data-team-knowledge  main
                             │ git pull in the sibling clone
                             ▼
        hub sessions @-import index.md → read fresh concepts
```

The sweep never merges its own work: the agent's ceiling is *opening* the weekly PR,
and its drafts are quarantined by `status: draft` until a human promotes them. Dead
knowledge exits the same way it entered — marked `status: decommissioned` in a PR, so
agents stop suggesting it while history stays in git. The bundle side of this loop
(concept anatomy, provenance fields, the validator) is documented in
[data-team-knowledge's README](https://github.com/filustre23/data-team-knowledge#how-knowledge-stays-current),
and the sweep's two LLM prompts — the per-concept staleness review and the
new-concept drafting pass — are versioned in the bundle's
[`tools/sync-agent/`](https://github.com/filustre23/data-team-knowledge/tree/main/tools/sync-agent).

## Anatomy of a Concept

What actually enters a session when knowledge loads — one file per concept, formatted
so the session can judge it from a grep hit and read it in one gulp:

```
../data-team-knowledge/claims-analytics/timely-filing-gate.md
┌──────────────────────────────────────────────────┐
│ ---                                              │
│ type: Business Rule    ← one of the known types  │ ─┐
│ title: Timely-filing gate                        │  │ the grep surface —
│ description: one sentence to judge relevance     │  │ /knowledge-lookup
│ tags: [eligibility, denial]                      │  │ matches here without
│ timestamp: 2026-08-05  ← last substantive update │  │ opening the file
│ status: active                                   │ ─┘
│ ---                                              │
│                                                  │
│ # Timely-filing gate                             │ ─┐
│                                                  │  │ the payload —
│ 30–80 lines: the rule, its exceptions, the       │  │ small enough that
│ landmines, cross-linked with relative links:     │  │ opening the wrong
│ [denial-taxonomy](denial-taxonomy.md)            │  │ concept costs ~nothing
│                                                  │ ─┘
└──────────────────────────────────────────────────┘
        ▲
        └─ routed from claims-analytics/index.md — a "load this when…"
           row per concept; the bundle's validator fails any file
           no index routes to
```

This shape is what makes the Context Discipline numbers work: the frontmatter lets
`/knowledge-lookup` shortlist concepts without loading them, and the 30–80-line payload
keeps every wrong guess cheap. Authoring rules live in the bundle's
[CONVENTIONS.md](https://github.com/filustre23/data-team-knowledge/blob/main/CONVENTIONS.md).

## Quick Start

1. Clone the repo and `cd` into it
2. Run `ln -sf ../../hooks/check_no_secrets.sh .git/hooks/pre-commit`
3. Clone the knowledge bundle next to it: `git clone https://github.com/filustre23/data-team-knowledge ../data-team-knowledge` (see `docs/knowledge.md`)
4. Launch `claude`
5. Approve the shared hooks when prompted
6. Run `/setup-init` — the interactive wizard configures your project directories and
   service authentication. `/setup-health-check` diagnoses everything at once later.

## Mental Model

```
┌─────────────────────────────────────────────────────────────────┐
│   YOU (the human)                                               │
│   $ claude                                                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│   THE SESSION (main Claude)                                     │
│                                                                 │
│   Reads CLAUDE.md, settings.json, and the knowledge index at    │
│   startup. Routes each task to the right skill and the right    │
│   knowledge concepts, and does the work directly.               │
└──────┬────────────────┬─────────────────────┬───────────────────┘
       │ invokes        │ reads on demand     │ spawns for fan-out
       ▼                ▼                     ▼
┌──────────────┐  ┌──────────────────┐  ┌──────────────────────┐
│  SKILLS      │  │ KNOWLEDGE BUNDLE │  │ BUILT-IN SUB-AGENTS  │
│              │  │                  │  │                      │
│ .claude/     │  │ ../data-team-    │  │ Explore / Plan /     │
│  skills/     │  │  knowledge/      │  │ general-purpose      │
│  */SKILL.md  │  │                  │  │                      │
│              │  │ Domain facts:    │  │ Read in their own    │
│ Playbooks:   │  │ rules, models,   │  │ context, return a    │
│ how to run a │  │ landmines,       │  │ conclusion — not a   │
│ review, test │  │ glossary. Index  │  │ file dump.           │
│ a model,     │  │ auto-loads;      │  │                      │
│ query a      │  │ concepts load    │  │ No custom AGENT.md   │
│ service.     │  │ per task.        │  │ definitions here.    │
└──────────────┘  └──────────────────┘  └──────────────────────┘
```

### Key distinctions

```
Skill vs Knowledge
├── Skill     = HOW to do the work (a playbook, invocable as /command)
└── Knowledge = WHAT is true about the domain (facts, rules, landmines)

Session vs Built-in sub-agents
├── Session   = the main Claude you're talking to; does most work itself
└── Sub-agent = spawned for parallel research or isolated exploration,
                using Claude Code's built-in types — never a custom definition
```

### What lives where

```
.claude/
├── skills/
│   └── <prefix>-<name>/SKILL.md   ← Skill definitions (slash commands)
├── rules/                         ← Authoring conventions, path-scoped
│   └── skills.md  hooks.md  memory.md
├── settings.json                  ← Shared settings (hooks, statusLine)
└── settings.local.json            ← Personal settings (additionalDirectories, env)

hooks/                             ← Safety and setup hooks
config/                            ← Local connection config (gitignored)
memory/<project>/PROJECT.md        ← Shared project memory (committed)
mcp_servers/looker-mcp/            ← In-repo Looker MCP server
scripts/                           ← Helpers the skills shell out to
docs/                              ← knowledge.md, services.md, mcp.md

../data-team-knowledge/            ← Sibling repo: domain knowledge (OKF bundle).
                                     CLAUDE.md @-imports its index.md at session
                                     start; concepts load on demand.
$PERSONAL_MEMORY_DIR/              ← Personal memory, outside the repo
~/.claude/skills/                  ← Your own personal skills
```

## The skills

Every skill is a directory under `.claude/skills/` containing a `SKILL.md` with `name`
and `description` frontmatter. The directory name is the slash command.

| Prefix | What it covers |
|---|---|
| `connection-` (17) | External services: BigQuery, Snowflake, SQL Server, FHIR, S3, GitHub, GitLab, Linear, Looker, Atlassian, Zephyr, SharePoint, Smartsheet, Outlook, Teams, Power BI, Langfuse |
| `model-` (8) | Transformation models: explain, document, research, scaffold, run, lineage, metrics, dev testing |
| `data-` (4) | Query and explore: run a query, EDA, browse the catalog, check freshness |
| `workflow-` (4) | PR/MR review, release notes, pipeline troubleshooting, notebook scaffolding |
| `dbt-` (3) | dbt run/admin, plus the binding `dbt-sql-conventions` style guide |
| `looker-` (2) | Binding LookML and dashboard conventions, applied through the Looker MCP |
| `setup-` (2) | Interactive setup wizard, and a full environment health check |
| `audit-` (2) | Audit a record's decision timeline from an SCD Type 2 history table — single and cohort |

Plus standalone skills: `/knowledge-lookup`, `/load-memory`, `/tracker-lookup`,
`/pipeline-health-check`, `/review-data-change`, `/mcp-gateway-develop`,
`/cloudrun-ai-agent-new`, `/generate-ai-usage-report`, `/allow-globally`.

A few are worth calling out because they encode a discipline rather than a procedure:

- **`/audit-record-history`** — when a pipeline records a decision, the decision lives in
  the history table and *nowhere else*. Every other column that looks like a reason is an
  upstream signal, and they routinely disagree. The skill forces the two apart in the
  output so nobody conflates them again.
- **`/review-data-change`** — an end-to-end change review producing a diff, a row-count
  delta, a downstream impact map, and a verdict, with a cleanup manifest written *before*
  any temp resource is created so a mid-run failure doesn't leak.
- **`/model-test-dev`** — read prod sources, write to a dev project under a branch-scoped
  prefix. Shipping is merging, never a local run.
- **`/pipeline-health-check`** — read-only. Reports status, never fixes anything, and
  treats "no runs today" as a finding, because silence is not health.

## How tasks flow

**Simple** — *"explain the orders model"*: the session matches `/model-explain`, detects
dbt and your warehouse from `profiles.yml`, reads the model and its upstream refs, and
returns a plain-English explanation.

**Direct** — *"revenue by month for the last 12 months"*: the session detects the
warehouse, reads schemas to find the right tables, writes and runs the SQL, and returns
results plus the query for reuse.

**Complex** — *"the orders model hasn't refreshed in 3 days, figure out why and fix it"*:
the session plans the work, runs `/data-check-freshness`,
`/workflow-troubleshoot-pipeline`, and `/model-research` in parallel via built-in
`Explore` sub-agents where the research is broad, applies the fix with the diagnosis in
hand, and reports the root cause, what changed, and a verification checklist.

Domain-heavy tasks additionally pull the relevant knowledge-bundle concepts before
touching decisioning logic.

## Safety

Three hooks enforce what documentation alone can't:

- `bash_safety_guard.sh` (`PreToolUse`) blocks force pushes, hard resets, recursive cloud
  deletes, and destructive DDL that doesn't explicitly name a non-prod target.
- `block_analysis_writes.sh` (`PreToolUse`) keeps reports, CSVs, and logs out of this repo
  — analysis belongs in your own directory.
- `check_no_secrets.sh` runs as a pre-commit hook, and CI repeats the scan.

Nothing in this repo holds a credential. Skills read them from your own CLI session, your
environment, or a secret manager that authorizes you specifically — so access control
lives in the service's IAM, not in a file. See `docs/services.md`.

## Contributing

Skills are the point of this repo — a new one is a directory and a `SKILL.md`. Read
`.claude/rules/skills.md` first; it auto-applies when you edit anything under
`.claude/skills/`. CI validates frontmatter, service declarations, and shell scripts:

```bash
bash tests/test_frontmatter.sh     # name/description frontmatter on every skill
bash tests/test_integrity.sh       # hook, script, and service wiring
bash tests/test_listing_budget.sh  # the startup skill listing still fits its budget
```

Skills that encode a discipline, or that must refuse something, also carry an
`evals/evals.json` suite — see [`docs/evals.md`](docs/evals.md).
