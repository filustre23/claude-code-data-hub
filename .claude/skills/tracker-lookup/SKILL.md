---
name: tracker-lookup
description: "Cross-reference a set of warehouse ids against spreadsheet trackers (xlsx/Sheets), then write the reconciled result back to the warehouse with a coverage and reason breakdown."
argument-hint: [sql-query] [tracker-dir]
requires: [bigquery]
disable-model-invocation: true
---

# Tracker lookup

Operations teams track work in spreadsheets; the warehouse tracks the same entities in
tables. This skill reconciles the two: take a query that returns ids, find those ids in
the tracker workbooks, and answer *which ids the team has actually worked, and what they
concluded*.

## Instructions

`$ARGUMENTS` may carry the SQL query, the tracker directory, or a title for the run. Ask
for whatever is missing.

### 1. Get the id cohort

Run the user's SQL query and keep the full result — every column, not just the id. The
non-id columns become the enrichment context in the final table.

### 2. Read the trackers

Read every `.xlsx` in the tracker directory (a synced OneDrive/SharePoint/Drive folder,
or a local path). Tracker workbooks are hand-maintained, so parse defensively:

- Find the sheets that carry an id column — match case-insensitively and tolerate spaces,
  underscores, and trailing whitespace in the header.
- Header names drift between files and quarters. Match each field you need against a list
  of known aliases rather than one exact string (`eligible y/n` vs `eligible y or n`), and
  report any sheet where a required column could not be matched instead of silently
  yielding blanks.
- Track which file and sheet each id came from — "which tracker is this in" is a question
  users ask constantly.
- Ids in spreadsheets are frequently text where the warehouse has integers, and may carry
  stray whitespace. Normalize both sides before comparing.

### 3. Reconcile

For every id in the cohort produce:

| Column | Meaning |
|---|---|
| `loaded_in_tracker` | BOOL — was the id found in any tracker sheet |
| `source_file` | which workbook/sheet it came from (blank if not found) |
| `outcome` | the team's disposition (Y/N/blank), blank if not loaded |
| `reason` | the reason column(s) joined with ` \| `, blank if not loaded or no reason |

Multiple reason columns (`reason 1`, `reason 2`, `reason 3`) collapse into one delimited
string. Preserve blanks as blanks — do not coerce them to "unknown", because "in the
tracker with no reason" and "not in the tracker" are different findings.

### 4. Enrich from the warehouse

Join the cohort back to the entity's enriched/wide table to add the columns that explain
*why* a record landed where it did — source-system provenance, which evidence path was
used, eligibility flags. Ask the user which enrichment columns matter if it isn't obvious
from the investigation.

### 5. Write results back

Ask the user for a title for the run, sanitize it to a valid table name (lowercase,
underscores, no spaces or special characters), and write the reconciled table to a
scratch dataset (e.g. `<project>.<scratch_dataset>.<title>`). Include every column from
the original query plus the reconciliation and enrichment columns.

### 6. Report the breakdown

Print, in this order:

- **Loaded vs not loaded** — count and %.
- **Cohort composition** — count and % by the natural grouping dimension (tenant, entity,
  source), for all records.
- **Outcome breakdown** (loaded only) — count and % per disposition.
- **Reason breakdown** — count per individual reason, splitting the delimited string.
- **Composition of the not-loaded slice** — this is usually the actionable finding: which
  group is systematically missing from the trackers.
- The fully-qualified table reference.

### 7. Per-reason deep dive (optional, ask first)

For denied/rejected records with reasons, create one scratch table per reason group,
named `<title>_<reason_slug>`. Keep each table to the columns that matter for *that*
reason — a missing-document reason needs the document-provenance columns, an eligibility
reason needs the date and status columns. Combine closely-related reasons into a single
table rather than proliferating near-empty ones.

Finish with a summary chart: table name, row count, what it is for, and an `Action`
column. Ask the user what action was taken or is planned for each reason group and fill
the column in — that chart is what the investigation hands back to the ops team.

## Rules

- Analysis output goes to the user's analysis directory or the warehouse, never into this
  repo (a `PreToolUse` hook blocks it).
- Use a 600000 ms Bash timeout for warehouse queries and workbook parsing.
- Never mutate the tracker workbooks. This skill reads them; the ops team owns them.
