# Model layers & materializations

What each layer is allowed to do, how it's materialized, and when incremental is
actually safe.

## Layers

| Layer | Naming | Materialization | Allowed to |
|---|---|---|---|
| `staging/` | `stg_<source>__<entity>` | view | rename, cast, dedup, filter deleted records. **Only layer with `source()`.** 1:1 with a source table. |
| `intermediate/` | `int_<entity>__<verb>` | ephemeral or view | join, pivot, derive — one reusable business-logic step per model. Not exposed to consumers. |
| `marts/` | `fct_<event>`, `dim_<noun>` | table or incremental | assemble consumer-facing models. No parsing/casting — that happened in staging. |

Rules of thumb:

- If two marts need the same derivation, it moves to `intermediate/`.
- If an intermediate model is only used once and is trivial, inline it — layers are
  for reuse and readability, not ceremony.
- Directory structure mirrors the layers: `models/staging/<source>/`,
  `models/intermediate/<entity>/`, `models/marts/<domain>/`.

## Incremental models

Incremental is an optimization with sharp edges. Require all three before using it:

1. **`unique_key`** matching the model's tested grain — without it, reruns duplicate.
2. **A lookback window** for late-arriving data, e.g.:

   ```sql
   {% if is_incremental() %}
   where service_date >= (
       select date_sub(max(service_date), interval 60 day) from {{ this }}
   )
   {% endif %}
   ```

   Size the window from the *data's* rewrite behavior, not from wishful thinking —
   if adjustments trail 60 days, a 7-day lookback silently freezes them out.
3. **A full-refresh story**: the model must produce identical results under
   `--full-refresh`, and someone must know when that needs to run.

**When not to use incremental:** if history rewrites beyond any reasonable lookback
(claims adjustments, restated feeds), build a full-refresh table and spend the compute.
A wrong-but-fast model is a net negative. Decisioning models with status precedence
logic almost always belong in this category.

## Materialization defaults

- Start every model as a `view`; promote to `table` when query cost or latency says so.
- `ephemeral` only for small single-consumer intermediates — it disappears from the
  warehouse, which also removes it from debugging.
- Set defaults per-directory in `dbt_project.yml`; override per-model in the config
  block only when deviating, so the config block is signal, not boilerplate.
