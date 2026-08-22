---
name: connection-powerbi
description: "Read Power BI workspaces, reports, semantic models, datasources and run DAX via the Power BI REST API (delegated, own workspaces only)."
argument-hint: [action] [workspace | dataset]
requires: [powerbi]
---

Inspect the signed-in user's Power BI workspaces via the `powerbi` MCP server.

## Connection Details

- **Auth**: Delegated authorization-code flow with PKCE (loopback redirect), same MSAL public client and token cache as the outlook/teams servers (`mcp_servers/msauth.py`). Power BI is a **different resource than Graph** — its scopes are resource-qualified (`https://analysis.windows.net/powerbi/api/...`) and a separate token is issued, so an existing outlook/teams sign-in does not by itself grant Power BI.
- **App config**: `MS_GRAPH_TENANT_ID` / `MS_GRAPH_CLIENT_ID` — env-first, Secret Manager fallback (`acme-analytics-prod`). No client secret.
- **Permissions**: `Workspace.Read.All`, `Report.Read.All`, `Dataset.ReadWrite.All` (all Delegated). ReadWrite is needed for `executeQueries` and for queuing a refresh; nothing here writes a model or report definition.
- **API Base**: https://api.powerbi.com/v1.0/myorg

## Instructions

Use the `powerbi` MCP tools directly — do not hand-roll REST calls.

1. If a tool errors with "Not signed in", call `mcp__powerbi__authenticate`, show the user the URL verbatim, then poll `mcp__powerbi__auth_status`.
2. Actions:
   - `mcp__powerbi__list_workspaces(top)` — workspaces plus `on_dedicated_capacity`.
   - `mcp__powerbi__list_items(workspace_id)` — reports and semantic models with ids.
   - `mcp__powerbi__get_datasources(workspace_id, dataset_id)` — connector kind (Snowflake / BigQuery / …) and connection details.
   - `mcp__powerbi__run_dax(workspace_id, dataset_id, dax)` — DAX query against a semantic model.
   - `mcp__powerbi__refresh_history(workspace_id, dataset_id, top)` — recent refresh attempts.
   - `mcp__powerbi__refresh_dataset(workspace_id, dataset_id)` — queues a real refresh in the workspace. **Confirm with the user before calling.**
3. Workspace GUID can be read from a portal URL: `app.powerbi.com/groups/<workspace_id>/...`.

## Known gates

Verified 2026-08-01 against the `Analytics` workspace:

- **Tenant consent: granted.** The app registration (`d55913d0-2fd1-47ab-b530-bfcca877e081`, display name `Claude Code - Data Hub`) holds an `AllPrincipals` grant on the Power BI Service for exactly the three scopes above. All three are admin-consent-required, so a user-only sign-in fails with `AADSTS65004` until that grant exists — it does now, tenant-wide, so nobody should see an approval screen.
- **Capacity: `Analytics` (`d9915e6d-d636-4e46-a41d-5449726cd983`) is on dedicated capacity.** Fabric definition-write APIs (semantic model TMDL, report PBIR) are therefore not blocked there. `Prod` and `UAT2` share the same capacity; `UAT [UAT2]`, `Acme Health [QA]` and `Client Reports` are Pro-only, where those writes will fail.
- **Execute Queries: on.** `run_dax` returns rows. If it ever starts failing with a bare 401/403 and nothing else, the tenant setting **Dataset Execute Queries REST API** is the first thing to check.

## Reading connector kind

`datasource_type` comes back as `Extension` for every M extension connector — Snowflake and BigQuery both. The real answer is `connection_details.kind`:

```
Finance Reporting              -> Snowflake (<account>.snowflakecomputing.com;ACME_ANALYTICS)
Daily Operations Reports       -> Snowflake (same server)
API Request Tracking Report    -> GoogleBigQuery
Claim Reviewer V2              -> GoogleBigQuery
```

Use $ARGUMENTS for the action and parameters.
