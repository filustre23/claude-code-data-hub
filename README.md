# Data Claude Hub

Centralized Claude Code launchpad for data practitioners. Launch Claude from this repo and work on your projects via `additionalDirectories`.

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
  name and first-line description only — that's why CI fails any `SKILL.md` that
  doesn't open with a plain-text description. The body loads when the skill is
  invoked, and heavier material lives in `references/` files inside the skill dir,
  loaded later still (see `looker-*-conventions` for the pattern).
- **Agents read in their own windows.** `AGENT.md` prompts never enter the main
  session. Sub-agents do the file-dump work — reading schemas, logs, query results —
  inside their own context and return conclusions, so a 50-file investigation costs
  the main thread a paragraph (see Orchestration Flow below).
- **Docs are pointers.** The Reference list in `CLAUDE.md` is plain paths, opened on
  demand — deliberately *not* `@`-imported, since `@`-imports load eagerly.
- **Memory is opt-in.** `autoMemoryEnabled: false`; `/retrieve-memory <project>` loads
  one project's file when you ask, not every project's history always.
- **Hooks run out-of-band.** Session-start work (git pull, `uv sync`, init checks)
  happens in shell; successful hook output goes to logs, not into the conversation.
- **The statusline keeps you honest.** It shows context used/remaining, so bloat is
  visible the moment it starts instead of when the session degrades.

The test of the design: ask one claims question and watch what loads — the index was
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
6. Run `/setup-init` — the interactive wizard will configure your project directories and service authentication (BigQuery, GitHub, Linear, Snowflake)

## Mental Model

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   YOU (the human)                                               │
│   $ claude                                                      │
│                                                                 │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   AGENT (the main Claude session)                               │
│                                                                 │
│   This is what you're talking to. It reads CLAUDE.md,           │
│   settings.json, and memory on startup. It has full access      │
│   to tools (Read, Edit, Write, Bash, Glob, Grep, etc).          │
│                                                                 │
│   It can do work directly, or delegate to sub-agents.           │
│                                                                 │
└───────┬──────────────────────┬──────────────────────────────────┘
        │                      │
        │ spawns               │ invokes directly
        ▼                      ▼
┌─────────────────────┐    ┌──────────────────────────────────────────┐
│                     │    │                                          │
│  SUB-AGENTS         │    │  SKILLS (slash commands)                 │
│                     │    │                                          │
│  .claude/agents/    │    │  .claude/skills/*/SKILL.md               │
│    */AGENT.md       │    │                                          │
│                     │    │  The agent can invoke skills directly    │
│  Autonomous         │    │  (e.g. /model-research) without needing  │
│  workers that       │    │  a sub-agent for simple tasks.           │
│  the agent          │    │                                          │
│  delegates to.      │    └──────────────────────────────────────────┘
│                     │
│  Each has:          │
│  • a name           │
│  • a model          │
│  • tools            │
│  • a prompt         │
│                     │
└─────────┬───────────┘
          │
          │ sub-agents discover and use
          ▼
┌────────────────────────────────────────────────────────────────┐
│                                                                │
│  SKILLS (again — but now used by sub-agents)                   │
│                                                                │
│  .claude/skills/*/SKILL.md                                     │
│                                                                │
│  Sub-agents read this directory at runtime to find the right   │
│  playbook for their task. Skills are reusable instructions     │
│  that any sub-agent can follow.                                │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

### Key Distinctions

```
Agent vs Sub-agent
├── Agent = the main Claude session you're talking to
└── Sub-agent = a spawned worker process with its own context
    └── defined in .claude/agents/*/AGENT.md
    └── has its own model, tools, and prompt
    └── runs autonomously, returns results to the agent

Sub-agent vs Skill
├── Sub-agent = WHO does the work (an autonomous actor)
└── Skill = HOW to do the work (a playbook / instructions)
    └── a sub-agent reads a skill to know what steps to follow
    └── skills are reusable across any sub-agent

