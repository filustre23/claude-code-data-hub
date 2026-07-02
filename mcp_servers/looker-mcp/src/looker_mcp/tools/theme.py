"""Auto-generated from Looker OpenAPI spec — tag: Theme.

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
async def active_themes(
    name: str | None = None,
    ts: str | None = None,
    fields: str | None = None,
) -> Any:
    """Get Active Themes

    GET /themes/active

    ### Get active themes

    Returns an array of active themes.

    If the `name` parameter is specified, it will return an array with one theme if it's active and found.

    The optional `ts` parameter can specify a different timestamp than "now."

    **Note**: Custom themes needs to be enabled by Looker. Unless custom themes are enabled, only the automatically generated default theme can be used. Please contact your Account Manager or https://console.cloud.google.com/support/cases/ to update your license for this feature.
    :param name: Name of theme
    :param ts: Timestamp representing the target datetime for the active period. Defaults to 'now'
    :param fields: Requested fields.
    """
    params = {
        "name": name,
        "ts": ts,
        "fields": fields,
    }
    return await _client().request("GET", "/themes/active", params=params, json=None)

@_register
async def all_themes(fields: str | None = None) -> Any:
    """Get All Themes

    GET /themes

    ### Get an array of all existing themes

    Get a **single theme** by id with [Theme](#!/Theme/theme)

    This method returns an array of all existing themes. The active time for the theme is not considered.

    **Note**: Custom themes needs to be enabled by Looker. Unless custom themes are enabled, only the automatically generated default theme can be used. Please contact your Account Manager or https://console.cloud.google.com/support/cases/ to update your license for this feature.
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", "/themes", params=params, json=None)

@_register
async def create_theme(body: dict[str, Any] | list[Any]) -> Any:
    """Create Theme

    POST /themes

    ### Create a theme

    Creates a new theme object, returning the theme details, including the created id.

    If `settings` are not specified, the default theme settings will be copied into the new theme.

    The theme `name` can only contain alphanumeric characters or underscores. Theme names should not contain any confidential information, such as customer names.

    **Update** an existing theme with [Update Theme](#!/Theme/update_theme)

    **Permanently delete** an existing theme with [Delete Theme](#!/Theme/delete_theme)

    For more information, see [Creating and Applying Themes](https://docs.cloud.google.com/looker/docs/r/admin/themes).

    **Note**: Custom themes needs to be enabled by Looker. Unless custom themes are enabled, only the automatically generated default theme can be used. Please contact your Account Manager or https://console.cloud.google.com/support/cases/ to update your license for this feature.
    :param body: Theme
    """
    params = None
    return await _client().request("POST", "/themes", params=params, json=body)

@_register
async def default_theme(ts: str | None = None) -> Any:
    """Get Default Theme

    GET /themes/default

    ### Get the default theme

    Returns the active theme object set as the default.

    The **default** theme name can be set in the UI on the Admin|Theme UI page

    The optional `ts` parameter can specify a different timestamp than "now." If specified, it returns the default theme at the time indicated.
    :param ts: Timestamp representing the target datetime for the active period. Defaults to 'now'
    """
    params = {
        "ts": ts,
    }
    return await _client().request("GET", "/themes/default", params=params, json=None)

@_register
async def search_themes(
    id_: str | None = None,
    name: str | None = None,
    begin_at: str | None = None,
    end_at: str | None = None,
    limit: int | None = None,
    offset: int | None = None,
    sorts: str | None = None,
    fields: str | None = None,
    filter_or: bool | None = None,
) -> Any:
    """Search Themes

    GET /themes/search

    ### Search all themes for matching criteria.

    Returns an **array of theme objects** that match the specified search criteria.

    | Search Parameters | Description
    | :-------------------: | :------ |
    | `begin_at` only | Find themes active at or after `begin_at`
    | `end_at` only | Find themes active at or before `end_at`
    | both set | Find themes with an active inclusive period between `begin_at` and `end_at`

    Note: Range matching requires boolean AND logic.
    When using `begin_at` and `end_at` together, do not use `filter_or`=TRUE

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
    :param id_: Match theme id.
    :param name: Match theme name.
    :param begin_at: Timestamp for activation.
    :param end_at: Timestamp for expiration.
    :param limit: Number of results to return (used with `offset`).
    :param offset: Number of results to skip before returning any (used with `limit`).
    :param sorts: Fields to sort by.
    :param fields: Requested fields.
    :param filter_or: Combine given search criteria in a boolean OR expression
    """
    params = {
        "id": id_,
        "name": name,
        "begin_at": begin_at,
        "end_at": end_at,
        "limit": limit,
        "offset": offset,
        "sorts": sorts,
        "fields": fields,
        "filter_or": filter_or,
    }
    return await _client().request("GET", "/themes/search", params=params, json=None)

@_register
async def set_default_theme(name: str) -> Any:
    """Set Default Theme

    PUT /themes/default

    ### Set the global default theme by theme name

    Only Admin users can call this function.

    Only an active theme with no expiration (`end_at` not set) can be assigned as the default theme. As long as a theme has an active record with no expiration, it can be set as the default.

    [Create Theme](#!/Theme/create) has detailed information on rules for default and active themes

    Returns the new specified default theme object.

    **Note**: Custom themes needs to be enabled by Looker. Unless custom themes are enabled, only the automatically generated default theme can be used. Please contact your Account Manager or https://console.cloud.google.com/support/cases/ to update your license for this feature.
    :param name: Name of theme to set as default
    """
    params = {
        "name": name,
    }
    return await _client().request("PUT", "/themes/default", params=params, json=None)

@_register
async def theme(
    theme_id: str,
    fields: str | None = None,
) -> Any:
    """Get Theme

    GET /themes/{theme_id}

    ### Get a theme by ID

    Use this to retrieve a specific theme, whether or not it's currently active.

    **Note**: Custom themes needs to be enabled by Looker. Unless custom themes are enabled, only the automatically generated default theme can be used. Please contact your Account Manager or https://console.cloud.google.com/support/cases/ to update your license for this feature.
    :param theme_id: Id of theme
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/themes/{theme_id}", params=params, json=None)

@_register
async def theme_or_default(
    name: str,
    ts: str | None = None,
) -> Any:
    """Get Theme or Default

    GET /themes/theme_or_default

    ### Get the named theme if it's active. Otherwise, return the default theme

    The optional `ts` parameter can specify a different timestamp than "now."
    Note: API users with `show` ability can call this function

    **Note**: Custom themes needs to be enabled by Looker. Unless custom themes are enabled, only the automatically generated default theme can be used. Please contact your Account Manager or https://console.cloud.google.com/support/cases/ to update your license for this feature.
    :param name: Name of theme
    :param ts: Timestamp representing the target datetime for the active period. Defaults to 'now'
    """
    params = {
        "name": name,
        "ts": ts,
    }
    return await _client().request("GET", "/themes/theme_or_default", params=params, json=None)

@_register
async def update_theme(
    theme_id: str,
    body: dict[str, Any] | list[Any],
) -> Any:
    """Update Theme

    PATCH /themes/{theme_id}

    ### Update the theme by id.

    **Note**: Custom themes needs to be enabled by Looker. Unless custom themes are enabled, only the automatically generated default theme can be used. Please contact your Account Manager or https://console.cloud.google.com/support/cases/ to update your license for this feature.
    :param theme_id: Id of theme
    :param body: Theme
    """
    params = None
    return await _client().request("PATCH", f"/themes/{theme_id}", params=params, json=body)

@_register
async def validate_theme(body: dict[str, Any] | list[Any]) -> Any:
    """Validate Theme

    POST /themes/validate

    ### Validate a theme with the specified information

    Validates all values set for the theme, returning any errors encountered, or 200 OK if valid

    See [Create Theme](#!/Theme/create_theme) for constraints

    **Note**: Custom themes needs to be enabled by Looker. Unless custom themes are enabled, only the automatically generated default theme can be used. Please contact your Account Manager or https://console.cloud.google.com/support/cases/ to update your license for this feature.
    :param body: Theme
    """
    params = None
    return await _client().request("POST", "/themes/validate", params=params, json=body)

