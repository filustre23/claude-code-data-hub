---
name: connection-smartsheet
description: "Query and manage Smartsheet sheets and reports."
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

### list-sheets
```bash
uv run python -c "
import smartsheet, json, os
token = os.environ.get('SMARTSHEET_API_TOKEN') or '${TOKEN}'
ss = smartsheet.Smartsheet(token)
ss.errors_as_exceptions(True)
sheets = ss.Sheets.list_sheets(include_owner_info=True).data
for s in sheets:
    print(f'{s.id:>15} | {s.name:<50} | {s.total_row_count or 0} rows | modified: {s.modified_at}')
"
```

### read-sheet <sheet_id> [--max-rows N]
```bash
uv run python -c "
import smartsheet, json, os
token = os.environ.get('SMARTSHEET_API_TOKEN') or '${TOKEN}'
ss = smartsheet.Smartsheet(token)
ss.errors_as_exceptions(True)
sheet = ss.Sheets.get_sheet(<sheet_id>, page_size=<max_rows or 500>)
cols = {c.id: c.title for c in sheet.columns}
rows = []
for row in sheet.rows:
    cells = {cols.get(cell.column_id, ''): (cell.display_value or cell.value or '') for cell in row.cells}
    rows.append(cells)
print(json.dumps({'name': sheet.name, 'total_rows': sheet.total_row_count, 'rows': rows}, indent=2, default=str))
"
```

### search <query>
```bash
uv run python -c "
import smartsheet, json, os
token = os.environ.get('SMARTSHEET_API_TOKEN') or '${TOKEN}'
ss = smartsheet.Smartsheet(token)
ss.errors_as_exceptions(True)
results = ss.Search.search('<query>')
for r in results.results:
    print(f'{r.object_type:>10} | {r.text} | parent: {r.parent_object_name or \"\"} | id: {r.object_id}')
"
```

### create-row <sheet_id> <json_cells>
```bash
uv run python -c "
import smartsheet, json, os
token = os.environ.get('SMARTSHEET_API_TOKEN') or '${TOKEN}'
ss = smartsheet.Smartsheet(token)
ss.errors_as_exceptions(True)
sheet = ss.Sheets.get_sheet(<sheet_id>, page_size=1)
col_map = {c.title: c.id for c in sheet.columns}
cells_data = json.loads('<json_cells>')
row = smartsheet.models.Row()
row.to_bottom = True
for col_name, value in cells_data.items():
    col_id = col_map.get(col_name)
    if col_id:
        row.cells.append({'column_id': col_id, 'value': value})
result = ss.Sheets.add_rows(<sheet_id>, [row])
print(json.dumps({'status': 'created', 'row_id': result.result[0].id}, default=str))
"
```

### update-row <sheet_id> <row_id> <json_cells>
```bash
uv run python -c "
import smartsheet, json, os
token = os.environ.get('SMARTSHEET_API_TOKEN') or '${TOKEN}'
ss = smartsheet.Smartsheet(token)
ss.errors_as_exceptions(True)
sheet = ss.Sheets.get_sheet(<sheet_id>, page_size=1)
col_map = {c.title: c.id for c in sheet.columns}
cells_data = json.loads('<json_cells>')
row = smartsheet.models.Row()
row.id = <row_id>
for col_name, value in cells_data.items():
    col_id = col_map.get(col_name)
    if col_id:
        row.cells.append({'column_id': col_id, 'value': value})
result = ss.Sheets.update_rows(<sheet_id>, [row])
print(json.dumps({'status': 'updated', 'row_id': <row_id>}, default=str))
"
```

### delete-row <sheet_id> <row_id>
```bash
uv run python -c "
import smartsheet, os
token = os.environ.get('SMARTSHEET_API_TOKEN') or '${TOKEN}'
ss = smartsheet.Smartsheet(token)
ss.errors_as_exceptions(True)
ss.Sheets.delete_rows(<sheet_id>, [<row_id>])
print('Deleted row <row_id>')
"
```

### list-reports
```bash
uv run python -c "
import smartsheet, json, os
token = os.environ.get('SMARTSHEET_API_TOKEN') or '${TOKEN}'
ss = smartsheet.Smartsheet(token)
ss.errors_as_exceptions(True)
reports = ss.Reports.list_reports().data
for r in reports:
    print(f'{r.id:>15} | {r.name}')
"
```

### get-report <report_id>
```bash
uv run python -c "
import smartsheet, json, os
token = os.environ.get('SMARTSHEET_API_TOKEN') or '${TOKEN}'
ss = smartsheet.Smartsheet(token)
ss.errors_as_exceptions(True)
report = ss.Reports.get_report(<report_id>, page_size=500)
cols = {c.virtual_id: c.title for c in report.columns}
rows = []
for row in report.rows:
    cells = {cols.get(cell.virtual_column_id, ''): (cell.display_value or cell.value or '') for cell in row.cells}
    rows.append(cells)
print(json.dumps({'name': report.name, 'total_rows': report.total_row_count, 'rows': rows}, indent=2, default=str))
"
```

### sync-to-bq <sheet_id> [--table-name <name>]
Read the sheet and write to BigQuery dataset `smartsheet`:
```bash
uv run python -c "
import smartsheet, json, os, subprocess, tempfile, csv
from pathlib import Path
token = os.environ.get('SMARTSHEET_API_TOKEN') or '${TOKEN}'
ss = smartsheet.Smartsheet(token)
ss.errors_as_exceptions(True)
sheet = ss.Sheets.get_sheet(<sheet_id>)
cols = {c.id: c.title for c in sheet.columns}
table_name = '<table_name or slugified sheet name>'

# Write to CSV
tmp = Path(tempfile.mktemp(suffix='.csv'))
with open(tmp, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(cols.values()))
    writer.writeheader()
    for row in sheet.rows:
        cells = {cols.get(cell.column_id, ''): (cell.display_value or cell.value or '') for cell in row.cells}
        writer.writerow(cells)

# Load to BQ
subprocess.run([
    'bq', 'load', '--source_format=CSV', '--autodetect', '--replace',
    f'acme-analytics-prod:smartsheet.{table_name}', str(tmp)
], check=True)
tmp.unlink()
print(f'Synced {len(sheet.rows)} rows to acme-analytics-prod.smartsheet.{table_name}')
"
```

4. **Format results** as readable markdown tables.

5. **If auth fails**: Tell the user to set `SMARTSHEET_API_TOKEN`:
   - Generate token at https://app.smartsheet.com/b/apps
   - Add to shell profile: `export SMARTSHEET_API_TOKEN="your-token"`
   - Or run `/setup-init` to configure interactively

Use $ARGUMENTS for the action and parameters.
