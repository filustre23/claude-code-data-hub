---
name: model-test-dev
description: "Test model changes safely: read prod sources, build into a dev project under a branch prefix, run tests, and diff dev against prod before merge."
argument-hint: [selector] [--full-refresh] [--dry-run]
requires: [bigquery]
allowed-tools: Bash(dbt compile *) Bash(dbt ls *)
---

# Test model changes in dev

Build and validate a model change without ever writing to production. The shape is the
same in dbt and Dataform: **sources are pinned to prod, outputs are redirected to a dev
project under a branch-scoped name**, so a run reads real data and writes somewhere
disposable.

**Hard rules**

- A local run must never write to the production project. Prod is built by CI on merge to
  the default branch — shipping is merging, never a local run.
- One prefix per branch. The branch name becomes the output prefix so two people testing
  at once never collide, and cleanup is a single pattern match.
- Never delete anything outside the dev project.

## Instructions

### 1. Parse `$ARGUMENTS`

Model/action names or selectors, tags, flags (`--full-refresh`, `--dry-run`), an explicit
`--prefix`, and the project directory (defaults to the transformation repo in the cwd).

### 2. Confirm a feature branch

`git branch --show-current`. If it returns the default branch, stop — have the user
branch first. The branch name is the prefix, so building from `main` writes unprefixed
names into dev and clobbers whatever else is there.

### 3. Build into dev

**dbt** — a `dev` target in `profiles.yml` pointing at the dev project, with sources
still resolving to prod:

```bash
dbt build --target dev --select <model>+ [--full-refresh]
```

`dbt build` (not `dbt run`) so tests execute alongside the models.

**Dataform** — override the output database and table prefix for the run:

```
defaultDatabase: <dev-project>
tablePrefix:     <branch>_
```

so `<schema>.<table>` builds as `<dev-project>.<schema>.<branch>_<table>`.

Two things to watch:

- **Include dependencies.** Refs resolve to the prefixed dev names, so upstream models
  must exist in dev from the same run. Declared sources are exempt — they read prod
  directly.
- **Set the overrides in config, not on the CLI.** Some CLI versions map
  `--table-prefix` / `--schema-suffix` incorrectly (applying a prefix as a schema suffix,
  or ignoring the flag entirely) and you get a green run that wrote to the wrong place.
  Inject the overrides into the project config for the run and restore it afterwards.

Assertions/tests attached to the selected models run automatically and land under the
same prefix. A failure fails the run — report which assertion, and show its compiled
query.

### 4. Validate dev against prod

Use a 600000 ms Bash timeout. At minimum, per changed model:

- **Row count and key metrics:**
  ```sql
  select 'dev' as side, count(*) as rows from `<dev-project>.<schema>.<prefix>_<table>`
  union all
  select 'prod', count(*) from `<prod-project>.<schema>.<table>`
  ```
- **Grain check** on the dev table: `count(*)` = `count(distinct <primary key>)`. A change
  that silently fans out is the most common regression and row counts alone won't show it
  if you don't know the expected grain.
- **Schema diff**: compare columns and types on both sides.
- **Row-level diff** for logic changes: `except distinct` on the join keys, sample the
  differences, and explain which divergence is *intended* (that's the point of the change)
  versus unexpected drift. An unexplained row delta is a blocker, not a footnote.

### 5. Report

What was built (fully-qualified dev names), assertion/test results, the dev-vs-prod
comparison, and an explicit verdict on whether the change is safe to merge. When reviewing
the model logic itself, apply the checklist in
[dbt-sql-conventions](../dbt-sql-conventions/SKILL.md) — grain, fan-out, null and
date-sentinel handling.

### 6. Cleanup

When the branch merges or is abandoned — **ask before deleting**:

```sql
select table_schema, table_name
from `<dev-project>.<region>`.INFORMATION_SCHEMA.TABLES
where table_name like '<prefix>\_%'
```

then drop each. Only ever delete prefixed tables in the dev project.
