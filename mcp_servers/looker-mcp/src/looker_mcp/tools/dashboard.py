"""Auto-generated from Looker OpenAPI spec — tag: Dashboard.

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
async def all_dashboards(fields: str | None = None) -> Any:
    """Get All Dashboards

    GET /dashboards

    ### Get information about all active dashboards.

    Returns an array of **abbreviated dashboard objects**. Dashboards marked as deleted are excluded from this list.

    Get the **full details** of a specific dashboard by id with [dashboard()](#!/Dashboard/dashboard)

    Find **deleted dashboards** with [search_dashboards()](#!/Dashboard/search_dashboards)
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", "/dashboards", params=params, json=None)

@_register
async def copy_dashboard(
    dashboard_id: str,
    folder_id: str | None = None,
) -> Any:
    """Copy Dashboard

    POST /dashboards/{dashboard_id}/copy

    ### Copy an existing dashboard

    Creates a copy of an existing dashboard, in a specified folder, and returns the copied dashboard.

    `dashboard_id` is required, `dashboard_id` and `folder_id` must already exist if specified.
    `folder_id` will default to the existing folder.

    If a dashboard with the same title already exists in the target folder, the copy will have '(copy)'
      or '(copy <# of copies>)' appended.
    :param dashboard_id: Dashboard id to copy.
    :param folder_id: Folder id to copy to.
    """
    params = {
        "folder_id": folder_id,
    }
    return await _client().request("POST", f"/dashboards/{dashboard_id}/copy", params=params, json=None)

@_register
async def create_dashboard(body: dict[str, Any] | list[Any]) -> Any:
    """Create Dashboard

    POST /dashboards

    ### Create a new dashboard

    Creates a new dashboard object and returns the details of the newly created dashboard.

    `Title` and `space_id` are required fields.
    `Space_id` must contain the id of an existing space.
    A dashboard's `title` must be unique within the space in which it resides.

    If you receive a 422 error response when creating a dashboard, be sure to look at the
    response body for information about exactly which fields are missing or contain invalid data.

    You can **update** an existing dashboard with [update_dashboard()](#!/Dashboard/update_dashboard)

    You can **permanently delete** an existing dashboard with [delete_dashboard()](#!/Dashboard/delete_dashboard)
    :param body: Dashboard
    """
    params = None
    return await _client().request("POST", "/dashboards", params=params, json=body)

@_register
async def create_dashboard_element(
    body: dict[str, Any] | list[Any],
    fields: str | None = None,
    apply_filters: bool | None = None,
) -> Any:
    """Create DashboardElement

    POST /dashboard_elements

    ### Create a dashboard element on the dashboard with a specific id.
    :param body: DashboardElement
    :param fields: Requested fields.
    :param apply_filters: Apply relevant filters on dashboard to this tile
    """
    params = {
        "fields": fields,
        "apply_filters": apply_filters,
    }
    return await _client().request("POST", "/dashboard_elements", params=params, json=body)

@_register
async def create_dashboard_filter(
    body: dict[str, Any] | list[Any],
    fields: str | None = None,
) -> Any:
    """Create Dashboard Filter

    POST /dashboard_filters

    ### Create a dashboard filter on the dashboard with a specific id.
    :param body: Dashboard Filter
    :param fields: Requested fields
    """
    params = {
        "fields": fields,
    }
    return await _client().request("POST", "/dashboard_filters", params=params, json=body)

@_register
async def create_dashboard_from_lookml(body: dict[str, Any] | list[Any]) -> Any:
    """Create Dashboard from LookML

    POST /dashboards/from_lookml

    # DEPRECATED:  Use [import_dashboard_from_lookml()](#!/Dashboard/import_dashboard_from_lookml)
    :param body: DashboardLookML
    """
    params = None
    return await _client().request("POST", "/dashboards/from_lookml", params=params, json=body)

@_register
async def create_dashboard_layout(
    body: dict[str, Any] | list[Any],
    fields: str | None = None,
) -> Any:
    """Create DashboardLayout

    POST /dashboard_layouts

    ### Create a dashboard layout on the dashboard with a specific id.
    :param body: DashboardLayout
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("POST", "/dashboard_layouts", params=params, json=body)

@_register
async def dashboard(
    dashboard_id: str,
    fields: str | None = None,
) -> Any:
    """Get Dashboard

    GET /dashboards/{dashboard_id}

    ### Get information about a dashboard

    Returns the full details of the identified dashboard object

    Get a **summary list** of all active dashboards with [all_dashboards()](#!/Dashboard/all_dashboards)

    You can **Search** for dashboards with [search_dashboards()](#!/Dashboard/search_dashboards)
    :param dashboard_id: Id of dashboard
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/dashboards/{dashboard_id}", params=params, json=None)

@_register
async def dashboard_aggregate_table_lookml(dashboard_id: str) -> Any:
    """Get Aggregate Table LookML for a dashboard

    GET /dashboards/aggregate_table_lookml/{dashboard_id}

    ### Get Aggregate Table LookML for Each Query on a Dashboard

    Returns a JSON object that contains the dashboard id and Aggregate Table lookml
    :param dashboard_id: Id of dashboard
    """
    params = None
    return await _client().request("GET", f"/dashboards/aggregate_table_lookml/{dashboard_id}", params=params, json=None)

@_register
async def dashboard_dashboard_elements(
    dashboard_id: str,
    fields: str | None = None,
) -> Any:
    """Get All DashboardElements

    GET /dashboards/{dashboard_id}/dashboard_elements

    ### Get information about all the dashboard elements on a dashboard with a specific id.
    :param dashboard_id: Id of dashboard
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/dashboards/{dashboard_id}/dashboard_elements", params=params, json=None)

@_register
async def dashboard_dashboard_filters(
    dashboard_id: str,
    fields: str | None = None,
) -> Any:
    """Get All Dashboard Filters

    GET /dashboards/{dashboard_id}/dashboard_filters

    ### Get information about all the dashboard filters on a dashboard with a specific id.
    :param dashboard_id: Id of dashboard
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/dashboards/{dashboard_id}/dashboard_filters", params=params, json=None)

@_register
async def dashboard_dashboard_layouts(
    dashboard_id: str,
    fields: str | None = None,
) -> Any:
    """Get All DashboardLayouts

    GET /dashboards/{dashboard_id}/dashboard_layouts

    ### Get information about all the dashboard elements on a dashboard with a specific id.
    :param dashboard_id: Id of dashboard
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/dashboards/{dashboard_id}/dashboard_layouts", params=params, json=None)

@_register
async def dashboard_element(
    dashboard_element_id: str,
    fields: str | None = None,
) -> Any:
    """Get DashboardElement

    GET /dashboard_elements/{dashboard_element_id}

    ### Get information about the dashboard element with a specific id.
    :param dashboard_element_id: Id of dashboard element
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/dashboard_elements/{dashboard_element_id}", params=params, json=None)

@_register
async def dashboard_filter(
    dashboard_filter_id: str,
    fields: str | None = None,
) -> Any:
    """Get Dashboard Filter

    GET /dashboard_filters/{dashboard_filter_id}

    ### Get information about the dashboard filters with a specific id.
    :param dashboard_filter_id: Id of dashboard filters
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/dashboard_filters/{dashboard_filter_id}", params=params, json=None)

@_register
async def dashboard_layout(
    dashboard_layout_id: str,
    fields: str | None = None,
) -> Any:
    """Get DashboardLayout

    GET /dashboard_layouts/{dashboard_layout_id}

    ### Get information about the dashboard layouts with a specific id.
    :param dashboard_layout_id: Id of dashboard layouts
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/dashboard_layouts/{dashboard_layout_id}", params=params, json=None)

@_register
async def dashboard_layout_component(
    dashboard_layout_component_id: str,
    fields: str | None = None,
) -> Any:
    """Get DashboardLayoutComponent

    GET /dashboard_layout_components/{dashboard_layout_component_id}

    ### Get information about the dashboard elements with a specific id.
    :param dashboard_layout_component_id: Id of dashboard layout component
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/dashboard_layout_components/{dashboard_layout_component_id}", params=params, json=None)

@_register
async def dashboard_layout_dashboard_layout_components(
    dashboard_layout_id: str,
    fields: str | None = None,
) -> Any:
    """Get All DashboardLayoutComponents

    GET /dashboard_layouts/{dashboard_layout_id}/dashboard_layout_components

    ### Get information about all the dashboard layout components for a dashboard layout with a specific id.
    :param dashboard_layout_id: Id of dashboard layout component
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/dashboard_layouts/{dashboard_layout_id}/dashboard_layout_components", params=params, json=None)

@_register
async def dashboard_lookml(dashboard_id: str) -> Any:
    """Get lookml of a UDD

    GET /dashboards/lookml/{dashboard_id}

    ### Get lookml of a UDD

    Returns a JSON object that contains the dashboard id and the full lookml
    :param dashboard_id: Id of dashboard
    """
    params = None
    return await _client().request("GET", f"/dashboards/lookml/{dashboard_id}", params=params, json=None)

@_register
async def import_dashboard_from_lookml(body: dict[str, Any] | list[Any]) -> Any:
    """Import Dashboard from LookML

    POST /dashboards/lookml

    ### Creates a dashboard object based on LookML Dashboard YAML, and returns the details of the newly created dashboard.

    If a dashboard exists with the YAML-defined "preferred_slug", the new dashboard will overwrite it. Otherwise, a new
    dashboard will be created. Note that when a dashboard is overwritten, alerts will not be maintained.

    If a folder_id is specified: new dashboards will be placed in that folder, and overwritten dashboards will be moved to it
    If the folder_id isn't specified: new dashboards will be placed in the caller's personal folder, and overwritten dashboards
    will remain where they were

    LookML must contain valid LookML YAML code. It's recommended to use the LookML format returned
    from [dashboard_lookml()](#!/Dashboard/dashboard_lookml) as the input LookML (newlines replaced with
    ).

    Note that the created dashboard is not linked to any LookML Dashboard,
    i.e. [sync_lookml_dashboard()](#!/Dashboard/sync_lookml_dashboard) will not update dashboards created by this method.
    :param body: DashboardLookML
    """
    params = None
    return await _client().request("POST", "/dashboards/lookml", params=params, json=body)

@_register
async def import_lookml_dashboard(
    lookml_dashboard_id: str,
    space_id: str,
    body: dict[str, Any] | list[Any] | None = None,
    raw_locale: bool | None = None,
) -> Any:
    """Import LookML Dashboard

    POST /dashboards/{lookml_dashboard_id}/import/{space_id}

    ### Import a LookML dashboard to a space as a UDD
    Creates a UDD (a dashboard which exists in the Looker database rather than as a LookML file) from the LookML dashboard
    and places it in the space specified. The created UDD will have a lookml_link_id which links to the original LookML dashboard.

    To give the imported dashboard specify a (e.g. title: "my title") in the body of your request, otherwise the imported
    dashboard will have the same title as the original LookML dashboard.

    For this operation to succeed the user must have permission to see the LookML dashboard in question, and have permission to
    create content in the space the dashboard is being imported to.

    **Sync** a linked UDD with [sync_lookml_dashboard()](#!/Dashboard/sync_lookml_dashboard)
    **Unlink** a linked UDD by setting lookml_link_id to null with [update_dashboard()](#!/Dashboard/update_dashboard)
    :param lookml_dashboard_id: Id of LookML dashboard
    :param space_id: Id of space to import the dashboard to
    :param body: Dashboard
    :param raw_locale: If true, and this dashboard is localized, export it with the raw keys, not localized.
    """
    params = {
        "raw_locale": raw_locale,
    }
    return await _client().request("POST", f"/dashboards/{lookml_dashboard_id}/import/{space_id}", params=params, json=body)

@_register
async def move_dashboard(
    dashboard_id: str,
    folder_id: str,
) -> Any:
    """Move Dashboard

    PATCH /dashboards/{dashboard_id}/move

    ### Move an existing dashboard

    Moves a dashboard to a specified folder, and returns the moved dashboard.

    `dashboard_id` and `folder_id` are required.
    `dashboard_id` and `folder_id` must already exist, and `folder_id` must be different from the current `folder_id` of the dashboard.
    :param dashboard_id: Dashboard id to move.
    :param folder_id: Folder id to move to.
    """
    params = {
        "folder_id": folder_id,
    }
    return await _client().request("PATCH", f"/dashboards/{dashboard_id}/move", params=params, json=None)

@_register
async def search_dashboard_elements(
    dashboard_id: str | None = None,
    look_id: str | None = None,
    title: str | None = None,
    deleted: bool | None = None,
    fields: str | None = None,
    filter_or: bool | None = None,
    sorts: str | None = None,
) -> Any:
    """Search Dashboard Elements

    GET /dashboard_elements/search

    ### Search Dashboard Elements

    Returns an **array of DashboardElement objects** that match the specified search criteria.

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
    :param dashboard_id: Select elements that refer to a given dashboard id
    :param look_id: Select elements that refer to a given look id
    :param title: Match the title of element
    :param deleted: Select soft-deleted dashboard elements
    :param fields: Requested fields.
    :param filter_or: Combine given search criteria in a boolean OR expression
    :param sorts: Fields to sort by. Sortable fields: [:look_id, :dashboard_id, :deleted, :title]
    """
    params = {
        "dashboard_id": dashboard_id,
        "look_id": look_id,
        "title": title,
        "deleted": deleted,
        "fields": fields,
        "filter_or": filter_or,
        "sorts": sorts,
    }
    return await _client().request("GET", "/dashboard_elements/search", params=params, json=None)

@_register
async def search_dashboards(
    id_: str | None = None,
    slug: str | None = None,
    title: str | None = None,
    description: str | None = None,
    content_favorite_id: str | None = None,
    folder_id: str | None = None,
    deleted: str | None = None,
    user_id: str | None = None,
    view_count: str | None = None,
    content_metadata_id: str | None = None,
    curate: bool | None = None,
    last_viewed_at: str | None = None,
    fields: str | None = None,
    page: int | None = None,
    per_page: int | None = None,
    limit: int | None = None,
    offset: int | None = None,
    sorts: str | None = None,
    filter_or: bool | None = None,
    not_owned_by: bool | None = None,
) -> Any:
    """Search Dashboards

    GET /dashboards/search

    ### Search Dashboards

    Returns an array of **user-defined dashboard** objects that match the specified search criteria.
    Note, [search_dashboards()](#!/Dashboard/search_dashboards) does not return LookML dashboard objects.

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


    The parameters `limit`, and `offset` are recommended for fetching results in page-size chunks.

    Get a **single dashboard** by id with [dashboard()](#!/Dashboard/dashboard)
    :param id_: Match dashboard id.
    :param slug: Match dashboard slug.
    :param title: Match Dashboard title.
    :param description: Match Dashboard description.
    :param content_favorite_id: Filter on a content favorite id.
    :param folder_id: Filter on a particular folder.
    :param deleted: Filter on dashboards deleted status.
    :param user_id: Filter on dashboards created by a particular user.
    :param view_count: Filter on a particular value of view_count
    :param content_metadata_id: Filter on a content favorite id.
    :param curate: Exclude items that exist only in personal spaces other than the users
    :param last_viewed_at: Select dashboards based on when they were last viewed
    :param fields: Requested fields.
    :param page: DEPRECATED. Use limit and offset instead. Return only page N of paginated results
    :param per_page: DEPRECATED. Use limit and offset instead. Return N rows of data per page
    :param limit: Number of results to return. (used with offset and takes priority over page and per_page)
    :param offset: Number of results to skip before returning any. (used with limit and takes priority over page and per_page)
    :param sorts: One or more fields to sort by. Sortable fields: [:title, :user_id, :id, :created_at, :space_id, :folder_id, :description, :view_count, :favorite_count, :slug, :content_favorite_id, :content_metadata_id, :deleted, :deleted_at, :last_viewed_at, :last_accessed_at, :certification_status]
    :param filter_or: Combine given search criteria in a boolean OR expression
    :param not_owned_by: Filter out the dashboards owned by the user passed at the :user_id params
    """
    params = {
        "id": id_,
        "slug": slug,
        "title": title,
        "description": description,
        "content_favorite_id": content_favorite_id,
        "folder_id": folder_id,
        "deleted": deleted,
        "user_id": user_id,
        "view_count": view_count,
        "content_metadata_id": content_metadata_id,
        "curate": curate,
        "last_viewed_at": last_viewed_at,
        "fields": fields,
        "page": page,
        "per_page": per_page,
        "limit": limit,
        "offset": offset,
        "sorts": sorts,
        "filter_or": filter_or,
        "not_owned_by": not_owned_by,
    }
    return await _client().request("GET", "/dashboards/search", params=params, json=None)

@_register
async def search_lookml_dashboards(
    folder_id: str | None = None,
    title: str | None = None,
    content_favorite_id: str | None = None,
    fields: str | None = None,
    limit: int | None = None,
    offset: int | None = None,
    sorts: str | None = None,
) -> Any:
    """Search LookML Dashboards

    GET /dashboards/lookml/search

    ### Search LookML Dashboards

    Returns an array of **LookML Dashboard** objects that match the specified search criteria.
    Note, this only returns LookML Dashboards in production.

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


    The parameters `limit`, and `offset` are recommended for fetching results in page-size chunks.

    Get a **single LookML dashboard** by id with [dashboard_lookml()](#!/Dashboard/dashboard_lookml)
    :param folder_id: Filter on a particular folder.
    :param title: Match LookML Dashboard title.
    :param content_favorite_id: Filter on a content favorite id.
    :param fields: Requested fields.
    :param limit: Number of results to return. (used with offset and takes priority over page and per_page)
    :param offset: Number of results to skip before returning any. (used with limit and takes priority over page and per_page)
    :param sorts: One or more fields to sort by. Sortable fields: [:title, :id, :folder_id, :content_favorite_id, :content_metadata_id, :certification_status]
    """
    params = {
        "folder_id": folder_id,
        "title": title,
        "content_favorite_id": content_favorite_id,
        "fields": fields,
        "limit": limit,
        "offset": offset,
        "sorts": sorts,
    }
    return await _client().request("GET", "/dashboards/lookml/search", params=params, json=None)

@_register
async def sync_lookml_dashboard(
    lookml_dashboard_id: str,
    raw_locale: bool | None = None,
    dashboard_ids: list | None = None,
) -> Any:
    """Sync LookML Dashboard

    PATCH /dashboards/{lookml_dashboard_id}/sync

    ### Update all linked dashboards to match the specified LookML dashboard.

    Any UDD (a dashboard which exists in the Looker database rather than as a LookML file) which has a `lookml_link_id`
    property value referring to a LookML dashboard's id (model::dashboardname) will be updated so that it matches the current state of the LookML dashboard.

    If the dashboard_ids parameter is specified, only the dashboards with the specified ids will be updated.

    For this operation to succeed the user must have permission to view the LookML dashboard, and only linked dashboards
    that the user has permission to update will be synced.

    To **link** or **unlink** a UDD set the `lookml_link_id` property with [update_dashboard()](#!/Dashboard/update_dashboard)
    :param lookml_dashboard_id: Id of LookML dashboard, in the form 'model::dashboardname'
    :param raw_locale: If true, and this dashboard is localized, export it with the raw keys, not localized.
    :param dashboard_ids: An array of UDD dashboard IDs to sync. If not specified, all UDD dashboards will be synced.
    """
    params = {
        "raw_locale": raw_locale,
        "dashboard_ids": dashboard_ids,
    }
    return await _client().request("PATCH", f"/dashboards/{lookml_dashboard_id}/sync", params=params, json=None)

@_register
async def update_dashboard(
    dashboard_id: str,
    body: dict[str, Any] | list[Any],
) -> Any:
    """Update Dashboard

    PATCH /dashboards/{dashboard_id}

    ### Update a dashboard

    You can use this function to change the string and integer properties of
    a dashboard. Nested objects such as filters, dashboard elements, or dashboard layout components
    cannot be modified by this function - use the update functions for the respective
    nested object types (like [update_dashboard_filter()](#!/Dashboard/update_dashboard_filter) to change a filter)
    to modify nested objects referenced by a dashboard.

    If you receive a 422 error response when updating a dashboard, be sure to look at the
    response body for information about exactly which fields are missing or contain invalid data.
    :param dashboard_id: Id of dashboard
    :param body: Dashboard
    """
    params = None
    return await _client().request("PATCH", f"/dashboards/{dashboard_id}", params=params, json=body)

@_register
async def update_dashboard_certification(
    dashboard_id: str,
    body: dict[str, Any] | list[Any],
) -> Any:
    """Update Dashboard Certification

    PATCH /dashboards/{dashboard_id}/certification

    ### Update dashboard certification
    :param dashboard_id: Dashboard id to update certification.
    :param body: Certification Data
    """
    params = None
    return await _client().request("PATCH", f"/dashboards/{dashboard_id}/certification", params=params, json=body)

@_register
async def update_dashboard_element(
    dashboard_element_id: str,
    body: dict[str, Any] | list[Any],
    fields: str | None = None,
) -> Any:
    """Update DashboardElement

    PATCH /dashboard_elements/{dashboard_element_id}

    ### Update the dashboard element with a specific id.
    :param dashboard_element_id: Id of dashboard element
    :param body: DashboardElement
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("PATCH", f"/dashboard_elements/{dashboard_element_id}", params=params, json=body)

@_register
async def update_dashboard_filter(
    dashboard_filter_id: str,
    body: dict[str, Any] | list[Any],
    fields: str | None = None,
) -> Any:
    """Update Dashboard Filter

    PATCH /dashboard_filters/{dashboard_filter_id}

    ### Update the dashboard filter with a specific id.
    :param dashboard_filter_id: Id of dashboard filter
    :param body: Dashboard Filter
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("PATCH", f"/dashboard_filters/{dashboard_filter_id}", params=params, json=body)

@_register
async def update_dashboard_layout(
    dashboard_layout_id: str,
    body: dict[str, Any] | list[Any],
    fields: str | None = None,
) -> Any:
    """Update DashboardLayout

    PATCH /dashboard_layouts/{dashboard_layout_id}

    ### Update the dashboard layout with a specific id.
    :param dashboard_layout_id: Id of dashboard layout
    :param body: DashboardLayout
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("PATCH", f"/dashboard_layouts/{dashboard_layout_id}", params=params, json=body)

@_register
async def update_dashboard_layout_component(
    dashboard_layout_component_id: str,
    body: dict[str, Any] | list[Any],
    fields: str | None = None,
) -> Any:
    """Update DashboardLayoutComponent

    PATCH /dashboard_layout_components/{dashboard_layout_component_id}

    ### Update the dashboard element with a specific id.
    :param dashboard_layout_component_id: Id of dashboard layout component
    :param body: DashboardLayoutComponent
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("PATCH", f"/dashboard_layout_components/{dashboard_layout_component_id}", params=params, json=body)

@_register
async def update_lookml_certification(
    dashboard_id: str,
    body: dict[str, Any] | list[Any],
) -> Any:
    """Update LookML Dashboard Certification

    PATCH /dashboards/lookml/{dashboard_id}/certification

    ### Update LookML dashboard certification
    :param dashboard_id: LookML Dashboard id to update certification.
    :param body: Certification Data
    """
    params = None
    return await _client().request("PATCH", f"/dashboards/lookml/{dashboard_id}/certification", params=params, json=body)

