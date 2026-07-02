# Dashboard Build Workflow, Edit Safety & QA

## Confirmation gate (mandatory)
Looker has no staging — every write is immediately live. **Before ANY write action** (create/modify/copy a dashboard, add LookML), stop and warn via `AskUserQuestion`, stating: exactly what you'll do, the specific dashboard(s)/file(s), every change, and whether it hits the live instance or the LookML repo. Do not proceed until the user confirms.

## Edit safety — copy-first for live dashboards
Editing a dashboard the team already uses? Default to **copy-first**:
1. `copy_dashboard` → duplicate into the user's personal / sandbox folder.
2. Run all edits / parallel experiments on the **copy**.
3. Have the user review the copy.
4. Only after explicit approval, re-apply the same diffs to the production dashboard.
- **Clean-slate / new dashboards**: no copy needed — parallel work encouraged.
- **New tab on an in-use dashboard**: still copy first — the surface area for an unintended layout change is too large.
- When unsure, ask: "Edit live, or copy first and edit the copy?"

## The 8-phase build
1. **Clarify** (AskUserQuestion): create new / edit / copy-and-edit? which model+explore? which dashboard if editing? Don't ask about chart types or colors — derive from conventions.
2. **Derive style** — inspect a recent production exemplar; mirror its naming/layout/tile types/filters/formatting.
3. **Discover the data model** — `get_explores` → `get_dimensions`/`get_measures` for exact field paths. Missing field → search LookML, propose a definition, report the gap.
4. **Confirmation gate** — present the full plan (title+folder, every tile, every filter, any field gaps) via AskUserQuestion; wait for explicit confirmation.
5. **Build** — `create_dashboard` → `create_dashboard_layout` per tab → per tile (`create_query` then `create_dashboard_element`) → **`update_dashboard_layout_component` row/col/width/height for EVERY tile (mandatory)** → `create_dashboard_filter` + wire each tile's `listen`.
6. **Data verify** — `run_dashboard`; confirm every tile returns data; fix erroring tiles by diagnosing with `query`.
7. **Visual QA (required)** — render (`vector_thumbnail`/`content_thumbnail`) and **look at it**. (Note: these can be unreliable — vector has no text, content PNG may corrupt; if so, state that and have the user eyeball.)
8. **Deliver** — provide the URL `https://your-instance.cloud.looker.com/dashboards/{id}`; summarize title, tile count, filter count, field gaps, and that Visual QA passed.

## Visual-QA checklist (fix and re-render until all pass)
- Tile geometry set explicitly — NOT left in auto-flow (most common failure; check first).
- No overlapping tiles, no orphaned/empty tiles, no giant blank gaps.
- KPI single-values in a tidy equal-width top row; analytical charts/grids stacked full-width or cleanly two-up.
- Row heights match convention (banner 1–4, KPI 4, charts 8–10, grids 10–14) — nothing squashed or absurdly tall.
- Titles present, readable, not truncated; axis labels + legends render.
- Reference lines / conditional formatting render where intended.
- Methodology on its own tab, not inline; no empty/placeholder tabs.

## Pre-deliver quality bar
- All tiles return data (verified via `run_dashboard`).
- Geometry explicit; layout matches conventions.
- Conditional formatting only where a threshold has operational meaning.
- Every filter has a sensible default.
- Field gaps documented and communicated.
- URL provided. Visual QA stated as done (or the user asked to eyeball, with why).
