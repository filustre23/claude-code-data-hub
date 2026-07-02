"""Auto-generated from Looker OpenAPI spec — tag: Query.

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
async def all_running_queries() -> Any:
    """Get All Running Queries

    GET /running_queries

    Get information about all running queries.
    """
    params = None
    return await _client().request("GET", "/running_queries", params=params, json=None)

@_register
async def create_merge_query(
    body: dict[str, Any] | list[Any] | None = None,
    fields: str | None = None,
) -> Any:
    """Create Merge Query

    POST /merge_queries

    ### Create Merge Query

    Creates a new merge query object.

    A merge query takes the results of one or more queries and combines (merges) the results
    according to field mapping definitions. The result is similar to a SQL left outer join.

    A merge query can merge results of queries from different SQL databases.

    The order that queries are defined in the source_queries array property is significant. The
    first query in the array defines the primary key into which the results of subsequent
    queries will be merged.

    Like model/view query objects, merge queries are immutable and have structural identity - if
    you make a request to create a new merge query that is identical to an existing merge query,
    the existing merge query will be returned instead of creating a duplicate. Conversely, any
    change to the contents of a merge query will produce a new object with a new id.
    :param body: Merge Query
    :param fields: Requested fields
    """
    params = {
        "fields": fields,
    }
    return await _client().request("POST", "/merge_queries", params=params, json=body)

@_register
async def create_query(
    body: dict[str, Any] | list[Any],
    fields: str | None = None,
) -> Any:
    """Create Query

    POST /queries

    ### Create a query.

    This allows you to create a new query that you can later run. Looker queries are immutable once created
    and are not deleted. If you create a query that is exactly like an existing query then the existing query
    will be returned and no new query will be created. Whether a new query is created or not, you can use
    the 'id' in the returned query with the 'run' method.

    The query parameters are passed as json in the body of the request.
    :param body: Query
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("POST", "/queries", params=params, json=body)

@_register
async def create_query_task(
    body: dict[str, Any] | list[Any],
    limit: int | None = None,
    apply_formatting: bool | None = None,
    apply_vis: bool | None = None,
    cache: bool | None = None,
    generate_drill_links: bool | None = None,
    force_production: bool | None = None,
    cache_only: bool | None = None,
    path_prefix: str | None = None,
    rebuild_pdts: bool | None = None,
    server_table_calcs: bool | None = None,
    fields: str | None = None,
) -> Any:
    """Run Query Async

    POST /query_tasks

    ### Create an async query task

    Creates a query task (job) to run a previously created query asynchronously. Returns a Query Task ID.

    Use [query_task(query_task_id)](#!/Query/query_task) to check the execution status of the query task.
    After the query task status reaches "Complete", use [query_task_results(query_task_id)](#!/Query/query_task_results) to fetch the results of the query.
    :param body: Query parameters
    :param limit: Row limit (may override the limit in the saved query).
    :param apply_formatting: Apply model-specified formatting to each result.
    :param apply_vis: Apply visualization options to results.
    :param cache: Get results from cache if available.
    :param generate_drill_links: Generate drill links (only applicable to 'json_detail' format.
    :param force_production: Force use of production models even if the user is in development mode. Note that this flag being false does not guarantee development models will be used.
    :param cache_only: Retrieve any results from cache even if the results have expired.
    :param path_prefix: Prefix to use for drill links (url encoded).
    :param rebuild_pdts: Rebuild PDTS used in query.
    :param server_table_calcs: Perform table calculations on query results
    :param fields: Requested fields
    """
    params = {
        "limit": limit,
        "apply_formatting": apply_formatting,
        "apply_vis": apply_vis,
        "cache": cache,
        "generate_drill_links": generate_drill_links,
        "force_production": force_production,
        "cache_only": cache_only,
        "path_prefix": path_prefix,
        "rebuild_pdts": rebuild_pdts,
        "server_table_calcs": server_table_calcs,
        "fields": fields,
    }
    return await _client().request("POST", "/query_tasks", params=params, json=body)

@_register
async def create_sql_query(body: dict[str, Any] | list[Any]) -> Any:
    """Create SQL Runner Query

    POST /sql_queries

    ### Create a SQL Runner Query

    Either the `connection_name` or `model_name` parameter MUST be provided.
    :param body: SQL Runner Query
    """
    params = None
    return await _client().request("POST", "/sql_queries", params=params, json=body)

