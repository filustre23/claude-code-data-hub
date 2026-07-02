# CLAUDE.md

Centralized hub for the data team's Claude Code agents, skills, and hooks. Python 3.13 + `uv`.

## Setup

1. Fork & clone, then `ln -sf ../../hooks/check_no_secrets.sh .git/hooks/pre-commit`.
2. Launch `claude` from this directory. The `SessionStart` hook runs `git pull`, first-time-init, and `uv sync`.
3. Run `/setup-init` to configure your environment, or create `.claude/settings.local.json` (gitignored) with `permissions.additionalDirectories` pointing at your project folders.
4. Always launch Claude from this repo so skills and hooks load.
5. Install the auto-updating doc mirrors (one-time, per machine):
   - `/livedocs` — stack docs (dbt, BigQuery, Claude Code, more): `curl -fsSL https://raw.githubusercontent.com/filustre23/data-live-docs/main/install.sh | bash`
   - `/docs` — Claude Code official docs (ericbuess mirror): `curl -fsSL https://raw.githubusercontent.com/ericbuess/claude-code-docs/main/install.sh | bash`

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

24 skills in `.claude/skills/`, prefixed by domain (`connection-`, `data-`, `dbt-`, `looker-`, `model-`, `setup-`, `workflow-`). Plus `/retrieve-memory` and `/save-memory`. See `docs/skills.md`.

## Memory

Two-tier (personal + shared). `/retrieve-memory <project>` and `/save-memory <project>`. SessionEnd hook proposes append-only diffs. See `docs/memory.md`.

## External Services

See `docs/external-services.md` for auth and MCP server setup.

## Commands

- `uv add <package>` — add dependency
- `uv sync` — sync env

## Reference

Files below are imported on demand (not loaded eagerly) — see Anthropic's CLAUDE.md `@`-import support:

- @docs/orchestration.md — sub-agent protocol, leader/reporter/error-coordinator
- @docs/skills.md — skill discovery and prefix conventions
- @docs/memory.md — two-tier memory model, consolidation hook
- @docs/external-services.md — auth + MCP servers
