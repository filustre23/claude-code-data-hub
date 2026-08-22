---
name: data-run-query
description: "Answer any question that needs SQL against the warehouse — natural language or raw SQL, BigQuery or Snowflake. The default workhorse for data questions."
argument-hint: [target] [sql | question]
requires: [bigquery]
allowed-tools: Bash(bq query *)
---

## Instructions

1. **Parse $ARGUMENTS** for an optional target/tenant and a SQL query or natural language question.

2. **Resolve the warehouse connection** (check in this order):
   a. **Tenant catalog**: If args contain a tenant name (e.g., "tenant_a"), read `catalog/<tenant>.yml` for the GCP project, default dataset, and dataset roles. Use the `role: prod` dataset unless the user specifies staging/signal/source.
   b. **dbt profiles.yml**: If present in the working directory or additionalDirectories, read for connection type and project
   c. **Ask the user**: If neither catalog nor profiles.yml resolves, ask which project/dataset to query


3. **If natural language**, convert to SQL:
   - Use the tenant catalog to understand available tables and columns
   - Prefer patterns from `query_example` results when available
   - Generate appropriate SQL based on the question
   - Show the generated SQL before running

4. **Route to the correct dataset/schema** based on target:
   - Use the catalog's `resolution_order` to find which dataset contains the requested table
   - Use fully-qualified table names: `` `project.dataset.table` ``

5. **Run the query** using the appropriate CLI:
   - BigQuery: `bq query --use_legacy_sql=false --format=prettyjson`
   - Snowflake: `snowsql` or `snow sql`
   - Add a default `LIMIT 100` safety cap unless the user specifies otherwise

   **If CLI auth fails**: tell the user what credentials are needed and offer to generate the SQL without executing it.

6. **Format results** as a readable markdown table.

7. **Show the executed SQL** so the user can refine it.

Use $ARGUMENTS for optional target and SQL query or natural language question.