@_register
async def merge_query(
    merge_query_id: str,
    fields: str | None = None,
) -> Any:
    """Get Merge Query

    GET /merge_queries/{merge_query_id}

    ### Get Merge Query

    Returns a merge query object given its id.
    :param merge_query_id: Merge Query Id
    :param fields: Requested fields
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/merge_queries/{merge_query_id}", params=params, json=None)

@_register
async def query(
    query_id: str,
    fields: str | None = None,
) -> Any:
    """Get Query

    GET /queries/{query_id}

    ### Get a previously created query by id.

    A Looker query object includes the various parameters that define a database query that has been run or
    could be run in the future. These parameters include: model, view, fields, filters, pivots, etc.
    Query *results* are not part of the query object.

    Query objects are unique and immutable. Query objects are created automatically in Looker as users explore data.
    Looker does not delete them; they become part of the query history. When asked to create a query for
    any given set of parameters, Looker will first try to find an existing query object with matching
    parameters and will only create a new object when an appropriate object can not be found.

    This 'get' method is used to get the details about a query for a given id. See the other methods here
    to 'create' and 'run' queries.

    Note that some fields like 'filter_config' and 'vis_config' etc are specific to how the Looker UI
    builds queries and visualizations and are not generally useful for API use. They are not required when
    creating new queries and can usually just be ignored.
    :param query_id: Id of query
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/queries/{query_id}", params=params, json=None)

