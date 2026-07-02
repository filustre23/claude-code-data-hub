"""Auto-generated from Looker OpenAPI spec — tag: Folder.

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
async def all_folders(fields: str | None = None) -> Any:
    """Get All Folders

    GET /folders

    ### Get information about all folders.

    All personal folders will be returned.
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", "/folders", params=params, json=None)

@_register
async def create_folder(body: dict[str, Any] | list[Any]) -> Any:
    """Create Folder

    POST /folders

    ### Create a folder with specified information.

    Caller must have permission to edit the parent folder and to create folders, otherwise the request
    returns 404 Not Found.
    :param body: Folder parameters
    """
    params = None
    return await _client().request("POST", "/folders", params=params, json=body)

@_register
async def folder(
    folder_id: str,
    fields: str | None = None,
) -> Any:
    """Get Folder

    GET /folders/{folder_id}

    ### Get information about the folder with a specific id.
    :param folder_id: Id of folder
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/folders/{folder_id}", params=params, json=None)

@_register
async def folder_ancestors(
    folder_id: str,
    fields: str | None = None,
) -> Any:
    """Get Folder Ancestors

    GET /folders/{folder_id}/ancestors

    ### Get the ancestors of a folder
    :param folder_id: Id of folder
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/folders/{folder_id}/ancestors", params=params, json=None)

@_register
async def folder_children(
    folder_id: str,
    fields: str | None = None,
    page: int | None = None,
    per_page: int | None = None,
    limit: int | None = None,
    offset: int | None = None,
    sorts: str | None = None,
) -> Any:
    """Get Folder Children

    GET /folders/{folder_id}/children

    ### Get the children of a folder.
    :param folder_id: Id of folder
    :param fields: Requested fields.
    :param page: DEPRECATED. Use limit and offset instead. Return only page N of paginated results
    :param per_page: DEPRECATED. Use limit and offset instead. Return N rows of data per page
    :param limit: Number of results to return. (used with offset and takes priority over page and per_page)
    :param offset: Number of results to skip before returning any. (used with limit and takes priority over page and per_page)
    :param sorts: Fields to sort by.
    """
    params = {
        "fields": fields,
        "page": page,
        "per_page": per_page,
        "limit": limit,
        "offset": offset,
        "sorts": sorts,
    }
    return await _client().request("GET", f"/folders/{folder_id}/children", params=params, json=None)

@_register
async def folder_children_search(
    folder_id: str,
    fields: str | None = None,
    sorts: str | None = None,
    name: str | None = None,
) -> Any:
    """Search Folder Children

    GET /folders/{folder_id}/children/search

    ### Search the children of a folder
    :param folder_id: Id of folder
    :param fields: Requested fields.
    :param sorts: Fields to sort by.
    :param name: Match folder name.
    """
    params = {
        "fields": fields,
        "sorts": sorts,
        "name": name,
    }
    return await _client().request("GET", f"/folders/{folder_id}/children/search", params=params, json=None)

@_register
async def folder_dashboards(
    folder_id: str,
    fields: str | None = None,
) -> Any:
    """Get Folder Dashboards

    GET /folders/{folder_id}/dashboards

    ### Get the dashboards in a folder
    :param folder_id: Id of folder
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/folders/{folder_id}/dashboards", params=params, json=None)

@_register
async def folder_looks(
    folder_id: str,
    fields: str | None = None,
) -> Any:
    """Get Folder Looks

    GET /folders/{folder_id}/looks

    ### Get all looks in a folder.
    In API 4.0+, all looks in a folder will be returned, excluding looks in the trash.
    :param folder_id: Id of folder
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/folders/{folder_id}/looks", params=params, json=None)

@_register
async def folder_parent(
    folder_id: str,
    fields: str | None = None,
) -> Any:
    """Get Folder Parent

    GET /folders/{folder_id}/parent

    ### Get the parent of a folder
    :param folder_id: Id of folder
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/folders/{folder_id}/parent", params=params, json=None)

@_register
async def search_folders(
    fields: str | None = None,
    page: int | None = None,
    per_page: int | None = None,
    limit: int | None = None,
    offset: int | None = None,
    sorts: str | None = None,
    name: str | None = None,
    id_: str | None = None,
    parent_id: str | None = None,
    creator_id: str | None = None,
    filter_or: bool | None = None,
    is_shared_root: bool | None = None,
    is_users_root: bool | None = None,
) -> Any:
    """Search Folders

    GET /folders/search

    Search for folders by creator id, parent id, name, etc
    :param fields: Requested fields.
    :param page: DEPRECATED. Use limit and offset instead. Return only page N of paginated results
    :param per_page: DEPRECATED. Use limit and offset instead. Return N rows of data per page
    :param limit: Number of results to return. (used with offset and takes priority over page and per_page)
    :param offset: Number of results to skip before returning any. (used with limit and takes priority over page and per_page)
    :param sorts: Fields to sort by.
    :param name: Match Space title.
    :param id_: Match Space id
    :param parent_id: Filter on a children of a particular folder.
    :param creator_id: Filter on folder created by a particular user.
    :param filter_or: Combine given search criteria in a boolean OR expression
    :param is_shared_root: Match is shared root
    :param is_users_root: Match is users root
    """
    params = {
        "fields": fields,
        "page": page,
        "per_page": per_page,
        "limit": limit,
        "offset": offset,
        "sorts": sorts,
        "name": name,
        "id": id_,
        "parent_id": parent_id,
        "creator_id": creator_id,
        "filter_or": filter_or,
        "is_shared_root": is_shared_root,
        "is_users_root": is_users_root,
    }
    return await _client().request("GET", "/folders/search", params=params, json=None)

@_register
async def update_folder(
    folder_id: str,
    body: dict[str, Any] | list[Any],
) -> Any:
    """Update Folder

    PATCH /folders/{folder_id}

    ### Update the folder with a specific id.
    :param folder_id: Id of folder
    :param body: Folder parameters
    """
    params = None
    return await _client().request("PATCH", f"/folders/{folder_id}", params=params, json=body)

