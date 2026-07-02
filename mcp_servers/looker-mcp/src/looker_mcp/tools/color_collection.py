"""Auto-generated from Looker OpenAPI spec — tag: ColorCollection.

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
async def all_color_collections(fields: str | None = None) -> Any:
    """Get all Color Collections

    GET /color_collections

    ### Get an array of all existing Color Collections
    Get a **single** color collection by id with [ColorCollection](#!/ColorCollection/color_collection)

    Get all **standard** color collections with [ColorCollection](#!/ColorCollection/color_collections_standard)

    Get all **custom** color collections with [ColorCollection](#!/ColorCollection/color_collections_custom)

    **Note**: Only an API user with the Admin role can call this endpoint. Unauthorized requests will return `Not Found` (404) errors.
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", "/color_collections", params=params, json=None)

@_register
async def color_collection(
    collection_id: str,
    fields: str | None = None,
) -> Any:
    """Get Color Collection by ID

    GET /color_collections/{collection_id}

    ### Get a Color Collection by ID

    Use this to retrieve a specific Color Collection.
    Get a **single** color collection by id with [ColorCollection](#!/ColorCollection/color_collection)

    Get all **standard** color collections with [ColorCollection](#!/ColorCollection/color_collections_standard)

    Get all **custom** color collections with [ColorCollection](#!/ColorCollection/color_collections_custom)

    **Note**: Only an API user with the Admin role can call this endpoint. Unauthorized requests will return `Not Found` (404) errors.
    :param collection_id: Id of Color Collection
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/color_collections/{collection_id}", params=params, json=None)

@_register
async def color_collections_custom(fields: str | None = None) -> Any:
    """Get all Custom Color Collections

    GET /color_collections/custom

    ### Get an array of all existing **Custom** Color Collections
    Get a **single** color collection by id with [ColorCollection](#!/ColorCollection/color_collection)

    Get all **standard** color collections with [ColorCollection](#!/ColorCollection/color_collections_standard)

    **Note**: Only an API user with the Admin role can call this endpoint. Unauthorized requests will return `Not Found` (404) errors.
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", "/color_collections/custom", params=params, json=None)

@_register
async def color_collections_standard(fields: str | None = None) -> Any:
    """Get all Standard Color Collections

    GET /color_collections/standard

    ### Get an array of all existing **Standard** Color Collections
    Get a **single** color collection by id with [ColorCollection](#!/ColorCollection/color_collection)

    Get all **custom** color collections with [ColorCollection](#!/ColorCollection/color_collections_custom)

    **Note**: Only an API user with the Admin role can call this endpoint. Unauthorized requests will return `Not Found` (404) errors.
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", "/color_collections/standard", params=params, json=None)

@_register
async def create_color_collection(body: dict[str, Any] | list[Any]) -> Any:
    """Create ColorCollection

    POST /color_collections

    ### Create a custom color collection with the specified information

    Creates a new custom color collection object, returning the details, including the created id.

    **Update** an existing color collection with [Update Color Collection](#!/ColorCollection/update_color_collection)

    **Permanently delete** an existing custom color collection with [Delete Color Collection](#!/ColorCollection/delete_color_collection)

    **Note**: Only an API user with the Admin role can call this endpoint. Unauthorized requests will return `Not Found` (404) errors.
    :param body: ColorCollection
    """
    params = None
    return await _client().request("POST", "/color_collections", params=params, json=body)

@_register
async def default_color_collection() -> Any:
    """Get Default Color Collection

    GET /color_collections/default

    ### Get the default color collection

    Use this to retrieve the default Color Collection.

    Set the default color collection with [ColorCollection](#!/ColorCollection/set_default_color_collection)
    """
    params = None
    return await _client().request("GET", "/color_collections/default", params=params, json=None)

@_register
async def set_default_color_collection(collection_id: str) -> Any:
    """Set Default Color Collection

    PUT /color_collections/default

    ### Set the global default Color Collection by ID

    Returns the new specified default Color Collection object.
    **Note**: Only an API user with the Admin role can call this endpoint. Unauthorized requests will return `Not Found` (404) errors.
    :param collection_id: ID of color collection to set as default
    """
    params = {
        "collection_id": collection_id,
    }
    return await _client().request("PUT", "/color_collections/default", params=params, json=None)

@_register
async def update_color_collection(
    collection_id: str,
    body: dict[str, Any] | list[Any],
) -> Any:
    """Update Custom Color collection

    PATCH /color_collections/{collection_id}

    ### Update a custom color collection by id.
    **Note**: Only an API user with the Admin role can call this endpoint. Unauthorized requests will return `Not Found` (404) errors.
    :param collection_id: Id of Custom Color Collection
    :param body: ColorCollection
    """
    params = None
    return await _client().request("PATCH", f"/color_collections/{collection_id}", params=params, json=body)

