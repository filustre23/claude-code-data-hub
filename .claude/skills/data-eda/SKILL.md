---
name: data-eda
description: "Use when the user asks to profile, explore, or characterize a table — distributions, nulls, cardinality, value ranges, date coverage."
argument-hint: [table]
requires: [bigquery]
allowed-tools: Bash(bq query *)
---

## Instructions

1. **Parse $ARGUMENTS** for the table/dataset name and optional target.

2. **Resolve the warehouse connection** (check in this order):
   a. **Tenant catalog**: If args contain a tenant name (e.g., "tenant_a"), read `catalog/<tenant>.yml` for the GCP project and dataset. Use the `resolution_order` to find which dataset contains the table.
   b. **dbt profiles.yml**: If present in the working directory or additionalDirectories, read for connection type
   c. **Ask the user**: If neither catalog nor profiles.yml resolves, ask which project/dataset to query


3. **Profile the table** by running queries using the appropriate CLI:
   - BigQuery: `bq query --use_legacy_sql=false --format=prettyjson`
   - Snowflake: `snowsql` or `snow sql`
   - **If CLI auth fails**: tell the user what credentials are needed and offer to generate the profiling SQL without executing it

   Queries to run:
   - **Row count**: total rows
   - **Column inventory**: name, data type, nullable
   - **Null analysis**: null count and percentage per column
   - **Cardinality**: distinct value count per column
   - **Numeric columns**: min, max, mean, median, stddev
   - **String columns**: min/max length, most frequent values (top 10)
   - **Date columns**: min, max, distribution by month/year
   - **Potential duplicates**: check if any ID-like columns have duplicates

4. **Flag anomalies**:
   - Columns with >50% nulls
   - Columns with cardinality of 1 (constant)
   - Numeric outliers (values beyond 3 standard deviations)
   - Date gaps (missing expected dates)

5. **If the user provides two columns**, compute correlation or cross-tabulation.

6. **Output results** as formatted markdown tables with a summary section highlighting key findings and potential data quality issues.

Use $ARGUMENTS for table name and optional target.
