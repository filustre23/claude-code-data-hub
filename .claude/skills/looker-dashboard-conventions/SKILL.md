---
name: looker-dashboard-conventions
description: "Use when the user asks to build, create, edit, or copy a Looker dashboard, add or arrange tiles, add dashboard filters, set tile layout or geometry, add tile notes/descriptions, or do visual QA on a dashboard."
requires: [looker]
---

Apply Looker dashboard conventions when building or editing dashboards through the Looker MCP — tiles, dashboard filters, layout/geometry, visualization selection, conditional formatting, the collapsible tile-note "Description" pattern, and the build → data-verify → visual-QA workflow. Complements /looker-lookml-conventions (which covers LookML fields, not dashboards).

# Looker Dashboard Conventions

For building and editing **dashboards in the live Looker instance via the `mcp__looker__*` write tools** (create_dashboard, create_dashboard_element, create_dashboard_filter, create_query, update_dashboard_layout / _component, update_dashboard_element, …). For LookML-defined dashboards committed as `.dashboard.lookml` files, this skill's *layout/visual* conventions still apply; the *MCP mechanics* don't.

## Instructions

**Before anything else:** read `memory/looker-platform/MEMORY.md` (if your hub has one) — team memory that has the instance URL, folder layout, the explore catalog, and the canonical "Looker MCP write workflow" notes (immutable queries, layout mechanics, tile notes). This skill expands those into conventions.

1. **Confirmation + safety gate FIRST** — Looker has no staging; every write is immediately live. Warn via `AskUserQuestion` before any write, and **copy-first** when editing a dashboard already in use (see `references/workflow-and-qa.md`). Never skip this.
2. **Pick the matching reference** for what you're doing and follow its patterns:
   - Creating/positioning tiles, wiring filters, the immutable-query dance, tile notes / the "Description" collapse trick → [`references/mcp-write-mechanics.md`](references/mcp-write-mechanics.md)
   - Tab structure, tile width/height, which visualization to use, conditional-formatting palette, filter defaults → [`references/layout-and-visuals.md`](references/layout-and-visuals.md)
   - The 8-phase build workflow, copy-first edit safety, data verify, the visual-QA checklist + quality bar → [`references/workflow-and-qa.md`](references/workflow-and-qa.md)
3. **Set tile geometry explicitly** — `update_dashboard_layout_component` (row/col/width/height) for EVERY tile. A dashboard left in newspaper auto-flow is an incomplete build.
4. **Visually QA the rendered result** before delivering — render and inspect; data-correct-but-ugly is a failed deliverable.

## Project context

- **Looker instance**: `https://your-instance.cloud.looker.com` — Dashboard `…/dashboards/{id}`, Look `…/looks/{id}`, Explore `…/explore/{model}/{explore}`
- **Model**: `analytics` (BigQuery `your-gcp-project`, 1-hour datagroup cache)
- **Canonical exemplars**: inspect a recent production dashboard before building (one multi-tab exemplar for structure; one single-tab KPI-row + trends + worklist exemplar for the tile-note "Description" pattern). Mirror conventions; don't invent new ones.
- **Write tools are NOT auto-approved** — they prompt per call (the deliberate confirmation gate). Read-only `mcp__looker__*` tools are auto-approved.

## Reference index

| File | What's in it |
|---|---|
| [`references/mcp-write-mechanics.md`](references/mcp-write-mechanics.md) | Immutable-query → element → layout sequence; the 24-col grid; wiring filter `listen`; tile notes incl. the collapsible **"Description"** trick (nbsp padding + newline) and its gotchas |
| [`references/layout-and-visuals.md`](references/layout-and-visuals.md) | Tab structure, tile width/row-height rules, visualization selection, conditional-formatting palette, filter defaults |
| [`references/workflow-and-qa.md`](references/workflow-and-qa.md) | The 8-phase build workflow, copy-first edit safety, data verify, visual-QA checklist, pre-deliver quality bar |

Read the reference for what you're doing; don't preload all three.

## What NOT to Do

| Anti-pattern | Correct approach |
|---|---|
| Writing to a live dashboard without warning | `AskUserQuestion` confirmation gate first — always |
| Editing a live in-use dashboard directly | `copy_dashboard` → edit the copy → review → re-apply (see workflow-and-qa) |
| Leaving tiles in newspaper auto-flow | `update_dashboard_layout_component` row/col/width/height on every tile |
| Passing `query` inline to `update_dashboard_element` to change a vis | Queries are immutable: `create_query` → PATCH element with the new `query_id` |
| Delivering without looking at the render | Render via `vector_thumbnail`/`content_thumbnail` and inspect; fix until the visual checklist passes |
| Decorative cell coloring | Conditional formatting only when an operational threshold matters |
| Building a tile on a non-existent field | Disclose the gap; propose the LookML; use `/looker-lookml-conventions` to add it |
| Regular spaces to pad a tile note | Non-breaking spaces (U+00A0), passed inline — see the "Description" trick in mcp-write-mechanics |

Use `$ARGUMENTS` for the dashboard id or tile the user is working on.
