# CLAUDE.md

Centralized hub for the data team's Claude Code agents, skills, and hooks. Python 3.13 + `uv`.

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
- **Transformation**: `dbt_project.yml`
- **Warehouse**: `bigquery` / `snowflake` from `profiles.yml` (migrating Snowflake → BigQuery)
- **CI/CD**: `.github/workflows/`

## Agents

`leader` (orchestrator), `results-reporter` (synthesizer), `error-coordinator` (rollback owner), plus domain specialists (`data-engineer`, `data-scientist`, `analytics-engineer`, `data-analyst`, `bi-developer`). See `docs/orchestration.md` for the orchestration protocol.

## Skills

28 skills in `.claude/skills/`, prefixed by domain (`connection-`, `data-`, `dbt-`, `looker-`, `model-`, `setup-`, `workflow-`). Plus `/knowledge-lookup`, `/retrieve-memory`, and `/save-memory`. See `docs/skills.md`. Conventions skills (`dbt-sql-conventions`, `looker-*-conventions`) are binding for the matching agents — the analytics-engineer preloads `dbt-sql-conventions` via its `skills` frontmatter.

## Memory

Two-tier (personal + shared). `/retrieve-memory <project>` and `/save-memory <project>`. SessionEnd hook proposes append-only diffs. See `docs/memory.md`.

## Output Policy

**Analysis output (reports, CSVs, logs) must NOT be written to this repo.** Write to
`~/Documents/analysis/<project>/` or `/tmp/`. A `PreToolUse` hook
(`hooks/block_analysis_writes.sh`) blocks `validation_*`, `*_report.*`, `*_results.*`,
`analysis_*`, `*.log` in this repo.

## Bash Timeout

Use `timeout: 600000` (10 min) for any DB query or data export (`bq query`, `dbt run`,
query scripts).

## Compaction

Preserve: the task list, file paths being modified, and warehouse routing decisions
(BigQuery vs Snowflake, and which tenant/dataset).

## External Services

See `docs/external-services.md` for auth and MCP server setup.

## Commands

- `uv add <package>` — add dependency
- `uv sync` — sync env

## Reference

Open these on demand — they are deliberately **not** `@`-imported (`@`-imports load
eagerly at session start; the only eager import here is the knowledge index above):

- `docs/orchestration.md` — sub-agent protocol, leader/reporter/error-coordinator
- `docs/knowledge.md` — the two-repo knowledge architecture (hub ↔ data-team-knowledge)
- `docs/skills.md` — skill discovery and prefix conventions
- `docs/memory.md` — two-tier memory model, consolidation hook
- `docs/external-services.md` — auth + MCP servers
