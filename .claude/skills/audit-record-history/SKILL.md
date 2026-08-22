---
name: audit-record-history
description: "Audit one record's decision timeline from an SCD Type 2 history table, keeping the authoritative verdict strictly separate from upstream signal fields. Use for 'why was this record denied/rejected/flagged' or any investigation that starts with a single ID."
requires: [bigquery]
---

# Audit record history — the authoritative verdict, first

**The rule this skill exists to enforce:** when a pipeline records a decision, the
decision lives in exactly one place — the SCD Type 2 history table that the deciding
system writes. Every other column that *looks* like a reason (an upstream `fallout_reasons`
string, a status flag on the enriched wide table, a downstream report field) is a
**signal**, not the verdict. They routinely disagree, and reading a signal as the verdict
is the single most expensive mistake in this kind of investigation — it sends people
after the wrong subsystem for days.

Run **Query 1 before Query 2**, and never answer a "why was this rejected" question from
upstream fields alone.

## Instructions

`$ARGUMENTS` is a record id (or an id plus a question about it). If none was given, ask
for one. For a list of ids use [audit-record-history-bulk](../audit-record-history-bulk/SKILL.md).

**Before you start**, resolve three names for the domain you're in — from the knowledge
bundle, the tenant catalog, or by asking:

| What | Example |
|---|---|
| History table (the verdict) | `<project>.<history_dataset>.<entity>_history` |
| Enriched/wide table (signals) | `<project>.<reporting_dataset>.<entity>_enriched` |
| Id column and its **type** | `record_id` — often STRING in one table, INT64 in the other |

The type mismatch is real and common: quote the id in one query and not the other, or
you get an empty result and conclude "no history exists".

### Query 1 — the decision timeline (ground truth)

```sql
select record_id, valid_from, valid_to, decision_reason, record_status,
       <any decision-relevant flags>
from `<project>.<history_dataset>.<entity>_history`
where record_id = '<ID>'
order by valid_from
```

The **ORIGINAL decision reason** is the earliest `valid_from` row where the reason is
both non-null **and** not a post-resolution placeholder.

That second filter is the part people skip. Pipelines commonly overwrite the reason
column with a terminal placeholder once the record resolves happily — a literal like
`'Captured'`, `'Complete'`, `'OK'`. It is an outcome, not a denial. Taking
`order by valid_from limit 1` blindly reports the placeholder as the root cause, and a
meaningful share of rows also open with a NULL reason. Always apply both filters, and
state which placeholder value you filtered on.

### Query 2 — upstream context (never the verdict)

```sql
select record_id, <upstream reason column>, <gate evidence columns>,
       <eligibility / qualification flags>, <array lengths for evidence sets>
from `<project>.<reporting_dataset>.<entity>_enriched`
where record_id = <ID>
```

Upstream reason columns are frequently delimited strings that repeat the same reason
several times — dedupe before quoting.

## Required output layout

Report in exactly these three blocks, in this order. Never merge them.

```
## VERDICT (<history table>) — ground truth
ORIGINAL reason  : <earliest non-null, non-placeholder decision_reason>
  first seen     : <valid_from of that row>
Current state    : <latest row's status / reason> (as of <valid_from>)
Timeline         : <one line per SCD row: valid_from → reason / status>

## UPSTREAM CONTEXT (<enriched table>) — signal, NOT the verdict
Upstream reason  : <deduped>
Gate evidence    : <the flags and counts that show which gate the record failed>

## INTERPRETATION GUIDE
- The pipeline decided this record for: <ORIGINAL reason above>.
- The upstream field said: <value> — a snapshot from a different system that does NOT
  explain this decision. Cite it only as context.
- If the two disagree, the verdict governs the root cause. Say so explicitly.
```

## Why the separation is mandatory

A worked shape, from a real incident:

| Source | Value |
|---|---|
| Upstream `fallout_reasons` | `Provider not associated with entity` (×3) |
| **Verdict** (SCD history) | **`Required document not located`**, first seen 8 days earlier |
| Later SCD row | `Captured` — the terminal placeholder |

Two completely different failure modes. Anchoring on the upstream field sent the
investigation after provider-entity mapping for two days; the actual gate was a missing
document. And the naive "earliest row" query would have reported the *placeholder* as the
denial reason.

## Related

- [audit-record-history-bulk](../audit-record-history-bulk/SKILL.md) — same discipline for a cohort.
- `/knowledge-lookup <entity> history` — the bundle's concept for your specific history table.
