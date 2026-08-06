# Testing & documentation

Tests and docs ship in the same PR as the model. A model without grain tests is a
draft, not a deliverable.

## Test tiers

**Tier 1 — every model, no exceptions**

```yaml
models:
  - name: fct_claims
    description: >
      One row per captured claim line (payer_id, claim_id, adjustment_seq, line_no).
      Captured claims only — denials/exclusions live in claims_enriched.
    columns:
      - name: claim_line_key
        description: Surrogate key over the four-part grain.
        tests: [unique, not_null]
```

**Tier 2 — whenever the column type exists**

- `accepted_values` on every status/enum column — this is what turns "someone added a
  new status upstream" from a silent report error into a red CI run.
- `relationships` on mart foreign keys (`member_id` → `dim_members`).
- `not_null` on measures and dates the business reads (`billed_amount`, `service_date`).

**Tier 3 — where the money is**

- Singular tests for business invariants SQL can express: statuses are mutually
  exclusive, spans don't overlap, `start <= end`, totals reconcile to source within
  tolerance.
- `dbt_utils.expression_is_true` for row-level invariants; source-freshness checks on
  feeds with delivery SLAs.

## Descriptions

- **Model description = grain + scope + the trap.** State what one row is, what's
  filtered out, and the mistake the description exists to prevent
  ("pre-filtered to captured claims — never compute rates from this table alone").
- **Column descriptions** for anything derived, coded, or business-defined. Skip
  restating obvious names (`service_date: the service date` is noise).
- Definitions that live in the knowledge bundle (glossary terms, denial taxonomies)
  are **referenced, not restated** — one source of truth; the YAML links to it.
- Use doc blocks (`{% docs %}`) for descriptions shared by many models (e.g. a
  status column that appears in six marts), defined once.

## CI expectations

- `dbt build --select state:modified+` on PRs: changed models and everything
  downstream, tests included.
- A failing `accepted_values` or grain test blocks merge — no `--exclude` escapes
  without a comment in the PR saying why and a ticket to fix.
