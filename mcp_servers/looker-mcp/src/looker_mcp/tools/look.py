"""Auto-generated from Looker OpenAPI spec — tag: Look.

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
async def all_looks(fields: str | None = None) -> Any:
    """Get All Looks

    GET /looks

    ### Get information about all active Looks

    Returns an array of **abbreviated Look objects** describing all the looks that the caller has access to. Soft-deleted Looks are **not** included.

    Get the **full details** of a specific look by id with [look(id)](#!/Look/look)

    Find **soft-deleted looks** with [search_looks()](#!/Look/search_looks)
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", "/looks", params=params, json=None)

@_register
async def copy_look(
    look_id: str,
    folder_id: str | None = None,
) -> Any:
    """Copy Look

    POST /looks/{look_id}/copy

    ### Copy an existing look

    Creates a copy of an existing look, in a specified folder, and returns the copied look.

    `look_id` and `folder_id` are required.

    `look_id` and `folder_id` must already exist, and `folder_id` must be different from the current `folder_id` of the dashboard.
    :param look_id: Look id to copy.
    :param folder_id: Folder id to copy to.
    """
    params = {
        "folder_id": folder_id,
    }
    return await _client().request("POST", f"/looks/{look_id}/copy", params=params, json=None)

@_register
async def create_look(
    body: dict[str, Any] | list[Any],
    fields: str | None = None,
) -> Any:
    """Create Look

    POST /looks

    ### Create a Look

    To create a look to display query data, first create the query with [create_query()](#!/Query/create_query)
    then assign the query's id to the `query_id` property in the call to `create_look()`.

    To place the look into a particular space, assign the space's id to the `space_id` property
    in the call to `create_look()`.
    :param body: Look
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("POST", "/looks", params=params, json=body)

@_register
async def look(
    look_id: str,
    fields: str | None = None,
) -> Any:
    """Get Look

    GET /looks/{look_id}

    ### Get a Look.

    Returns detailed information about a Look and its associated Query.
    :param look_id: Id of look
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/looks/{look_id}", params=params, json=None)

@_register
async def move_look(
    look_id: str,
    folder_id: str,
) -> Any:
    """Move Look

    PATCH /looks/{look_id}/move

    ### Move an existing look

    Moves a look to a specified folder, and returns the moved look.

    `look_id` and `folder_id` are required.
    `look_id` and `folder_id` must already exist, and `folder_id` must be different from the current `folder_id` of the dashboard.
    :param look_id: Look id to move.
    :param folder_id: Folder id to move to.
    """
    params = {
        "folder_id": folder_id,
    }
    return await _client().request("PATCH", f"/looks/{look_id}/move", params=params, json=None)

@_register
async def run_look(
    look_id: str,
    result_format: str,
    limit: int | None = None,
    apply_formatting: bool | None = None,
    apply_vis: bool | None = None,
    cache: bool | None = None,
    image_width: int | None = None,
    image_height: int | None = None,
    generate_drill_links: bool | None = None,
    force_production: bool | None = None,
    cache_only: bool | None = None,
    path_prefix: str | None = None,
    rebuild_pdts: bool | None = None,
    server_table_calcs: bool | None = None,
) -> Any:
    """Run Look

    GET /looks/{look_id}/run/{result_format}

    ### Run a Look

    Runs a given look's query and returns the results in the requested format.

    Supported formats:

    | result_format | Description
    | :-----------: | :--- |
    | json | Plain json
    | json_bi | (*RECOMMENDED*) Row data plus metadata describing the fields, pivots, table calcs, and other aspects of the query. See JsonBi type for schema
    | json_detail | (*LEGACY*) Row data plus metadata describing the fields, pivots, table calcs, and other aspects of the query
    | csv | Comma separated values with a header
    | txt | Tab separated values with a header
    | html | Simple html
    | md | Simple markdown
    | xlsx | MS Excel spreadsheet
    | sql | Returns the generated SQL rather than running the query
    | png | A PNG image of the visualization of the query
    | jpg | A JPG image of the visualization of the query
    :param look_id: Id of look
    :param result_format: Format of result
    :param limit: Row limit (may override the limit in the saved query).
    :param apply_formatting: Apply model-specified formatting to each result.
    :param apply_vis: Apply visualization options to results.
    :param cache: Get results from cache if available.
    :param image_width: Render width for image formats.
    :param image_height: Render height for image formats.
    :param generate_drill_links: Generate drill links (only applicable to 'json_detail' format.
    :param force_production: Force use of production models even if the user is in development mode. Note that this flag being false does not guarantee development models will be used.
    :param cache_only: Retrieve any results from cache even if the results have expired.
    :param path_prefix: Prefix to use for drill links (url encoded).
    :param rebuild_pdts: Rebuild PDTS used in query.
    :param server_table_calcs: Perform table calculations on query results
    """
    params = {
        "limit": limit,
        "apply_formatting": apply_formatting,
        "apply_vis": apply_vis,
        "cache": cache,
        "image_width": image_width,
        "image_height": image_height,
        "generate_drill_links": generate_drill_links,
        "force_production": force_production,
        "cache_only": cache_only,
        "path_prefix": path_prefix,
        "rebuild_pdts": rebuild_pdts,
        "server_table_calcs": server_table_calcs,
    }
    return await _client().request("GET", f"/looks/{look_id}/run/{result_format}", params=params, json=None)

@_register
async def search_looks(
    id_: str | None = None,
    title: str | None = None,
    description: str | None = None,
    content_favorite_id: str | None = None,
    folder_id: str | None = None,
    user_id: str | None = None,
    view_count: str | None = None,
    deleted: bool | None = None,
    query_id: str | None = None,
    curate: bool | None = None,
    last_viewed_at: str | None = None,
    fields: str | None = None,
    page: int | None = None,
    per_page: int | None = None,
    limit: int | None = None,
    offset: int | None = None,
    sorts: str | None = None,
    filter_or: bool | None = None,
) -> Any:
    """Search Looks

    GET /looks/search

    ### Search Looks

    Returns an **array of Look objects** that match the specified search criteria.

    If multiple search params are given and `filter_or` is FALSE or not specified,
    search params are combined in a logical AND operation.
    Only rows that match *all* search param criteria will be returned.

    If `filter_or` is TRUE, multiple search params are combined in a logical OR operation.
    Results will include rows that match **any** of the search criteria.

    String search params use case-insensitive matching.
    String search params can contain `%` and '_' as SQL LIKE pattern match wildcard expressions.
    example="dan%" will match "danger" and "Danzig" but not "David"
    example="D_m%" will match "Damage" and "dump"

    Integer search params can accept a single value or a comma separated list of values. The multiple
    values will be combined under a logical OR operation - results will match at least one of
    the given values.

    Most search params can accept "IS NULL" and "NOT NULL" as special expressions to match
    or exclude (respectively) rows where the column is null.

    Boolean search params accept only "true" and "false" as values.


    Get a **single look** by id with [look(id)](#!/Look/look)
    :param id_: Match look id.
    :param title: Match Look title.
    :param description: Match Look description.
    :param content_favorite_id: Select looks with a particular content favorite id
    :param folder_id: Select looks in a particular folder.
    :param user_id: Select looks created by a particular user.
    :param view_count: Select looks with particular view_count value
    :param deleted: Select soft-deleted looks
    :param query_id: Select looks that reference a particular query by query_id
    :param curate: Exclude items that exist only in personal spaces other than the users
    :param last_viewed_at: Select looks based on when they were last viewed
    :param fields: Requested fields.
    :param page: DEPRECATED. Use limit and offset instead. Return only page N of paginated results
    :param per_page: DEPRECATED. Use limit and offset instead. Return N rows of data per page
    :param limit: Number of results to return. (used with offset and takes priority over page and per_page)
    :param offset: Number of results to skip before returning any. (used with limit and takes priority over page and per_page)
    :param sorts: One or more fields to sort results by. Sortable fields: [:title, :user_id, :id, :created_at, :space_id, :folder_id, :description, :updated_at, :last_updater_id, :view_count, :favorite_count, :content_favorite_id, :deleted, :deleted_at, :last_viewed_at, :last_accessed_at, :query_id, :certification_status]
    :param filter_or: Combine given search criteria in a boolean OR expression
    """
    params = {
        "id": id_,
        "title": title,
        "description": description,
        "content_favorite_id": content_favorite_id,
        "folder_id": folder_id,
        "user_id": user_id,
        "view_count": view_count,
        "deleted": deleted,
        "query_id": query_id,
        "curate": curate,
        "last_viewed_at": last_viewed_at,
        "fields": fields,
        "page": page,
        "per_page": per_page,
        "limit": limit,
        "offset": offset,
        "sorts": sorts,
        "filter_or": filter_or,
    }
    return await _client().request("GET", "/looks/search", params=params, json=None)

@_register
async def update_look(
    look_id: str,
    body: dict[str, Any] | list[Any],
    fields: str | None = None,
) -> Any:
    """Update Look

    PATCH /looks/{look_id}

    ### Modify a Look

    Use this function to modify parts of a look. Property values given in a call to `update_look` are
    applied to the existing look, so there's no need to include properties whose values are not changing.
    It's best to specify only the properties you want to change and leave everything else out
    of your `update_look` call. **Look properties marked 'read-only' will be ignored.**

    When a user deletes a look in the Looker UI, the look data remains in the database but is
    marked with a deleted flag ("soft-deleted"). Soft-deleted looks can be undeleted (by an admin)
    if the delete was in error.

    To soft-delete a look via the API, use [update_look()](#!/Look/update_look) to change the look's `deleted` property to `true`.
    You can undelete a look by calling `update_look` to change the look's `deleted` property to `false`.

    Soft-deleted looks are excluded from the results of [all_looks()](#!/Look/all_looks) and [search_looks()](#!/Look/search_looks), so they
    essentially disappear from view even though they still reside in the db.
    You can pass `deleted: true` as a parameter to [search_looks()](#!/Look/search_looks) to list soft-deleted looks.

    NOTE: [delete_look()](#!/Look/delete_look) performs a "hard delete" - the look data is removed from the Looker
    database and destroyed. There is no "undo" for `delete_look()`.
    :param look_id: Id of look
    :param body: Look
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("PATCH", f"/looks/{look_id}", params=params, json=body)

@_register
async def update_look_certification(
    look_id: str,
    body: dict[str, Any] | list[Any],
) -> Any:
    """Update Look Certification

    PATCH /looks/{look_id}/certification

    ### Update look certification
    :param look_id: Look id to update certification.
    :param body: Certification Data
    """
    params = None
    return await _client().request("PATCH", f"/looks/{look_id}/certification", params=params, json=body)