Sub-agent types vs Sub-agent definitions
├── Types = built-in Claude Code types (general-purpose, Explore, Plan)
│   └── determine the sub-agent's capabilities and tools
└── Definitions = .claude/agents/*/AGENT.md files
    └── provide domain knowledge, behavior, and specialized prompts
    └── run on top of a type
```

### What Lives Where

```
.claude/
├── agents/
│   └── <name>/AGENT.md      ← Sub-agent definitions (discovered dynamically)
├── skills/
│   └── <prefix>-<name>/SKILL.md  ← Skill definitions (slash commands)
├── settings.json            ← Shared settings (hooks, statusLine)
└── settings.local.json      ← Personal settings (additionalDirectories)

memory/
└── <project>/PROJECT.md     ← Shared project memory (committed)
hooks/                       ← Hook scripts (uv_auto_add.sh)

../data-team-knowledge/      ← Sibling repo: domain knowledge (OKF bundle).
                               CLAUDE.md @-imports its index.md at session start;
                               concepts load on demand. See docs/knowledge.md.
```

## Orchestration Flow

For complex or multi-step tasks, the agent uses orchestration:

```
You → Agent → spawns leader sub-agent
                → leader creates plan
                → agent presents plan to you
                → you approve
                → agent spawns worker sub-agents (parallel/sequential)
                → each worker discovers its own skill
                → agent spawns results-reporter sub-agent
                → compiled results → you
```

For simple tasks, the agent skips orchestration:

```
You → Agent → invokes skill directly (or spawns 1 sub-agent) → response
```

## Examples

### Simple Task (skips orchestration)

> **User**: "research the patient_model in ehr-source"

```
User: "research the patient_model in ehr-source"
  │
  ▼
Agent loads memory/ehr-source/PROJECT.md for project context
  → reads .claude/skills/
  → matches /model-research
  → auto-detects dbt + BigQuery from profiles.yml
  → reads patient_model.sql + schema.yml + upstream refs
  │
  ▼
User gets structured model briefing:
  "patient_model is a core model in prod/models/core/ that
   consolidates the EHR platform patient demographics, insurance,
   and clinical history into a single analytics-ready table
   in the your-gcp-project BigQuery project..."
```

### Direct Work (agent does it itself)

> **User**: "show me claim counts by encounter type for tenant_a"

```
User: "claim counts by encounter type for tenant_a"
  │
  ▼
Agent loads memory/ehr-source/PROJECT.md
  → detects BigQuery your-gcp-project project, tenant_a target
  → reads model schemas to find encounter/claim tables
  → writes and runs SQL against tenant_a_staging via bq CLI
  │
  ▼
User gets formatted results + the SQL for future use
```

### Complex Task (full orchestration)

> **User**: "the tenant_a daily incremental run failed, figure out why and fix it"

```
User: "tenant_a daily incremental failed, fix it"
  │
  ▼
Agent loads memory/ehr-source/PROJECT.md
  → recognizes this is complex (research + action) → spawns leader sub-agent

━━━ STEP 1: LEADER (init) ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Leader classifies as Hybrid, creates execution plan:

  ## Execution Plan
  **Type**: Hybrid
  **Estimated sub-agents**: 4

  ### Phase 1: Diagnose [parallel]
  ├── Sub-agent 1.1: Freshness Check
  │   Type: Explore — check table freshness on tenant_a_staging.__TABLES__
  │
  ├── Sub-agent 1.2: GHA Troubleshooting
  │   Type: Explore — diagnose latest failure with gh run view --log-failed
  │
  └── Sub-agent 1.3: Model Research
      Type: Explore — research affected models in prod/models/

  ### Phase 2: Fix [sequential, depends on Phase 1]
  └── Sub-agent 2.1: Apply Fix
      Type: general-purpose — fix root cause

  ### Rollback Strategy
  - git checkout modified files if the fix makes things worse

Agent presents plan → User approves

━━━ STEP 2: EXECUTE ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Phase 1 runs in parallel:
  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
  │ /data-check-    │ │ /workflow-      │ │ /model-research │
  │  freshness      │ │  troubleshoot-  │ │                 │
  │ Queries         │ │  pipeline       │ │ Reads models in │
  │ tenant_a_       │ │ gh run view     │ │ prod/models/    │
  │ staging tables  │ │ --log-failed    │ │ core/ staging/  │
  │ for staleness   │ │ finds error     │ │ int/ production │
  └────────┬────────┘ └────────┬────────┘ └────────┬────────┘
           │                   │                   │
           └───────────────────┼───────────────────┘
                               ▼
Phase 2 runs sequentially:
  Sub-agent 2.1 reads Phase 1 results
  → Root cause: NULL handling bug in int_patient_level_conditions
  → Fixes the SQL, compiles with:
    dbt compile --select int_patient_level_conditions
    --target tenant_a --vars '{"context_id_filter": 67890}'

━━━ STEP 3: RESULTS REPORTER (done) ━━━━━━━━━━━━━━━━━━━━━━━━━━

  ## Research Summary
  - tenant_a daily incremental failed at int_patient_level_conditions
  - Root cause: NULL handling on optional diagnosis field
  - tenant_a_staging tables last updated during prior successful run

  ## What Was Done
  - [done] Fixed NULL coalesce in int_patient_level_conditions.sql
  - [done] Compiled successfully against tenant_a target

  ## Verification Checklist
  - [ ] Re-run dbt: dbt run --select int_patient_level_conditions+ --target tenant_a
  - [ ] Check downstream models refresh correctly
  - [ ] Verify row counts in tenant_a_staging tables
```

