# Looker MCP Write Mechanics

Non-obvious mechanics of editing live dashboards through `mcp__looker__*`. (Source of truth also in `memory/looker-platform/MEMORY.md`.)

## Queries are immutable
To change a tile's `vis_config` (reference lines, conditional formatting, axis labels, colors) or fields, you cannot edit the existing query. You must:
1. `create_query` with the full query body + new `vis_config` → returns a new `query_id`.
2. `update_dashboard_element` with `{"query_id": "<new_id>"}`.
- **Do NOT** pass `query` inline to `update_dashboard_element` — Looker silently ignores it and keeps the old query.

## Adding a tile (full sequence)
1. `create_dashboard_element` with `dashboard_id`, `type` (`vis` or `text`), and either `query_id` or `body_text`. Returns a new element id.
2. `update_dashboard_layout` with the full `dashboard_layout_components` array — append a new entry `{"dashboard_element_id": "<new_id>"}` (no `id` field). Returns the new component id.
3. `update_dashboard_layout_component` on the new component id to set `row`/`col`/`width`/`height` (the previous call leaves them null).

## Moving / resizing existing tiles
- `update_dashboard_layout` does **NOT** move existing components — sending the full components array with new row/col is a no-op for components that already have an `id`. To reposition existing tiles, call `update_dashboard_layout_component` per tile (parallelize for speed).

## Layout grid
- 24 columns wide, newspaper layout. Full-width = `width: 24, col: 0`. Two-up = `width: 12, col: 0/12`. KPI quartet across the top = `width: 6` each at `col: 0/6/12/18`.
- `row` units stack — set `row` to the cumulative sum of previous tile heights.

## Filters
- `create_dashboard_filter` per dashboard-level filter, then `update_dashboard_element` on every tile to populate its `listen` array (`{"<Filter Name>": "<view.field>"}`). A tile only responds to a filter it listens to.
- A tile-level `filters: {...}` on the element pins a hard filter (e.g. `is_ended: "Yes"`, `workflow_status: "running"`); note it can interact with a dashboard filter on the same field.
- Scope a generic explore to one slice with a dashboard filter defaulting to the value (e.g. `workflow_type: "joint_consent"`) that every tile listens to.

## Tile notes (collapsible above-chart context)
```json
{"note_text": "...", "note_display": "above", "note_state": "collapsed"}
```
`note_state: "collapsed"` gives click-to-expand UX. Prefer this over long subtitles.

### Tile-note "Description" patterns (context without clutter)
**Prefer hover — it's the only width-robust option:** `{"note_text": "<plain description>", "note_display": "hover"}` shows the description on hover over the tile's info icon, with no inline text that can peek at any screen width (Dashboard 314 uses this). The collapsed-label trick below is a **fallback for fixed/narrow contexts only — it is viewport-width-fragile** (see caveat).

#### Fallback: collapsed "Description" label (nbsp padding)
Goal: the collapsed bar reads just **`Description`**; expanding shows the full explanation on its own line. Achieved with **non-breaking-space padding + a line break**:

`note_text` = `"Description"` + a run of **N non-breaking spaces (U+00A0)** + `"\n\n"` + the body sentence.

- The collapsed bar is a single width-truncated line; the U+00A0 run fills it so the body is pushed past the cutoff → only "Description" shows. **Regular spaces collapse to one and won't work — must be U+00A0.** A plain `\n` newline also fails (collapsed flattens it to a space, body reappears).
- The `\n\n` makes the **expanded** view drop the body to its own line with one blank row (instead of a big inline whitespace gap).
- **N scales with tile width** (nbsp render narrow; the bar widens with the tile): **~85 for width-6** KPI tiles, **~170 for width-12**, **~340 for width-24**. Calibration: at width-6 the body's first letter sits at the cutoff around ~50 nbsp; ~85 clears it.
- No `—`/separator before the body (it peeks at the right edge otherwise).
- **⚠️ Width-fragility (why hover is preferred):** the collapsed bar is sized in pixels, so a wider screen / maximized window makes it wider than any fixed N and the body reappears at the right edge. No count is robust across viewports — use hover when robustness matters.

**Critical gotcha:** build `note_text` **inline in the `update_dashboard_element` body argument**, with the U+00A0 repeated literally (or as ` ` JSON escapes). Do **NOT** construct it via bash `echo`/`printf`/heredoc or temp files and read it back — that round-trip silently converts U+00A0 → regular space (0x20), which then collapses and the body reappears. After writing, re-read the element and verify the padding run is char code **160**, not 32.

**Trade-offs / verification:**
- Can't self-verify via thumbnails — `vector_thumbnail` has no text nodes, and `content_thumbnail` PNG bytes can arrive corrupted in transport. Tune the count, then eyeball the live dashboard.
- The padding produces invisible trailing whitespace when expanded (harmless with the `\n\n`). If the look isn't wanted, use `note_display: "hover"` (no inline text at all) or a single methodology text tile / tab instead.
