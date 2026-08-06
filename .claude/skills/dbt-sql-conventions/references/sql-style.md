# SQL style

Formatting rules and the canonical model shape. Consistency beats preference: in an
established file, match what's there and flag drift instead of mixing styles.

## Formatting

- Lowercase keywords, functions, and identifiers. 4-space indent, no tabs.
- One column per line in `select`, trailing commas.
- Explicit casts (`cast(x as date)`), not `::` — portable across warehouses.
- Line length ~100 chars; break long expressions after operators.
- Comments explain *why* (business rule, source quirk), never *what* the SQL does.
- Prefer `qualify` over a wrapping subquery for window filters (BigQuery/Snowflake).
- Prefer `exists` over `in` against large sets; prefer `coalesce` over nested `case`.

## Canonical model shape

```sql
with

-- import CTEs: bare refs only, one per upstream
claims as (
    select * from {{ ref('stg_payer__claims') }}
),

members as (
    select * from {{ ref('stg_enrollment__members') }}
),

-- transformation steps: named for what they produce
claims_deduped as (
    select
        *,
        row_number() over (
            partition by payer_id, claim_id
            order by adjustment_seq desc
        ) as recency_rank
    from claims
    qualify recency_rank = 1
),

claims_with_member as (
    select
        claims_deduped.claim_id,
        claims_deduped.payer_id,
        claims_deduped.service_date,
        claims_deduped.billed_amount,
        members.member_id,
        members.plan_code,
    from claims_deduped
    left join members
        on claims_deduped.member_key = members.member_key
),

final as (
    select
        claim_id,
        payer_id,
        member_id,
        plan_code,
        service_date,
        billed_amount,
    from claims_with_member
)

select * from final
```

Notes on the shape:

- Import CTEs make lineage visible at the top and give `select *` a safe home.
- Step CTEs are named for their output (`claims_deduped`), not their mechanics
  (`cte2`, `subq`).
- The join uses full CTE names as aliases — greppable and unambiguous.
- `final` lists every output column: the model's contract.

## Window functions

- Always specify `partition by` and `order by` — an implicit full-table window is
  almost never intended.
- Deduplication is `row_number()` + `qualify` (as above), not `distinct`.
- Reuse a window with a named `window` clause rather than copy-pasting the `over`.
