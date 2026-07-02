# Measure Patterns

## Count distinct (entities)

Never use bare `COUNT(*)` — it loses meaning when a join fans rows out. Always use `count_distinct` keyed on the entity's primary key:

```lookml
measure: approved_encounters {
  view_label: "Encounter Info"
  group_label: "Counts"
  type: count_distinct
  sql: CASE WHEN ${TABLE}.encounter_approved_date IS NOT NULL THEN ${encounter_id} END ;;
  description: "Count of encounters that have been approved"
  value_format_name: decimal_0
}
```

The `CASE WHEN <condition> THEN <pk> END` pattern lets you filter the count without exposing a separate filter dimension.

## Ratio / percentage

Always use `safe_divide()` or `NULLIF(denominator, 0)` — never raw division (returns NaN/error on zero denominator):

```lookml
measure: utilization_rate {
  view_label: "Encounter Info"
  group_label: "Rates"
  type: number
  sql: ${utilized_encounters} / NULLIF(${approved_encounters}, 0) ;;
  value_format_name: percent_0
  description: "Utilized encounters as a percentage of approved encounters"
}
```

`safe_divide()` is the BigQuery-native option and is equivalent. Either is acceptable.

## Sum across fanned-out joins

When a join produces multiple rows per entity (e.g., joining appointments to encounters), use `sum_distinct` with `sql_distinct_key` to dedupe before summing:

```lookml
measure: total_sessions {
  view_label: "Appointment Info"
  group_label: "Counts"
  type: sum_distinct
  sql_distinct_key: ${appointment_id} ;;
  sql: ${session_count} ;;
  value_format_name: decimal_0
  description: "Total session count, deduplicated by appointment"
}
```

## Average

```lookml
measure: avg_days_to_care {
  view_label: "Encounter Info"
  group_label: "Durations"
  type: average
  sql: ${calendar_days_from_approval_to_care} ;;
  value_format_name: decimal_1
  description: "Average calendar days from encounter approval to care start"
}
```

## Standard `value_format_name` values

| Format | Use for |
|---|---|
| `decimal_0` | Integer counts (encounters, providers) |
| `decimal_1` | Averages needing 1 decimal (14.2 days) |
| `percent_0` | Rates and percentages |
| `usd_0` | Dollar amounts rounded to dollar |
| `usd` | Dollar amounts with cents |

## Always-required attributes

Every measure must have:
- `view_label` and `group_label`
- `description` — clear, 1 sentence
- `type` — never omitted
- `value_format_name` — never omitted (default formatting is rarely what you want)
