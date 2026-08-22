---
name: generate-ai-usage-report
description: "Monthly AI spend report from the GCP billing export — cost per LLM model, per user, plus Workspace and workstation totals."
argument-hint: [month]
requires: [bigquery]
disable-model-invocation: true
---

Generate a monthly AI usage cost report broken down by LLM model, Google Workspace, and VS Code Workstation costs.

## Instructions

### 1. Query monthly AI costs from GCP billing

Run a BigQuery query using `uv run python3` with `google.cloud.bigquery` (project: `acme-analytics-prod`) against the billing export table:

```
acme-analytics-prod.billing_export.gcp_billing_export_resource_v1_<BILLING_ACCOUNT_ID>
```

Pivot monthly costs by service into columns:
- **Claude Opus 4.6**: `service.description = 'Claude Opus 4.6'`
- **Claude Opus 4.7**: `service.description = 'Claude Opus 4.7'`
- **Claude Sonnet 4.5**: `service.description = 'Claude Sonnet 4.5'`
- **Vertex AI (Gemini)**: `service.description = 'Vertex AI'` (covers Gemini and embeddings)

Group by `FORMAT_TIMESTAMP('%Y-%m', usage_start_time)`. Sum `cost` for each.

Compute **Total AI Usage Cost** as the sum of all four model columns per month.

Use `timeout: 600000` for all database queries.

### 2. Count AI Users from IAM

Run `gcloud projects get-iam-policy acme-analytics-prod --format=json` and parse the output:

- Collect human users (`user:` prefix, not `serviceAccount:`) who have:
  - Any role containing `aiplatform` in the role name
  - `roles/editor` or `roles/owner`
- **Exclude** `<service-account-or-bot-user>` from the count
- Deduplicate across roles
- This is the **AI Users** count (static across all months since IAM doesn't track historical membership)

### 3. Count Google Workspace licensed users and cost

Run `~/bin/gam7/gam print licenses` and count users with `skuDisplay` = `Google Workspace Business Standard`.

- **AI Users with Google Workspace** = count of these licensed users
- **Google Workspace Cost** = count × $14.40/month (Business Standard rate)
- This is static across all months

### 4. Query VS Code Workstation costs from billing

Query the same billing export table for Cloud Run workstation costs:

- Filter: `service.description = 'Cloud Run'` AND `LOWER(resource.name) LIKE '%claude-code-ws%'`
- Group by month
- **VS Code Workstation Users** = `COUNT(DISTINCT resource.name)` per month
- **VS Code Workstation Cost** = `SUM(cost)` per month

### 5. Compute totals

- **Grand Total** = Total AI Usage Cost + Google Workspace Cost + VS Code Workstation Cost (per month)
- **Avg Cost/User** = Grand Total / AI Users (per month)

### 6. Output

Display a single markdown table with these columns:

| Month | Claude Opus 4.6 | Claude Opus 4.7 | Claude Sonnet 4.5 | Vertex AI (Gemini) | Total AI Usage Cost | AI Users | AI Users with Google Workspace | Google Workspace Cost | VS Code Workstation Users | VS Code Workstation Cost | Grand Total | Avg Cost/User |

- Format all dollar amounts with `$` prefix and two decimal places
- Mark the current month as `(MTD)` — e.g. `2026-05 (MTD)`
- Use `—` for model columns with zero or no usage
- Add a **Grand total** line at the bottom summing all months

Use $ARGUMENTS to optionally filter to a date range (e.g., `2026-01 2026-05`). Default to all available months.
