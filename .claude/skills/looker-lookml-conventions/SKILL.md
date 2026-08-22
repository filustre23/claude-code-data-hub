---
name: looker-lookml-conventions
description: "Use when the user asks to add a dimension, add a measure, write a LookML view, create a dimension_group, write a ratio measure, or modify any .view.lkml or .model.lkml file."
requires: [looker]
---

Apply LookML best practices when writing or reviewing LookML fields, dimensions, measures, dimension_groups, explores, and joins in your LookML repository.

# LookML Conventions

## Instructions

**Before anything else:** read `memory/looker-platform/MEMORY.md` (if your hub has one) — team memory that carries the directory layout, explore catalog, key business entities (encounters, providers, appointments, facilities, invoices), and known gotchas for the looker-platform repo. This skill applies to your LookML repository.

1. **Identify what's being written** — dimension, dimension_group, measure, field set, or join — and read the matching reference file under `references/` for the canonical pattern.
2. **Apply the always-required attributes** on every field: `view_label`, `group_label`, `description`, explicit `type`, `sql`. Measures additionally need `value_format_name`.
3. **Cross-check against "What NOT to Do"** below before finalizing.
4. **Use `$ARGUMENTS`** for the view name or field type the user is working on.

## Project context

- **BigQuery project**: `your-gcp-project`
- **Connection**: `analytics`
- **Caching**: 1-hour datagroup `analytics_default_datagroup` (applied to every explore via `persist_with`)
- **Source tables**: `your-gcp-project.curated_*` datasets (produced by dbt)
- **View files**: `views/` organized by domain (`patients/`, `providers/`, `facilities/`, `billing/`, `reporting/`, `communications/`, `clickstream/`)
- **Model file**: `models/analytics.model.lkml`

## Reference index

| File | What's in it |
|---|---|
| [`references/view-label-taxonomy.md`](references/view-label-taxonomy.md) | The two-level `view_label` + `group_label` taxonomy and the standard values per view |
| [`references/date-patterns.md`](references/date-patterns.md) | `dimension_group` patterns for date and timestamp columns (timeframes, `convert_tz`, `datatype`) |
| [`references/field-patterns.md`](references/field-patterns.md) | String/number/boolean dimensions, sort companions, link blocks, field sets |
| [`references/measure-types.md`](references/measure-types.md) | `count_distinct`, ratios with `safe_divide`, `sum_distinct` for fanouts, averages, format names |
| [`references/explore-joins.md`](references/explore-joins.md) | Standard joins, `always_filter`, UNNEST joins, relationship + type selection |

Read the reference for what you're working on; don't preload all five.

## What NOT to Do

| Anti-pattern | Correct approach |
|---|---|
| `type: date` on a timestamp/date column | Use `dimension_group` with `type: time` (see `date-patterns.md`) |
| `COUNT(*)` in a measure | Use `count_distinct` keyed on the entity PK with a `CASE WHEN` filter |
| Raw `/` for ratios | Use `NULLIF(denominator, 0)` or `safe_divide()` |
| Derived tables for logic available upstream | Add the column in dbt, read from the curated table |
| Omitting `view_label` / `group_label` | Always include both on every field |
| Missing `description` | Always write a clear 1-sentence description |
| `convert_tz: yes` on date-only columns | Use `convert_tz: no` — dates have no TZ |
| `sum` across a join that fans out rows | Use `sum_distinct` with `sql_distinct_key` |

Use $ARGUMENTS for the field or view you're working on.
