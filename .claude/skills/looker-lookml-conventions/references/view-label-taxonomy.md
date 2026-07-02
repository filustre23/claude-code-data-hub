# View Label Taxonomy

Every field must have a `view_label` and a `group_label`. This is how fields are organized in the Looker field picker.

```lookml
dimension: some_field {
  view_label: "Encounter Info"      ← top-level section in field picker
  group_label: "Statuses"          ← sub-section within that section
  label: "Human-Readable Name"     ← display name (optional if derivable from field name)
  description: "Clear description"
  type: string
  sql: ${TABLE}.some_column ;;
}
```

## Standard `view_label` + `group_label` values

| View | view_label | group_label options |
|---|---|---|
| encounters | "Encounter Info" | "IDs", "Statuses", "Flags", "Markers", "Encounter Info", "Counts", "Durations" |
| encounters | "Patient Details" | "Personal Info", "IDs", "Location Info", "Coverage Info", "Guardian Info", "Primary Guardian Info", "Care Coordinator Info", "Availability", "Flags", "Counts" |
| encounters | "Contract" | "Contract", "Pacing" |
| provider_care_details | "Provider Info" | "IDs", "Provider Info", "Employment" |
| provider_care_details | "Appointment Info" | "Appointment Info", "Counts", "Durations" |
| provider_care_details | "Patient Info" | "Patient Info", "Location" |
| facilities | "Facility" | "IDs & Attributes", "Facility", "Location" |
| contracts | "Contract" | "IDs & Attributes", "Contract", "Pacing" |

## When in doubt

- Use the `view_label` that matches the view's natural name.
- Use the `group_label` that most closely describes the field category.
- Never omit either — they are part of every dimension and measure.
