---
name: data-check-freshness
description: "Use when the user asks \"is this data fresh?\", \"when did X last update?\", or wants a freshness audit across sources and models."
argument-hint: [table | dataset]
requires: [bigquery]
allowed-tools: Bash(bq query *) Bash(bq show *)
---

## Instructions

1. **Parse $ARGUMENTS** for optional tenant name, dataset, or specific model to check.

2. **Resolve the warehouse connection** (check in this order):
   a. **Tenant catalog**: If args contain a tenant name (e.g., "tenant_a"), read `catalog/<tenant>.yml` for the GCP project and all datasets. Default to the `role: prod` dataset unless specified otherwise.
   b. **dbt project**: If `dbt_project.yml` is present, run `dbt source freshness --target <target>` if configured, or read source YAML for `loaded_at_field` and freshness configs
   c. **Ask the user**: If neither catalog nor dbt project resolves, ask which project/dataset to check


3. **Check freshness** by querying table metadata (see step 5)

4. **Query table metadata** using the appropriate CLI:
   - BigQuery: `bq query --use_legacy_sql=false` against `__TABLES__` metadata for `last_modified_time`, or `INFORMATION_SCHEMA.TABLE_OPTIONS`
   - Snowflake: `INFORMATION_SCHEMA.TABLES` for `LAST_ALTERED`

   **If CLI auth fails**: tell the user what access is needed and show the metadata queries they can run manually.

5. **Flag stale data**: any source/table not updated within its SLA window (default: 48 hours if the KB returned no rows for that table).

6. **Cross-reference with CI/CD** (if available):
   - Check latest pipeline run status to see if a failed run explains stale data

7. **Output a summary table**:
   - Source/model name
   - Last updated timestamp
   - Hours since update
   - Status: fresh / warning / stale
   - SLA window (and owner, if known)

Use $ARGUMENTS for optional target or model filter.
