# CLAUDE.md

A skill hub for data work in Claude Code: 51 skills, a handful of safety hooks, and a
routing table into a sibling knowledge bundle. Python 3.13 + `uv`.

**The session does the work itself.** There are no custom sub-agent definitions in this
repo — conventions live in skills, domain facts live in the knowledge bundle, and Claude
Code's built-in sub-agents (`Explore`, `Plan`, `general-purpose`) handle broad research
when a task needs file-dump work kept out of the main context.

## Setup

1. Fork & clone, then `ln -sf ../../hooks/check_no_secrets.sh .git/hooks/pre-commit`.
2. Clone the knowledge repo next to this one: `git clone https://github.com/filustre23/data-team-knowledge ../data-team-knowledge`.
3. Launch `claude` from this directory. The `SessionStart` hook runs `git pull`, first-time-init, and `uv sync`.
4. Run `/setup-init` to configure your environment, or create `.claude/settings.local.json` (gitignored) with `permissions.additionalDirectories` pointing at your project folders.
5. Always launch Claude from this repo so skills and hooks load.
6. Install the auto-updating doc mirrors (one-time, per machine):
   - `/livedocs` — stack docs (dbt, BigQuery, Claude Code, more): `curl -fsSL https://raw.githubusercontent.com/filustre23/data-live-docs/main/install.sh | bash`
   - `/docs` — Claude Code official docs (ericbuess mirror): `curl -fsSL https://raw.githubusercontent.com/ericbuess/claude-code-docs/main/install.sh | bash`

## Knowledge Base (sibling repo)

Domain knowledge lives in [data-team-knowledge](https://github.com/filustre23/data-team-knowledge) —
an OKF bundle (one markdown file per concept, YAML frontmatter), cloned as a **sibling
directory** of this repo (Setup step 2). The `@`-import below auto-loads its top-level
`index.md` (a ~20-line routing table) at session start — no hooks, no sync jobs.

Follow the routing table to a domain `index.md`, then **open only the concepts the task
needs** (Read/Grep under `../data-team-knowledge/`); never bulk-read the bundle.
Targeted lookup: `/knowledge-lookup <topic>`. Knowledge = facts about systems and rules;
behavioral policy (write safety, output rules) stays in this file and always wins over
bundle content. See `docs/knowledge.md` for the architecture.

@../data-team-knowledge/index.md

## Tenant Catalog

Optional: add `catalog/<tenant>.yml` files with structural metadata (GCP project, datasets, tables, grain/partitioning) and skills will use them as the first resolution step. Resolution order: catalog → dbt `profiles.yml` → ask user.

## Auto-Detection

- **Tenant**: `catalog/<tenant>.yml`
- **Transformation**: `dbt_project.yml`, or `dataform.json` / `workflow_settings.yaml`
- **Warehouse**: `bigquery` / `snowflake` from `profiles.yml`
- **CI/CD**: `.github/workflows/`, `.gitlab-ci.yml`

## Skills

51 skills in `.claude/skills/`, one directory each, invocable as `/<name>`. Prefixes group
them by domain: `connection-` (17 external services), `model-` (8), `data-` and
`workflow-` (4 each), `dbt-` (3), `setup-` and `looker-` (2 each), `audit-` (2), plus
standalone skills like `/knowledge-lookup`, `/load-memory`, `/tracker-lookup`,
`/pipeline-health-check`, and `/review-data-change`.

Authoring conventions are in `.claude/rules/skills.md` (auto-applies when editing
`.claude/skills/**`). Conventions skills — `dbt-sql-conventions`, `looker-*-conventions` —
are **binding style guides**, not optional helpers: load the matching one before writing
or reviewing SQL or LookML.

## Memory

Two-tier: shared (`memory/<project>/PROJECT.md`, committed) and personal
(`$PERSONAL_MEMORY_DIR`, default `~/Documents/memory`, outside the repo). Opt-in — a
`SessionStart` hook counts what's available and reports the number; `/load-memory` loads
what you pick. Never write credentials or personal data into shared memory. See
`.claude/rules/memory.md` and `memory/README.md`.

## Output Policy

**Analysis output (reports, CSVs, logs) must not be written to this repo.** Write to
`~/Documents/analysis/<project>/` or `/tmp/`. A `PreToolUse` hook
(`hooks/block_analysis_writes.sh`) blocks `validation_*`, `*_report.*`, `*_results.*`,
`analysis_*`, and `*.log` here.

## Write Safety

- **Prod is read-only** unless the user clearly intends a change. Run
  `INSERT`/`UPDATE`/`DELETE`/`CREATE`/`ALTER`/`DROP`/`TRUNCATE` only against a non-prod
  environment, named explicitly by the user — never inferred.
- Local transformation runs read prod sources but **write to a dev project under a
  branch-scoped prefix** (`/model-test-dev`). Prod is built by CI on merge, never by a
  local run.
- `hooks/bash_safety_guard.sh` blocks force pushes, hard resets, recursive cloud deletes,
  and destructive DDL that doesn't name a non-prod target.
- `hooks/block_prod_ddl.sh` additionally guards the named production datasets listed in
  the script, and blocks a bare `DELETE FROM` with no `WHERE`. Add your prod datasets
  there.

## Bash Timeout

Use `timeout: 600000` (10 min) for any warehouse query, data export, or model build.

## Compaction

Preserve: the task list, file paths being modified, and warehouse routing decisions
(BigQuery vs Snowflake, and which tenant/dataset).

## Commands

- `uv add <package>` / `uv sync`
- `bash tests/test_frontmatter.sh` / `bash tests/test_integrity.sh` / `bash tests/test_listing_budget.sh`

## Reference

Open these on demand — they are deliberately **not** `@`-imported (`@`-imports load
eagerly at session start; the only eager import here is the knowledge index above):

- `docs/knowledge.md` — the two-repo knowledge architecture (hub ↔ data-team-knowledge)
- `docs/services.md` — external-service auth and the secrets policy
- `docs/mcp.md` — MCP servers, why they're opt-in, and how to enable them
- `docs/evals.md` — how to test that a skill triggers and produces the right output
- `.claude/rules/` — authoring conventions for skills, hooks, and memory
