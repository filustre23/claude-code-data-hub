# Date and Timestamp Patterns

Dates and timestamps **always** use `dimension_group` — never a bare `type: date` dimension.

## Date-only field

Use `timeframes: [raw, date, week, month, quarter, year]` and `datatype: date`:

```lookml
dimension_group: encounter_approved {
  view_label: "Encounter Info"
  group_label: "Markers"
  type: time
  timeframes: [raw, date, week, month, quarter, year]
  convert_tz: no
  datatype: date
  sql: ${TABLE}.encounter_approved_date ;;
  description: "Date the encounter was approved"
}
```

## Timestamp field

Use `timeframes: [raw, time, date, week, month, quarter, year]` (adds `time`), omit `datatype`:

```lookml
dimension_group: encounter_created {
  view_label: "Encounter Info"
  group_label: "Markers"
  type: time
  timeframes: [raw, time, date, week, month, quarter, year]
  convert_tz: no
  sql: ${TABLE}.encounter_created_at ;;
  description: "Timestamp when the encounter was created"
}
```

## Rules

- **NEVER** use a bare `type: date` dimension on a date or timestamp column.
- **Always** use `convert_tz: no` on date-only columns — dates have no time zone.
- **Always** use `convert_tz: no` on UTC timestamps that are already converted upstream in dbt. Use `convert_tz: yes` only when the source column is in a non-UTC tz that Looker should reinterpret.
- Use `datatype: date` for date columns, omit for timestamp columns.
- Group label is typically `"Markers"` for event timestamps and `"Durations"` for derived gap fields (e.g., `days_to_first_session`).
