---
name: dbt-sql-conventions
description: "Use whenever writing, reviewing, or scaffolding dbt models or analytics SQL — the binding SQL/dbt conventions (layers, naming, style, testing). Binding, not advisory; load BEFORE writing the first line of SQL."
---

# dbt-sql-conventions

The project's SQL and dbt conventions, distilled from the dbt Labs style guide and
hard-won warehouse practice. These are **defaults, not suggestions**: in an established
project, match the codebase and flag drift; in a new project or new file, these rules
win. Never deviate silently — name the rule you're breaking and why.

## Instructions

1. Apply **The Ten Rules** below to everything you write or review.
2. Open a reference file only when the task touches its area:
   - `references/sql-style.md` — formatting, CTE structure, a full example model
   - `references/model-layers.md` — staging/intermediate/marts, materializations, incremental patterns
   - `references/testing-and-docs.md` — test tiers, schema YAML conventions
3. When reviewing, run the checklist at the bottom and report violations by rule number.

## The Ten Rules

1. **Layers are contracts.** `staging/` is 1:1 with a source table — rename, cast,
   dedup, nothing else — and is the *only* place `source()` appears. `intermediate/`
   holds reusable business-logic steps. `marts/` is consumer-facing. Logic never leaks
   downward: if a mart is re-deriving a cast or a dedup, that work belongs upstream.
2. **Names are predictable.** `stg_<source>__<entity>`, `int_<entity>__<verb>`,
   `fct_<event>` / `dim_<noun>`. Entities plural (`stg_payer__claims`), everything
   snake_case, no abbreviations a new hire couldn't expand.
3. **Columns follow the dictionary.** Keys: `<object>_id`. Booleans: `is_`/`has_`.
   Dates: `<event>_date`; timestamps: `<event>_at` (UTC). Money: `<thing>_amount`.
   Rename to these **once, in staging** — a column never changes name downstream.
4. **Every model states its grain and proves it.** Grain in the YAML description,
   `unique` + `not_null` tests on the grain key. Composite grains get a surrogate key
   via `dbt_utils.generate_surrogate_key`, tested the same way.
5. **CTEs, in reading order.** Import `ref()`s as bare `select * from {{ ref(...) }}`
   CTEs at the top, transformation steps as named CTEs in order, and end with
   `final as (...) select * from final`. No subqueries where a CTE would do; one
   model = one `select`.
6. **`select *` dies at the border.** Fine inside import CTEs; the final select of
   every model lists columns explicitly — a model's output schema is an interface,
   not an accident.
7. **Joins are deliberate.** Explicit join type, meaningful aliases (`claims`, not
   `a`), one condition per line. Fan-out is fixed at the join, never papered over
   with `distinct` (Rule 4 will catch you anyway).
8. **`ref()` and `source()` or nothing.** No hardcoded `project.dataset.table` — it
   breaks lineage, environments, and `state:modified` CI selection.
9. **Incremental models are guilty until proven safe.** Require `unique_key`, a
   late-arriving-data lookback window, and a documented answer to "what happens on
   full refresh?" If the data rewrites history beyond your lookback, don't make it
   incremental (see `model-layers.md`).
10. **Tests and docs ship with the model, not after.** Minimum: grain tests (Rule 4),
    `accepted_values` on every status/enum column, `relationships` on mart FKs, and a
    description on the model and every non-obvious column — written for the analyst
    deciding whether to trust it.

## Review checklist

- [ ] Correct layer + name for what it does (R1, R2)
- [ ] Grain stated and tested (R4)
- [ ] Staging-only `source()`, no hardcoded tables (R1, R8)
- [ ] Import CTEs → steps → `final`; explicit final columns (R5, R6)
- [ ] Column names match the dictionary, renamed only in staging (R3)
- [ ] Joins explicit, no fan-out patched with `distinct` (R7)
- [ ] Incremental config justified: `unique_key`, lookback, refresh story (R9)
- [ ] Enum tests, FK tests, descriptions present (R10)
