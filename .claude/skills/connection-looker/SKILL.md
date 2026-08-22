---
name: connection-looker
description: "Use when the user asks to inspect, query, or update Looker dashboards, looks, or queries via the Looker API."
argument-hint: [action] [args]
requires: [looker]
---

Inspect, query, and update Looker dashboards, looks, and queries using the `mcp__looker__*` tools.

## Instructions

1. **Parse $ARGUMENTS** for the task: inspecting a dashboard or look, running a query, editing a tile/filter/layout, or working with color collections / themes.

2. **Verify the MCP is live** before doing real work. The fastest smoke test is `mcp__looker__dashboard(dashboard_id="<known id>")`. If it returns an error like `Request URL is missing an 'http://' or 'https://' protocol`, the env isn't reaching the MCP — see "Auth setup" below before proceeding.

3. **Discover the right object**:
   - Dashboards by name → `mcp__looker__search_dashboards`
   - Looks by name → `mcp__looker__search_looks`
   - Folders → `mcp__looker__search_folders`, `mcp__looker__folder_children`
   - Color collections → `mcp__looker__all_color_collections` (use `color_collections_custom` to skip Looker's built-ins)
   - Themes → `mcp__looker__all_themes`, `active_themes`

4. **Read** before you write. Pin down the current state so you can show before/after diffs:
   - Dashboard summary + filters → `mcp__looker__dashboard`
   - All tiles on a dashboard → `mcp__looker__dashboard_dashboard_elements`. Use `fields=` to keep payloads small. Default for vis-config work: `id,title,type,vis_config,result_maker(query(view,fields,measures))`.
   - One tile → `mcp__looker__dashboard_element`
   - Layouts → `mcp__looker__dashboard_dashboard_layouts`
   - Look detail → `mcp__looker__look`
   - LookML model + view → `mcp__looker__lookml_model_explore`, plus the `extras` shortcuts: `get_explores`, `get_dimensions`, `get_measures`, `get_filters`, `get_parameters`
   - Run a query → `mcp__looker__run_query` (saved) or `run_inline_query` (ad hoc)
   - Color collection detail → `mcp__looker__color_collection`

5. **Edit** only with explicit user approval. Looker writes are immediately visible to other users — no staging environment.
   - Tiles → `mcp__looker__update_dashboard_element`. Pass `body={"vis_config": {...}}`. The API replaces the whole `vis_config`, so merge the new keys into the previous dict before sending.
   - Filters → `mcp__looker__update_dashboard_filter`
   - Layouts → `mcp__looker__update_dashboard_layout` and `update_dashboard_layout_component`
   - Looks → `mcp__looker__update_look`
   - Themes → `mcp__looker__update_theme` (validate with `validate_theme` first)
   - Color collections → `mcp__looker__update_color_collection`
   - **Always preview before/after to the user and wait for approval** before any `update_*` call.

6. **No DELETE methods exist.** This is intentional — destructive ops belong in the Looker UI. Point users there instead of trying to script deletions.

7. **High-risk operations.** A handful of tools have blast radius beyond the dashboard/look you're editing. Treat these as require-explicit-human-approval, even when the user has greenlit the broader task:

   | Category | Tools | Why |
   |---|---|---|
   | LookML pipeline writes | `create_lookml_model`, `update_lookml_model`, `create_dashboard_from_lookml`, `import_dashboard_from_lookml`, `import_lookml_dashboard`, `sync_lookml_dashboard` | Bypasses git / PR review on the `looker-platform` repo. Prefer the LookML repo + dbt deploy path. |
   | Certifications | `update_dashboard_certification`, `update_look_certification`, `update_lookml_certification` | Governance signal — a human should toggle "certified" in the Looker UI, not an agent. |
   | Org-wide defaults | `set_default_color_collection`, `set_default_theme` | Changes propagate to every dashboard in the instance. |
   | Permissions / content metadata | `update_content_metadata`, `create_content_metadata_access`, `update_content_metadata_access` | Affects who can see what. Belongs in the admin UI. |

   Before calling any of these, surface a `⚠️ high-risk operation` warning to the user and re-confirm via `AskUserQuestion`, naming the exact change. Never call them as part of a multi-step task without an explicit standalone approval.

## Auth setup

The Looker MCP authenticates with OAuth client credentials read from three env vars. They must be present in the shell that launched Claude Code (`.mcp.json` interpolates `${VAR}` from the parent env at startup):

```bash
export LOOKER_BASE_URL="https://your-instance.cloud.looker.com"
export LOOKER_CLIENT_ID="..."
export LOOKER_CLIENT_SECRET="..."
```

Credentials live in the team vault / Looker admin → Users → API Keys. Persist them in `~/.zprofile` so every shell has them.

If `mcp__looker__*` calls fail with `Request URL is missing an 'http://' or 'https://' protocol`, the env vars aren't reaching the MCP. Recovery:

1. `printenv | grep LOOKER` — confirm the three vars are set in the shell.
2. If missing, add the exports to `~/.zprofile` and `source ~/.zprofile`.
3. Fully **quit and relaunch** Claude Code (a reload-config isn't enough — the MCP server is a child process started at session boot).
4. Re-run the smoke test from step 2 of "Instructions".

Optional: `LOOKER_VERIFY_SSL=true` (default) — only set to `false` for self-signed test instances.

## Tool selection cheat sheet

| Goal | Tool |
|---|---|
| Find a dashboard by name | `search_dashboards` |
| Find a Look by name | `search_looks` |
| Inspect tiles for vis-config edits | `dashboard_dashboard_elements` with `fields=` to keep payload small |
| Patch a single tile | `update_dashboard_element` — merge new keys into the existing `vis_config` before sending (the API replaces the whole dict) |
| Run a saved query | `run_query` |
| Run an ad-hoc query | `run_inline_query` |
| List explore fields | `get_dimensions`, `get_measures`, `get_filters`, `get_parameters` |
| Build a shareable explore URL | `query_url` (or `create_query` to get the `share_url` field) |
| Run a full dashboard end-to-end | `run_dashboard` (returns aggregated JSON for every tile) |
| Build an embed URL | `generate_embed_url` |
| Browse a folder | `folder_dashboards` + `folder_looks` |

When in doubt about a tool name, search the [Looker API docs](https://cloud.google.com/looker/docs/reference/looker-api/latest) for the operation and prefix with `mcp__looker__`.

## Common gotchas

- **`vis_config` is a free-form dict** whose accepted keys depend on `vis_config.type` (`looker_line`, `looker_column`, `looker_bar`, `single_value`, `looker_grid`, `looker_pie`, etc.). When in doubt, copy the shape from a working tile in the same dashboard.
- **Color settings live in several places**: `series_colors` (per-series map), `colors` (palette array, used when `series_colors` is absent), `single_value_color`, `conditional_formatting` rules, and `vis_config.color_application.collection_id`. Prefer the color collection over per-tile hexes when a collection captures the design intent — it's one update instead of N.
- **`result_maker.query` may be null** on tiles backed by a Look or merge query. Fall back to `dashboard_element` / `look` / `merge_query` to resolve the underlying query.
- **Tool naming follows the Looker API `operationId`**, so when unsure search the [Looker API docs](https://cloud.google.com/looker/docs/reference/looker-api/latest) for the operation and prefix with `mcp__looker__`.
- **No DELETEs**, by design. The codegen filters them out.

## Reference

- `mcp_servers/looker-mcp/README.md` — full tool inventory (114 tools across 8 API tags + extras), codegen flow, and design choices.

## Future safeguard (not yet applied)

The strongest "won't accidentally edit prod" defense is to scope `LOOKER_CLIENT_ID` to a Looker user whose permission set only grants write access to a sandbox folder. Then even a misfire at this layer can't reach prod content. Track as follow-up; not a blocker for current work.

Use $ARGUMENTS for the task description.
