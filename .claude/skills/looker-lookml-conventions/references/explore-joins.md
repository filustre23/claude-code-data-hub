# Explore Join Patterns

## Standard join with always_filter

```lookml
explore: encounters {
  always_filter: {
    filters: [current_contract: "yes", partner_encounter: "no"]
  }
  join: encounter_concerns {
    sql_on: ${encounters.encounter_id} = ${encounter_concerns.encounter_id} ;;
    type: left_outer
    relationship: one_to_many
  }
}
```

`always_filter` enforces a default filter the user can change but cannot remove. Use it when the explore should never expose a denormalized "all rows" view (e.g., excluding inactive contracts by default).

## UNNEST join (BigQuery array columns)

```lookml
join: provider_license_state {
  sql: LEFT JOIN UNNEST(${view.array_column}) as view__array_column ;;
  relationship: one_to_many
}
```

Use this pattern when joining against a repeated/array field. The aliased name follows `view__array_column` convention so it's discoverable from the field picker.

## Choosing relationship

| Cardinality | `relationship` |
|---|---|
| Each row in left view → exactly one row in right | `many_to_one` |
| Each row in left view → many rows in right | `one_to_many` |
| Each row in left → many AND each row in right → many | `many_to_many` |

Mis-specifying `relationship` makes Looker generate incorrect aggregations — particularly broken counts and sums across the join. Always set it explicitly; Looker's default (`many_to_one`) is silently wrong in many cases.

## Choosing join type

- `left_outer` (default) — rows in the left view always present, right view nullable. Almost always the right choice for analytics joins.
- `inner` — drop rows that don't have a match. Use rarely; usually a `WHERE` filter on a flag is clearer.
- `full_outer` — both sides preserved. Almost never needed in analytics.
- `cross` — Cartesian. Only for date spines / templated joins.

## Field sets in the join

When a view is joined as a "lookup" (provides labels/IDs into a fact table), expose only the fields actually needed via a field set. See `field-patterns.md` for the `set:` definition syntax.
