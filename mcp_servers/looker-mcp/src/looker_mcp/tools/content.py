"""Auto-generated from Looker OpenAPI spec — tag: Content.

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
async def all_content_metadata_accesses(
    content_metadata_id: str,
    fields: str | None = None,
) -> Any:
    """Get All Content Metadata Accesses

    GET /content_metadata_access

    ### All content metadata access records for a content metadata item.
    :param content_metadata_id: Id of content metadata
    :param fields: Requested fields.
    """
    params = {
        "content_metadata_id": content_metadata_id,
        "fields": fields,
    }
    return await _client().request("GET", "/content_metadata_access", params=params, json=None)

@_register
async def all_content_metadatas(
    parent_id: str,
    fields: str | None = None,
) -> Any:
    """Get All Content Metadatas

    GET /content_metadata

    ### Get information about all content metadata in a space.
    :param parent_id: Parent space of content.
    :param fields: Requested fields.
    """
    params = {
        "parent_id": parent_id,
        "fields": fields,
    }
    return await _client().request("GET", "/content_metadata", params=params, json=None)

@_register
async def content_favorite(
    content_favorite_id: str,
    fields: str | None = None,
) -> Any:
    """Get Favorite Content

    GET /content_favorite/{content_favorite_id}

    ### Get favorite content by its id
    :param content_favorite_id: Id of favorite content
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/content_favorite/{content_favorite_id}", params=params, json=None)

