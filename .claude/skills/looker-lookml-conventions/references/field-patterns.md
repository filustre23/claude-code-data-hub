# Dimension and Field-Set Patterns

Patterns for non-date dimensions plus `set:` definitions used in joins. For dates and timestamps, see `date-patterns.md`.

## String / Number

```lookml
dimension: facility {
  view_label: "Encounter Info"
  group_label: "Encounter Info"
  type: string
  sql: ${TABLE}.facility ;;
  description: "School facility name"
}
```

## Boolean (yesno)

Always use `CASE WHEN ... THEN true ELSE false END` — not `= TRUE`. The CASE form is portable across BigQuery's various boolean encodings (1/0, TRUE/FALSE, NULL).

```lookml
dimension: is_partner_encounter {
  view_label: "Encounter Info"
  group_label: "Flags"
  type: yesno
  sql: CASE WHEN ${TABLE}.partner_encounter = 1 THEN true ELSE false END ;;
  description: "Whether this encounter came from a partner organization"
}
```

## Grouped dimension with sort companion

When a dimension has a non-alphabetical natural order (e.g., status progression), expose a hidden `*_order` companion and use `order_by_field`:

```lookml
dimension: furthest_status_grouped {
  view_label: "Encounter Info"
  group_label: "Statuses"
  type: string
  sql: ${TABLE}.furthest_status_grouped ;;
  order_by_field: furthest_status_grouped_order
  description: "Grouped version of furthest encounter status"
}

dimension: furthest_status_grouped_order {
  view_label: "Encounter Info"
  group_label: "Statuses"
  type: number
  hidden: yes
  sql: CASE
    WHEN ${TABLE}.furthest_status_grouped = 'Care ongoing' THEN 1
    WHEN ${TABLE}.furthest_status_grouped = 'Graduated' THEN 2
    WHEN ${TABLE}.furthest_status_grouped = 'In Outreach' THEN 3
    ELSE 9
  END ;;
}
```

## External link (portal URL)

Use `||` concatenation in `link` blocks — or, more cleanly, Looker's templated URL with `{{ field_value }}`:

```lookml
dimension: portal_student_id {
  view_label: "Patient Details"
  group_label: "IDs"
  type: string
  sql: ${TABLE}.client_reference_code ;;
  link: {
    label: "View in Portal"
    url: "https://app.example.com/patients/{{patient_id}}"
  }
}
```

## Field sets

Field sets control which fields are exposed when a view is joined into another explore. Define at the bottom of the view file:

```lookml
set: fields_for_appointments {
  fields: [
    patient_id,
    first_name,
    last_name,
    client_state,
    coordinator_full_name,
    encounter_approved_date,
    furthest_status,
    furthest_status_grouped,
    portal_link
  ]
}
```

In the model, reference with a wildcard (includes the set + the primary key automatically):

```lookml
join: encounters {
  type: left_outer
  relationship: many_to_one
  sql_on: ${appointments.encounter_id} = ${encounters.encounter_id} ;;
  fields: [fields_for_appointments*]
}
```

Naming convention: `fields_for_{context}` or `key_fields_for_{context}`.

## Always-required attributes

Every dimension must have:
- `view_label` (see `view-label-taxonomy.md`)
- `group_label`
- `description` — clear, 1 sentence
- `type` — explicit, never omitted
- `sql` — qualified with `${TABLE}.column` form
