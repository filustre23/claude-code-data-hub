"""Hand-written conveniences not present in the OpenAPI spec.

These wrap or compose existing endpoints to match the ergonomics of the
prebuilt Google Looker MCP, so this server can stand alone.

NOT auto-generated. Safe to edit by hand.
"""
from __future__ import annotations

import asyncio
from typing import Any

from looker_mcp.client import get_shared as _client

_REGISTERED: list = []


def _register(fn):
    _REGISTERED.append(fn)
    return fn


def register(mcp) -> int:
    for fn in _REGISTERED:
        mcp.tool()(fn)
    return len(_REGISTERED)


# ---------------------------------------------------------------------------
# Field listers — extract subsets of the explore's `fields` blob
# ---------------------------------------------------------------------------

async def _explore_fields(model: str, explore: str) -> dict[str, Any]:
    resp = await _client().request(
        "GET",
        f"/lookml_models/{model}/explores/{explore}",
        params={"fields": "fields"},
        json=None,
    )
    return (resp or {}).get("fields") or {}


@_register
async def get_explores(model: str) -> Any:
    """List explores in a LookML model.

    Convenience wrapper over `lookml_model` that returns just the
    `explores` array (each entry has `name`, `label`, `description`,
    `hidden`, `group_label`).
    """
    resp = await _client().request(
        "GET",
        f"/lookml_models/{model}",
        params={"fields": "explores(name,label,description,hidden,group_label)"},
        json=None,
    )
    return (resp or {}).get("explores") or []


@_register
async def get_dimensions(model: str, explore: str) -> Any:
    """List dimensions on a Looker explore.

    Convenience wrapper over `lookml_model_explore` that returns just the
    `fields.dimensions` array. Each dimension includes `name`, `label`,
    `type`, `description`, `suggestions`, `suggest_explore`, etc.
    """
    return (await _explore_fields(model, explore)).get("dimensions") or []


@_register
async def get_measures(model: str, explore: str) -> Any:
    """List measures on a Looker explore.

    Convenience wrapper over `lookml_model_explore` that returns just the
    `fields.measures` array.
    """
    return (await _explore_fields(model, explore)).get("measures") or []


@_register
async def get_filters(model: str, explore: str) -> Any:
    """List filter-only fields on a Looker explore.

    Convenience wrapper over `lookml_model_explore` that returns just the
    `fields.filters` array (LookML `filter:` declarations — distinct from
    using a regular dimension as a filter).
    """
    return (await _explore_fields(model, explore)).get("filters") or []


@_register
async def get_parameters(model: str, explore: str) -> Any:
    """List parameters on a Looker explore.

    Convenience wrapper over `lookml_model_explore` that returns just the
    `fields.parameters` array (LookML `parameter:` declarations used with
    liquid templating).
    """
    return (await _explore_fields(model, explore)).get("parameters") or []


# ---------------------------------------------------------------------------
# query_url — build a shareable explore URL from query params
# ---------------------------------------------------------------------------

@_register
async def query_url(
    model: str,
    explore: str,
    fields: list[str],
    pivots: list[str] | None = None,
    filters: dict[str, Any] | None = None,
    sorts: list[str] | None = None,
    limit: int | None = 500,
    query_timezone: str | None = None,
    vis_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a shareable Looker explore URL for a query.

    POSTs to `/queries` to materialize the query, then returns Looker's
    `share_url` (the explore URL with the saved query encoded). Looker
    queries are immutable and content-addressed: identical inputs always
    produce the same query id.

    Returns: {"id", "slug", "share_url", "expanded_share_url"}.
    """
    body: dict[str, Any] = {
        "model": model,
        "view": explore,
        "fields": fields,
    }
    if pivots is not None:
        body["pivots"] = pivots
    if filters is not None:
        body["filters"] = filters
    if sorts is not None:
        body["sorts"] = sorts
    if limit is not None:
        body["limit"] = str(limit)
    if query_timezone is not None:
        body["query_timezone"] = query_timezone
    if vis_config is not None:
        body["vis_config"] = vis_config

    q = await _client().request(
        "POST",
        "/queries",
        params={"fields": "id,slug,share_url,expanded_share_url"},
        json=body,
    )
    return {
        "id": q.get("id"),
        "slug": q.get("slug"),
        "share_url": q.get("share_url"),
        "expanded_share_url": q.get("expanded_share_url"),
    }


# ---------------------------------------------------------------------------
# run_dashboard — execute every tile and aggregate the results
# ---------------------------------------------------------------------------

@_register
async def run_dashboard(
    dashboard_id: str,
    result_format: str = "json",
) -> dict[str, Any]:
    """Run every query-backed tile on a dashboard and return aggregated data.

    There is no single Looker endpoint for this — we GET the dashboard's
    elements, then run each element's underlying query in parallel and
    return a `{element_id: {title, query_id, data}}` map.

    Skips text/markdown tiles (no query). Tiles that error are returned with
    `data: None` and an `error` key so partial failure doesn't sink the call.

    :param dashboard_id: The dashboard id.
    :param result_format: One of `json`, `json_detail`, `csv`, `txt`, `html`,
        `md`, `xlsx`, `sql`. Default `json`.
    """
    elements = await _client().request(
        "GET",
        f"/dashboards/{dashboard_id}/dashboard_elements",
        params={"fields": "id,title,type,query_id,result_maker_id,note_text"},
        json=None,
    )
    if not isinstance(elements, list):
        elements = []

    async def _run_one(el: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        eid = str(el.get("id") or "")
        qid = el.get("query_id")
        out: dict[str, Any] = {
            "title": el.get("title"),
            "type": el.get("type"),
            "query_id": qid,
        }
        if not qid:
            out["data"] = None
            out["skipped"] = "no query_id (text/markdown tile or merge/look-backed)"
            return eid, out
        try:
            out["data"] = await _client().request(
                "GET",
                f"/queries/{qid}/run/{result_format}",
                params=None,
                json=None,
            )
        except Exception as e:  # noqa: BLE001
            out["data"] = None
            out["error"] = str(e)
        return eid, out

    pairs = await asyncio.gather(*(_run_one(el) for el in elements))
    return {
        "dashboard_id": dashboard_id,
        "result_format": result_format,
        "tile_count": len(elements),
        "tiles": dict(pairs),
    }


# ---------------------------------------------------------------------------
# generate_embed_url — build an embed URL for Looker content
# ---------------------------------------------------------------------------

_EMBED_TYPES = {"dashboards", "looks", "explore"}


@_register
async def generate_embed_url(type: str, id: str) -> dict[str, str]:
    """Build a private embed URL for Looker content.

    Returns `<base_url>/embed/<type>/<id>`, which renders the content in
    embed (chrome-less) mode. The viewer must be authenticated to the
    Looker instance — this is NOT an SSO-signed URL for anonymous users.
    For SSO embedding, sign the URL client-side with the embed secret.

    :param type: One of `dashboards`, `looks`, `explore`. For `explore`,
        pass `id` as `<model>/<explore>`.
    :param id: Numeric id (dashboards/looks) or `<model>/<explore>` (explore).
    """
    if type not in _EMBED_TYPES:
        raise ValueError(f"type must be one of {sorted(_EMBED_TYPES)}; got {type!r}")
    base = _client().base_url
    return {
        "type": type,
        "id": id,
        "url": f"{base}/embed/{type}/{id}",
    }
