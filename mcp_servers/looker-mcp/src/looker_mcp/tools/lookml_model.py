"""Auto-generated from Looker OpenAPI spec — tag: LookmlModel.

Re-generate via `python3 codegen.py`. Do not edit by hand.
"""
from __future__ import annotations

from typing import Any

from looker_mcp.client import get_shared as _client

_REGISTERED: list = []


def _register(fn):
    _REGISTERED.append(fn)
    return fn


def register(mcp) -> int:
    """Attach this module's tools to `mcp`. Returns the tool count."""
    for fn in _REGISTERED:
        mcp.tool()(fn)
    return len(_REGISTERED)


@_register
async def all_lookml_models(
    fields: str | None = None,
    limit: int | None = None,
    offset: int | None = None,
    exclude_empty: bool | None = None,
    exclude_hidden: bool | None = None,
    include_internal: bool | None = None,
    include_self_service: bool | None = None,
) -> Any:
    """Get All LookML Models

    GET /lookml_models

    ### Get information about all lookml models.
    :param fields: Requested fields.
    :param limit: Number of results to return. (can be used with offset)
    :param offset: Number of results to skip before returning any. (Defaults to 0 if not set when limit is used)
    :param exclude_empty: Whether or not to exclude models with no explores from the response (Defaults to false)
    :param exclude_hidden: Whether or not to exclude hidden explores from the response (Defaults to false)
    :param include_internal: Whether or not to include built-in models such as System Activity (Defaults to false)
    :param include_self_service: Whether or not to include self service models (Defaults to false)
    """
    params = {
        "fields": fields,
        "limit": limit,
        "offset": offset,
        "exclude_empty": exclude_empty,
        "exclude_hidden": exclude_hidden,
        "include_internal": include_internal,
        "include_self_service": include_self_service,
    }
    return await _client().request("GET", "/lookml_models", params=params, json=None)

@_register
async def create_lookml_model(body: dict[str, Any] | list[Any]) -> Any:
    """Create LookML Model

    POST /lookml_models

    ### Create a lookml model using the specified configuration.
    :param body: LookML Model
    """
    params = None
    return await _client().request("POST", "/lookml_models", params=params, json=body)

@_register
async def lookml_model(
    lookml_model_name: str,
    fields: str | None = None,
) -> Any:
    """Get LookML Model

    GET /lookml_models/{lookml_model_name}

    ### Get information about a lookml model.
    :param lookml_model_name: Name of lookml model.
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/lookml_models/{lookml_model_name}", params=params, json=None)

@_register
async def lookml_model_explore(
    lookml_model_name: str,
    explore_name: str,
    fields: str | None = None,
    add_drills_metadata: bool | None = None,
) -> Any:
    """Get LookML Model Explore

    GET /lookml_models/{lookml_model_name}/explores/{explore_name}

    ### Get information about a lookml model explore.
    :param lookml_model_name: Name of lookml model.
    :param explore_name: Name of explore.
    :param fields: Requested fields.
    :param add_drills_metadata: Whether response should include drill field metadata.
    """
    params = {
        "fields": fields,
        "add_drills_metadata": add_drills_metadata,
    }
    return await _client().request("GET", f"/lookml_models/{lookml_model_name}/explores/{explore_name}", params=params, json=None)

@_register
async def update_lookml_model(
    lookml_model_name: str,
    body: dict[str, Any] | list[Any],
) -> Any:
    """Update LookML Model

    PATCH /lookml_models/{lookml_model_name}

    ### Update a lookml model using the specified configuration.
    :param lookml_model_name: Name of lookml model.
    :param body: LookML Model
    """
    params = None
    return await _client().request("PATCH", f"/lookml_models/{lookml_model_name}", params=params, json=body)

