# looker-mcp

Custom Looker MCP server with broad coverage of the Looker 4.0 REST API. Wraps
Dashboard, Query, Look, Folder, ColorCollection, Theme, Content, and LookmlModel
endpoints — read + create + update + copy/move. **No DELETE methods** (deletions
stay manual in the UI by design).

## Why

> **TL;DR for agents reading this**: this server **does** expose
> `update_dashboard_element`, `update_dashboard_layout_component`,
> `update_dashboard_layout`, etc. — full PATCH coverage. The "no
> `update_dashboard_element`" line below describes the **old prebuilt MCP that
> this server replaces**, not the current one. If you're trying to reposition
> tiles or resize a dashboard, the tools are here — just call them.

Google's prebuilt Looker MCP (`toolbox --prebuilt looker`) exposed ~18 tools —
all reads and a few creates. It had **no** `update_dashboard_element`, no Query
GET, no ColorCollection — so everyday "fix this dashboard" work fell back to
raw `curl`.

**This server replaces the prebuilt and fills those gaps.** **114 tools**
across 8 API tags + a small hand-written `extras` module that ports the
prebuilt's signature conveniences (`get_explores`,
`get_dimensions/measures/filters/parameters`, `query_url`, `run_dashboard`,
`generate_embed_url`) so this server can stand alone — no prebuilt dependency.

## Setup

Authenticated via OAuth client credentials. Already provisioned for your instance —
re-uses the env vars in `~/.claude.json` set by the prebuilt server config:

```bash
export LOOKER_BASE_URL="https://your-instance.cloud.looker.com"
export LOOKER_CLIENT_ID="..."
export LOOKER_CLIENT_SECRET="..."
# Optional, default true:
export LOOKER_VERIFY_SSL=true
```

Install:

```bash
cd mcp_servers/looker-mcp
uv sync
```

Smoke test (lists registered tools, makes one read API call):

```bash
uv run python -c "
import asyncio, sys; sys.path.insert(0, 'src')
from mcp.server.fastmcp import FastMCP
from looker_mcp.tools import ALL_MODULES
mcp = FastMCP('test')
print('Tools:', sum(m.register(mcp) for m in ALL_MODULES))
"
```

Register in `.mcp.json`:

```json
{
  "mcpServers": {
    "looker": {
      "type": "stdio",
      "command": "uv",
      "args": ["run", "--directory", "mcp_servers/looker-mcp", "looker-mcp"],
      "env": {
        "LOOKER_BASE_URL":      "${LOOKER_BASE_URL}",
        "LOOKER_CLIENT_ID":     "${LOOKER_CLIENT_ID}",
        "LOOKER_CLIENT_SECRET": "${LOOKER_CLIENT_SECRET}"
      }
    }
  }
}
```

This **replaces** the prebuilt Google Looker MCP. Remove the prebuilt with
`claude mcp remove looker -s local` so both don't fight over the `looker`
namespace.

## Tool inventory

| Tag | Count | Notes |
|---|---|---|
| Dashboard | 32 | Full CRUD on dashboards, elements, filters, layouts; copy/move; LookML-backed dashboards (sync/import/certification) |
| Query | 16 | `query`, `create_query` (returns query_id, distinct from prebuilt's URL-builder), `run_inline_query`, `run_query`, query tasks (async run + poll), merge queries, SQL Runner queries |
| Look | 9 | `look`, `all_looks`, `update_look`, `copy_look`, `move_look`, certification |
| Folder | 11 | Full folder navigation + create/update + content listing |
| ColorCollection | 8 | All collections (custom + standard), get/create/update, get/set default |
| Theme | 10 | Active themes, theme search, get/create/update, get/set default, validate |
| Content | 15 | Content search, favorites, metadata, validation, thumbnails |
| LookmlModel | 5 | Model + explore introspection (covered by prebuilt, kept for parity) |
| Extras | 8 | Hand-written: `get_explores`, `get_dimensions`, `get_measures`, `get_filters`, `get_parameters` (pulled out of `lookml_model` / `lookml_model_explore`); `query_url` (returns `share_url`); `run_dashboard` (fans out to every tile's query); `generate_embed_url` (private embed URL — for SSO embedding, sign client-side) |

**Total: 114 tools.** Re-generate the auto-generated modules from the live OpenAPI spec:

```bash
# Pull latest swagger from the Looker instance
curl -s "$LOOKER_BASE_URL/api/4.0/swagger.json" \
  -H "Authorization: Bearer $(curl -s -X POST $LOOKER_BASE_URL/api/4.0/login \
       -d client_id=$LOOKER_CLIENT_ID -d client_secret=$LOOKER_CLIENT_SECRET \
       | jq -r .access_token)" > /tmp/looker_swagger.json
python3 codegen.py /tmp/looker_swagger.json
```

## Architecture

```
src/looker_mcp/
├── server.py         # FastMCP entrypoint, registers all tag modules
├── client.py         # async httpx wrapper, auth + retry on 401
└── tools/
    ├── dashboard.py        # 32 tools (auto-generated)
    ├── query.py            # 16 tools
    ├── look.py             #  9 tools
    ├── folder.py           # 11 tools
    ├── color_collection.py #  8 tools
    ├── theme.py            # 10 tools
    ├── content.py          # 15 tools
    ├── lookml_model.py     #  5 tools
    └── extras.py           #  7 hand-written conveniences

codegen.py            # Regenerates tools/*.py (NOT extras.py) from OpenAPI spec
```

All tool modules **except `extras.py`** are auto-generated — re-run
`codegen.py` whenever Looker bumps the API. `extras.py` is hand-written and
hosts non-OpenAPI conveniences (URL builders, multi-call orchestrators).

## Design choices

- **No DELETEs.** The codegen filters them out. Destructive ops belong in the UI.
- **Single shared client.** One httpx connection pool + one auth token across all 106 tools. Token auto-refreshes on 401.
- **Codegen, not hand-wrap.** 106 tools × ~7 lines each is too much hand-maintenance. Regen takes 1 second when Looker adds an endpoint.
- **One tool per OpenAPI operation.** Tool names match `operationId` from the spec — searchable in [Looker docs](https://cloud.google.com/looker/docs/reference/looker-api/latest).
- **Skipped tags:** Auth, User, Group, Role, Project (LookML dev), Connection, Config, Alert, ScheduledPlan, RenderTask, ConversationalAnalytics, Workspace, Datagroup, Artifact. Add via `TARGET_TAGS` in `codegen.py` if needed.

## Status

Registered in `.mcp.json` as `looker`. Replaces the prebuilt Google Looker MCP
(removed via `claude mcp remove looker -s local`). Smoke-tested against
`https://your-instance.cloud.looker.com` — auth, list, get, run_dashboard,
query_url all work.
