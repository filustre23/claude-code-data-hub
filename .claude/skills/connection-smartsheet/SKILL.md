---
name: connection-smartsheet
description: "Query and manage Smartsheet sheets and reports."
argument-hint: [sheet-name | id]
requires: [smartsheet]
---

Query and manage Smartsheet sheets, rows, reports, and sync data to BigQuery.

## Connection Details

- **Auth**: `SMARTSHEET_API_TOKEN` env var (personal API token) or GCP Secret Manager fallback
- **API Base**: https://api.smartsheet.com/2.0
- **SDK**: `smartsheet-python-sdk`
- **Token**: Generate at https://app.smartsheet.com/b/apps (Account > Personal Settings > API Access)

## Instructions

1. **Parse $ARGUMENTS** for the action and parameters.

2. **Get token** (priority order):
   ```bash
   # 1. Check env var
   TOKEN="$SMARTSHEET_API_TOKEN"
   # 2. Fallback to Secret Manager
   if [ -z "$TOKEN" ]; then
     TOKEN=$(gcloud secrets versions access latest --secret=SMARTSHEET_API_TOKEN --project=acme-analytics-prod 2>/dev/null)
   fi
   ```

3. **Execute action** via Python SDK:

## Operations

Each action below has a ready-to-run recipe in
[references/operations.md](references/operations.md) — open that file for the
action you need rather than reading all of them.

- **`list-sheets`**
- **`read-sheet`** `<sheet_id> [--max-rows N]`
- **`search`** `<query>`
- **`create-row`** `<sheet_id> <json_cells>`
- **`update-row`** `<sheet_id> <row_id> <json_cells>`
- **`delete-row`** `<sheet_id> <row_id>`
- **`list-reports`**
- **`get-report`** `<report_id>`
- **`sync-to-bq`** `<sheet_id> [--table-name <name>]`
