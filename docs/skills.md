# Skills

Skills live in `.claude/skills/` as slash commands. Each skill is a directory containing a `SKILL.md` file. The skill name = directory name = slash command (e.g. `connection-bigquery/SKILL.md` → `/connection-bigquery`).

## Prefix conventions

- `connection-` — External service access (BigQuery, Snowflake, GitHub, Linear, FHIR, Looker)
- `looker-` — Looker BI conventions (dashboards, LookML) applied through the Looker MCP
- `dbt-` — dbt operations (`dbt-run`, `dbt-admin`) and the binding `dbt-sql-conventions` style guide
- `data-` — Query and analyze data (EDA, run queries, check freshness, browse catalog)
- `model-` — Work on transformation models (explain, document, scaffold, run, research, lineage, metrics)
- `setup-` — Environment setup (init wizard)
- `workflow-` — Orchestration and workflows (notebooks, troubleshoot pipelines)

Three cross-cutting skills (`/knowledge-lookup`, `/retrieve-memory`, `/save-memory`) live at the root of `.claude/skills/` since they cross-cut all prefixes.

## Conventions skills

`dbt-sql-conventions` and `looker-*-conventions` are **binding style guides**, not
optional helpers: the matching agent must apply them to everything it writes or
reviews. The analytics-engineer preloads `dbt-sql-conventions` through its `skills`
frontmatter, so its Ten Rules are in context before any SQL is written; heavier
material stays in the skill's `references/` files, loaded per task.

## How sub-agents discover skills

Sub-agents discover and choose their own skills at runtime:

1. Read `.claude/skills/` to discover available skills.
2. Evaluate which skill(s) match the task at hand. The first line of each `SKILL.md` is a trigger phrase ("Use when user asks to ...") — match against that.
3. Follow the matching skill's instructions to execute the task.
4. If no existing skill fits the task:
   - Proceed with best judgment to complete the task.
   - Search online for well-regarded community skills (e.g., `awesome-claude-code-subagents`, `awesome-claude-code-toolkit`).
   - If a quality community skill is found and the task pattern is likely to recur, propose saving it to `.claude/skills/` for future use.
   - Only suggest saving skills that would genuinely smooth future workflows.

