# Dashboard Layout & Visual Conventions

Mirror a production exemplar (one for multi-tab, one for single-tab KPI+trends+worklist) rather than inventing patterns.

## Tab structure
- **Use tabs** (a `dashboard_layout` per tab) to separate analytical concerns when a dashboard has more than one cut. Single-purpose dashboards can be one tab.
- **Default tab** = the most-used analysis cut (set its `active: true`).
- **Methodology on its own tab** — never inline as a giant note tile on the main analysis tab. (Per-tile collapsible "Description" notes are fine and encouraged; a full methodology write-up is not.)

## Tile layout (within a tab)
- **KPI single-values**: a tidy top row of equal widths — four across at `width: 6`, or three at `width: 8`.
- **Analytical tiles**: `width: 24` (full) stacked, or paired two-up at `width: 12`. Don't leave odd half-empty rows.
- **Layout order**: single-value KPIs first, then charts, then tables/worklists.
- **Row heights**:
  - Header / banner text tile: `height: 1–4`
  - KPI single_value: `height: 4`
  - Column / bar / line charts: `height: 8–10`
  - Grids (tables): `height: 10–14`
  - Tree / hierarchy grids: `height: 14`
- Set `row` as the cumulative sum of prior tile heights (see the grid notes in mcp-write-mechanics).

## Visualization selection
- Trend over time → `looker_line`
- Compare across a categorical dimension → `looker_column` or `looker_bar`
- Per-entity detail with sorting / drill / worklist → `looker_grid`
- Distribution / histogram → `looker_column` with a bucketed dimension
- KPI / single-value rollup → `single_value` (top row)
- A target line on a trend or bar → `reference_lines` in vis_config (e.g. an 80% goal)

## Conditional formatting (color)
Use **only when an operational threshold matters** (over/under a cap, behind/ahead of target) — never decoratively. Standard palette:
- Green `#93c47d` — healthy / target met
- Yellow `#ffd966` — approaching threshold
- Orange `#e69138` — at threshold
- Red `#cc0000` (white text) — over threshold

Example: a `% Auto-Resolved` KPI — green `>= 0.80`, orange `< 0.80`.

## Filters
- Put filters that apply to multiple tiles in `dashboard_filters` and wire each tile's `listen` array.
- Give every filter a sensible **default** matching the most common use case (e.g. a date filter defaulting to the last 13 weeks; `-NULL` to exclude empty rows by convention).
- Use Liquid + `parameter` fields for dimension switches when needed.
- Cohort/date filters should target a real timeframe field — for a `dimension_group`, use a concrete timeframe (e.g. `…_date`), not the bare group name.

## HIPAA
Minimize PHI in tiles. Operational worklists should expose pseudonymous ids (e.g. `patient_id` UUID + a Portal link) — not names, DOB, or clinical detail.