@_register
async def query_for_slug(
    slug: str,
    fields: str | None = None,
) -> Any:
    """Get Query for Slug

    GET /queries/slug/{slug}

    ### Get the query for a given query slug.

    This returns the query for the 'slug' in a query share URL.

    The 'slug' is a randomly chosen short string that is used as an alternative to the query's id value
    for use in URLs etc. This method exists as a convenience to help you use the API to 'find' queries that
    have been created using the Looker UI.

    You can use the Looker explore page to build a query and then choose the 'Share' option to
    show the share url for the query. Share urls generally look something like 'https://looker.yourcompany/x/vwGSbfc'.
    The trailing 'vwGSbfc' is the share slug. You can pass that string to this api method to get details about the query.
    Those details include the 'id' that you can use to run the query. Or, you can copy the query body
    (perhaps with your own modification) and use that as the basis to make/run new queries.

    This will also work with slugs from Looker explore urls like
    'https://looker.yourcompany/explore/ecommerce/orders?qid=aogBgL6o3cKK1jN3RoZl5s'. In this case
    'aogBgL6o3cKK1jN3RoZl5s' is the slug.
    :param slug: Slug of query
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/queries/slug/{slug}", params=params, json=None)

@_register
async def query_task(
    query_task_id: str,
    fields: str | None = None,
) -> Any:
    """Get Async Query Info

    GET /query_tasks/{query_task_id}

    ### Get Query Task details

    Use this function to check the status of an async query task. After the status
    reaches "Complete", you can call [query_task_results(query_task_id)](#!/Query/query_task_results) to
    retrieve the results of the query.

    Use [create_query_task()](#!/Query/create_query_task) to create an async query task.
    :param query_task_id: ID of the Query Task
    :param fields: Requested fields.
    """
    params = {
        "fields": fields,
    }
    return await _client().request("GET", f"/query_tasks/{query_task_id}", params=params, json=None)

@_register
async def query_task_multi_results(query_task_ids: list) -> Any:
    """Get Multiple Async Query Results

    GET /query_tasks/multi_results

    ### Fetch results of multiple async queries

    Returns the results of multiple async queries in one request.

    For Query Tasks that are not completed, the response will include the execution status of the Query Task but will not include query results.
    Query Tasks whose results have expired will have a status of 'expired'.
    If the user making the API request does not have sufficient privileges to view a Query Task result, the result will have a status of 'missing'
    :param query_task_ids: List of Query Task IDs
    """
    params = {
        "query_task_ids": query_task_ids,
    }
    return await _client().request("GET", "/query_tasks/multi_results", params=params, json=None)

@_register
async def query_task_results(query_task_id: str) -> Any:
    """Get Async Query Results

    GET /query_tasks/{query_task_id}/results

    ### Get Async Query Results

    Returns the results of an async query task if the query has completed.

    If the query task is still running or waiting to run, this function returns 202 Accepted.

    If the query task ID is invalid or the cached results of the query task have expired, this function returns 404 Not Found.

    Use [query_task(query_task_id)](#!/Query/query_task) to check the execution status of the query task
    Call query_task_results only after the query task status reaches "Complete".

    You can also use [query_task_multi_results()](#!/Query/query_task_multi_results) retrieve the
    results of multiple async query tasks at the same time.

    #### SQL Error Handling:
    If the query fails due to a SQL db error, how this is communicated depends on the result_format you requested in `create_query_task()`.

    For `json_detail` result_format: `query_task_results()` will respond with HTTP status '200 OK' and db SQL error info
    will be in the `errors` property of the response object. The 'data' property will be empty.

    For all other result formats: `query_task_results()` will respond with HTTP status `400 Bad Request` and some db SQL error info
    will be in the message of the 400 error response, but not as detailed as expressed in `json_detail.errors`.
    These data formats can only carry row data, and error info is not row data.
    :param query_task_id: ID of the Query Task
    """
    params = None
    return await _client().request("GET", f"/query_tasks/{query_task_id}/results", params=params, json=None)

@_register
async def run_inline_query(
    result_format: str,
    body: dict[str, Any] | list[Any],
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
    enable_oauth_error_response: bool | None = None,
) -> Any:
    """Run Inline Query

    POST /queries/run/{result_format}

    ### Run the query that is specified inline in the posted body.

    This allows running a query as defined in json in the posted body. This combines
    the two actions of posting & running a query into one step.

    Here is an example body in json:
    ```
    {
      "model":"thelook",
      "view":"inventory_items",
      "fields":["category.name","inventory_items.days_in_inventory_tier","products.count"],
      "filters":{"category.name":"socks"},
      "sorts":["products.count desc 0"],
      "limit":"500",
      "query_timezone":"America/Los_Angeles"
    }
    ```

    When using the Ruby SDK this would be passed as a Ruby hash like:
    ```
    {
     :model=>"thelook",
     :view=>"inventory_items",
     :fields=>
      ["category.name",
       "inventory_items.days_in_inventory_tier",
       "products.count"],
     :filters=>{:"category.name"=>"socks"},
     :sorts=>["products.count desc 0"],
     :limit=>"500",
    :param result_format: Format of result
    :param body: inline query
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
    :param enable_oauth_error_response: Return a specialized OAuth error response if a database OAuth error occurs.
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
        "enable_oauth_error_response": enable_oauth_error_response,
    }
    return await _client().request("POST", f"/queries/run/{result_format}", params=params, json=body)

@_register
async def run_query(
    query_id: str,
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
    source: str | None = None,
    enable_oauth_error_response: bool | None = None,
) -> Any:
    """Run Query

    GET /queries/{query_id}/run/{result_format}

    ### Run a saved query.

    This runs a previously saved query. You can use this on a query that was generated in the Looker UI
    or one that you have explicitly created using the API. You can also use a query 'id' from a saved 'Look'.

    The 'result_format' parameter specifies the desired structure and format of the response.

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
    :param query_id: Id of query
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
    :param source: Specifies the source of this call.
    :param enable_oauth_error_response: Return a specialized OAuth error response if a database OAuth error occurs.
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
        "source": source,
        "enable_oauth_error_response": enable_oauth_error_response,
    }
    return await _client().request("GET", f"/queries/{query_id}/run/{result_format}", params=params, json=None)

@_register
async def run_sql_query(
    slug: str,
    result_format: str,
    download: str | None = None,
) -> Any:
    """Run SQL Runner Query

    POST /sql_queries/{slug}/run/{result_format}

    Execute a SQL Runner query in a given result_format.
    :param slug: slug of query
    :param result_format: Format of result, options are: ["inline_json", "json", "json_detail", "json_fe", "json_bi", "csv", "html", "md", "txt", "xlsx", "gsxml", "sql", "odc", "json_label"]
    :param download: Defaults to false. If set to true, the HTTP response will have content-disposition and other headers set to make the HTTP response behave as a downloadable attachment instead of as inline content.
    """
    params = {
        "download": download,
    }
    return await _client().request("POST", f"/sql_queries/{slug}/run/{result_format}", params=params, json=None)

@_register
async def run_url_encoded_query(
    model_name: str,
    view_name: str,
    result_format: str,
) -> Any:
    """Run Url Encoded Query

    GET /queries/models/{model_name}/views/{view_name}/run/{result_format}

    ### Run an URL encoded query.

    This requires the caller to encode the specifiers for the query into the URL query part using
    Looker-specific syntax as explained below.

    Generally, you would want to use one of the methods that takes the parameters as json in the POST body
    for creating and/or running queries. This method exists for cases where one really needs to encode the
    parameters into the URL of a single 'GET' request. This matches the way that the Looker UI formats
    'explore' URLs etc.

    The parameters here are very similar to the json body formatting except that the filter syntax is
    tricky. Unfortunately, this format makes this method not currently callable via the 'Try it out!' button
    in this documentation page. But, this is callable when creating URLs manually or when using the Looker SDK.

    Here is an example inline query URL:

    ```
    https://looker.mycompany.com:19999/api/4.0/queries/models/thelook/views/inventory_items/run/json?fields=category.name,inventory_items.days_in_inventory_tier,products.count&f[category.name]=socks&sorts=products.count+desc+0&limit=500&query_timezone=America/Los_Angeles
    ```

    When invoking this endpoint with the Ruby SDK, pass the query parameter parts as a hash. The hash to match the above would look like:

    ```ruby
    query_params =
    {
      fields: "category.name,inventory_items.days_in_inventory_tier,products.count",
      :"f[category.name]" => "socks",
      sorts: "products.count desc 0",
      limit: "500",
      query_timezone: "America/Los_Angeles"
    :param model_name: Model name
    :param view_name: View name
    :param result_format: Format of result
    """
    params = None
    return await _client().request("GET", f"/queries/models/{model_name}/views/{view_name}/run/{result_format}", params=params, json=None)

@_register
async def sql_query(slug: str) -> Any:
    """Get SQL Runner Query

    GET /sql_queries/{slug}

    Get a SQL Runner query.
    :param slug: slug of query
    """
    params = None
    return await _client().request("GET", f"/sql_queries/{slug}", params=params, json=None)