@_register
async def content_metadata(
    content_metadata_id: str,
    fields: str | None = None,
) -> Any:
    """Get Content Metadata

    GET /content_metadata/{content_metadata_id}

    ### Get information about an individual content metadata record.
    :param content_metadata_id: Id of content metadata
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/content_metadata/{content_metadata_id}", params=params, json=None)

@_register
async def content_summary(
    fields: str | None = None,
    limit: int | None = None,
    offset: int | None = None,
    target_group_id: str | None = None,
    target_user_id: str | None = None,
    target_content_type: str | None = None,
    sorts: str | None = None,
) -> Any:
    """Search Content Summaries

    GET /content_summary

    ### Get Content Summary

    Retrieves a collection of content items related to user activity and engagement, such as recently viewed content,
    favorites and scheduled items.
    :param fields: Comma-delimited names of fields to return in responses. Omit for all fields
    :param limit: Number of results to return. (used with offset)
    :param offset: Number of results to skip before returning any. (used with limit)
    :param target_group_id: Match group id
    :param target_user_id: Match user id
    :param target_content_type: Content type to match, options are: look, dashboard. Can be provided as a comma delimited list.
    :param sorts: Fields to sort by
    """
    params = {
        "fields": fields,
        "limit": limit,
        "offset": offset,
        "target_group_id": target_group_id,
        "target_user_id": target_user_id,
        "target_content_type": target_content_type,
        "sorts": sorts,
    }
    return await _client().request("GET", "/content_summary", params=params, json=None)

@_register
async def content_thumbnail(
    type_: str,
    resource_id: str,
    reload: str | None = None,
    theme: str | None = None,
    result_format_: str | None = None,
    width: int | None = None,
    height: int | None = None,
) -> Any:
    """Get Content Thumbnail

    GET /content_thumbnail/{type}/{resource_id}

    ### Get an image representing the contents of a dashboard or look.

    The returned thumbnail is an abstract representation of the contents of a dashboard or look and does not
    reflect the actual data displayed in the respective visualizations.
    :param type_: Either dashboard or look
    :param resource_id: ID of the dashboard or look to render
    :param reload: Whether or not to refresh the rendered image with the latest content
    :param theme: Light or dark background. Default is "light"
    :param result_format_: A value of png produces a thumbnail in PNG format instead of SVG (default)
    :param width: The width of the image if format is supplied
    :param height: The height of the image if format is supplied
    """
    params = {
        "reload": reload,
        "theme": theme,
        "format": result_format_,
        "width": width,
        "height": height,
    }
    return await _client().request("GET", f"/content_thumbnail/{type_}/{resource_id}", params=params, json=None)

@_register
async def content_validation(
    fields: str | None = None,
    project_names: list | None = None,
    space_ids: list | None = None,
) -> Any:
    """Validate Content

    GET /content_validation

    ### Validate All Content

    Performs validation of all looks and dashboards
    Returns a list of errors found as well as metadata about the content validation run.
    :param fields: Requested fields.
    :param project_names: Optional list of project names to filter by
    :param space_ids: Optional list of space ids to filter by
    """
    params = {
        "fields": fields,
        "project_names": project_names,
        "space_ids": space_ids,
    }
    return await _client().request("GET", "/content_validation", params=params, json=None)

@_register
async def create_content_favorite(body: dict[str, Any] | list[Any]) -> Any:
    """Create Favorite Content

    POST /content_favorite

    ### Create favorite content
    :param body: Favorite Content
    """
    params = None
    return await _client().request("POST", "/content_favorite", params=params, json=body)

@_register
async def create_content_metadata_access(
    body: dict[str, Any] | list[Any],
    send_boards_notification_email: bool | None = None,
) -> Any:
    """Create Content Metadata Access

    POST /content_metadata_access

    ### Create content metadata access.
    :param body: Content Metadata Access
    :param send_boards_notification_email: Optionally sends notification email when granting access to a board.
    """
    params = {
        "send_boards_notification_email": send_boards_notification_email,
    }
    return await _client().request("POST", "/content_metadata_access", params=params, json=body)

@_register
async def search_content(
    terms: str,
    fields: str | None = None,
    types: str | None = None,
    limit: int | None = None,
    offset: int | None = None,
    page: int | None = None,
    per_page: int | None = None,
) -> Any:
    """Search Content

    GET /content/{terms}

    ### Search across looks, dashboards, and lookml dashboards. The terms field will be matched against the
    title and description of the content and the closest results are returned. Content that has been frequently
    viewed and those pieces of content stored in public folders will be ranked more highly in the results.

    This endpoint does not return a full description of these content types. For more specific information
    about each type please refer to the individual content specific API endpoints.

    Get the **full details** of a specific dashboard (or lookml dashboard) by id with [dashboard()](#!/Dashboard/dashboard)
    Get the **full details** of a specific look by id with [look()](#!/Look/look)
    :param terms: Search terms
    :param fields: Requested fields.
    :param types: Content types requested (dashboard, look, lookml_dashboard).
    :param limit: Number of results to return. (used with offset and takes priority over page and per_page)
    :param offset: Number of results to skip before returning any. (used with limit and takes priority over page and per_page)
    :param page: DEPRECATED. Use limit and offset instead. Return only page N of paginated results
    :param per_page: DEPRECATED. Use limit and offset instead. Return N rows of data per page
    """
    params = {
        "fields": fields,
        "types": types,
        "limit": limit,
        "offset": offset,
        "page": page,
        "per_page": per_page,
    }
    return await _client().request("GET", f"/content/{terms}", params=params, json=None)

@_register
async def search_content_favorites(
    id_: str | None = None,
    user_id: str | None = None,
    content_metadata_id: str | None = None,
    dashboard_id: str | None = None,
    look_id: str | None = None,
    board_id: str | None = None,
    lookml_dashboard_id: str | None = None,
    include_board_items: bool | None = None,
    limit: int | None = None,
    offset: int | None = None,
    sorts: str | None = None,
    fields: str | None = None,
    filter_or: bool | None = None,
) -> Any:
    """Search Favorite Contents

    GET /content_favorite/search

    ### Search Favorite Content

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
    :param id_: Match content favorite id(s)
    :param user_id: Match user id(s). To create a list of multiple ids, use commas as separators
    :param content_metadata_id: Match content metadata id(s). To create a list of multiple ids, use commas as separators
    :param dashboard_id: Match dashboard id(s). To create a list of multiple ids, use commas as separators
    :param look_id: Match look id(s). To create a list of multiple ids, use commas as separators
    :param board_id: Match board id(s). To create a list of multiple ids, use commas as separators
    :param lookml_dashboard_id: Match lookml dashboard id(s). To create a list of multiple ids, use commas as separators
    :param include_board_items: If true, and board_id is provided, returns the content favorites for all items on the board. If false, returns the content favorite for the board itself.
    :param limit: Number of results to return. (used with offset)
    :param offset: Number of results to skip before returning any. (used with limit)
    :param sorts: Fields to sort by.
    :param fields: Requested fields.
    :param filter_or: Combine given search criteria in a boolean OR expression
    """
    params = {
        "id": id_,
        "user_id": user_id,
        "content_metadata_id": content_metadata_id,
        "dashboard_id": dashboard_id,
        "look_id": look_id,
        "board_id": board_id,
        "lookml_dashboard_id": lookml_dashboard_id,
        "include_board_items": include_board_items,
        "limit": limit,
        "offset": offset,
        "sorts": sorts,
        "fields": fields,
        "filter_or": filter_or,
    }
    return await _client().request("GET", "/content_favorite/search", params=params, json=None)

@_register
async def search_content_views(
    view_count: str | None = None,
    group_id: str | None = None,
    look_id: str | None = None,
    dashboard_id: str | None = None,
    content_metadata_id: str | None = None,
    start_of_week_date: str | None = None,
    all_time: bool | None = None,
    user_id: str | None = None,
    fields: str | None = None,
    limit: int | None = None,
    offset: int | None = None,
    sorts: str | None = None,
    filter_or: bool | None = None,
) -> Any:
    """Search Content Views

    GET /content_view/search

    ### Search Content Views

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
    :param view_count: Match view count
    :param group_id: Match Group Id
    :param look_id: Match look_id
    :param dashboard_id: Match dashboard_id
    :param content_metadata_id: Match content metadata id
    :param start_of_week_date: Match start of week date (format is "YYYY-MM-DD")
    :param all_time: True if only all time view records should be returned
    :param user_id: Match user id
    :param fields: Requested fields
    :param limit: Number of results to return. Use with `offset` to manage pagination of results
    :param offset: Number of results to skip before returning data
    :param sorts: Fields to sort by
    :param filter_or: Combine given search criteria in a boolean OR expression
    """
    params = {
        "view_count": view_count,
        "group_id": group_id,
        "look_id": look_id,
        "dashboard_id": dashboard_id,
        "content_metadata_id": content_metadata_id,
        "start_of_week_date": start_of_week_date,
        "all_time": all_time,
        "user_id": user_id,
        "fields": fields,
        "limit": limit,
        "offset": offset,
        "sorts": sorts,
        "filter_or": filter_or,
    }
    return await _client().request("GET", "/content_view/search", params=params, json=None)

@_register
async def update_content_metadata(
    content_metadata_id: str,
    body: dict[str, Any] | list[Any],
) -> Any:
    """Update Content Metadata

    PATCH /content_metadata/{content_metadata_id}

    ### Move a piece of content.
    :param content_metadata_id: Id of content metadata
    :param body: Content Metadata
    """
    params = None
    return await _client().request("PATCH", f"/content_metadata/{content_metadata_id}", params=params, json=body)

@_register
async def update_content_metadata_access(
    content_metadata_access_id: str,
    body: dict[str, Any] | list[Any],
) -> Any:
    """Update Content Metadata Access

    PUT /content_metadata_access/{content_metadata_access_id}

    ### Update type of access for content metadata.
    :param content_metadata_access_id: Id of content metadata access
    :param body: Content Metadata Access
    """
    params = None
    return await _client().request("PUT", f"/content_metadata_access/{content_metadata_access_id}", params=params, json=body)

@_register
async def vector_thumbnail(
    type_: str,
    resource_id: str,
    reload: str | None = None,
) -> Any:
    """Get Vector Thumbnail

    GET /vector_thumbnail/{type}/{resource_id}

    ### Get a vector image representing the contents of a dashboard or look.

    # DEPRECATED:  Use [content_thumbnail()](#!/Content/content_thumbnail)

    The returned thumbnail is an abstract representation of the contents of a dashboard or look and does not
    reflect the actual data displayed in the respective visualizations.
    :param type_: Either dashboard or look
    :param resource_id: ID of the dashboard or look to render
    :param reload: Whether or not to refresh the rendered image with the latest content
    """
    params = {
        "reload": reload,
    }
    return await _client().request("GET", f"/vector_thumbnail/{type_}/{resource_id}", params=params, json=None)

