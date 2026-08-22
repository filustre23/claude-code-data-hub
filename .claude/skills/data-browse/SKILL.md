---
name: data-browse
description: "Use when the user asks \"what tenants/datasets/tables exist?\", \"show me the schema\", or wants to discover what's available in the catalog. Reads `catalog/<tenant>.yml`."
argument-hint: [dataset | table]
requires: [bigquery]
allowed-tools: Bash(bq ls *) Bash(bq show *)
---

## Instructions

1. **Parse $ARGUMENTS** for an action and parameters. Supported actions:

   - **tenants** (default if no args): List all available tenants from `catalog/*.yml`
   - **datasets `<tenant>`**: List datasets for a tenant with roles and descriptions
   - **tables `<tenant>` [dataset]**: List tables (defaults to the tenant's prod dataset)
   - **schema `<tenant>` `<table>`**: Show live table schema from BigQuery (resolves dataset via `resolution_order`)
   - **freshness `<tenant>` [dataset]**: Show row counts and last-modified for all tables in a dataset (defaults to prod)
   - **find `<tenant>` `<search>`**: Search table and column names across all datasets

2. **Load the catalog** by reading `catalog/<tenant>.yml`. If the tenant arg doesn't match a catalog file, check if it's a dataset name and suggest the correct tenant.

3. **For catalog-only actions** (tenants, datasets, tables, find):
   - Read the YAML file(s) and format output as markdown tables
   - No BigQuery access needed
   - For **tables**: show table name, description, grain, and row_count (if in catalog)
   - For **find**: search table names and descriptions across all datasets in the catalog

4. **For live actions** (schema, freshness):
   - Read the catalog to get the `gcp_project` and dataset names
   - **Schema**: `bq show --schema --format=prettyjson <project>:<dataset>.<table>`
   - **Freshness**: query the `__TABLES__` metadata view:
     ```sql
     SELECT table_id, row_count, ROUND(size_bytes/1e9, 2) AS size_gb,
       TIMESTAMP_MILLIS(last_modified_time) AS last_modified,
       TIMESTAMP_DIFF(CURRENT_TIMESTAMP(), TIMESTAMP_MILLIS(last_modified_time), HOUR) AS hours_stale
     FROM `<project>.<dataset>.__TABLES__`
     ORDER BY last_modified_time DESC
     ```
   - **If CLI auth fails**: tell the user to run `gcloud auth application-default login`

5. **Table resolution**: When the user provides a table name without a dataset:
   - Read the tenant's `resolution_order` from the catalog
   - Check each dataset in order for a matching table
   - Report which dataset the table was found in

6. **Output** as formatted markdown tables with clear headers.

Use $ARGUMENTS for the action and parameters.
