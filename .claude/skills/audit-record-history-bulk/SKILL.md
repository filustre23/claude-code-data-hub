---
name: audit-record-history-bulk
description: "Cohort version of audit-record-history: takes a list of ids (or a query that returns them) and returns each record's ORIGINAL decision reason from the SCD Type 2 history table, plus the distribution across the cohort. Use for any fallout, tracker-tab, or spreadsheet cohort investigation before reading upstream signal columns."
requires: [bigquery]
---

# Audit record history (bulk) — cohort verdicts, first

Same rule as [audit-record-history](../audit-record-history/SKILL.md), applied to a
cohort: the decision reasons come from the SCD Type 2 history table, never from upstream
snapshot fields or fallout-workbook columns.

This skill exists because the cohort case is where the discipline usually breaks. Single
records get audited properly; a 58-row spreadsheet gets its root cause asserted from
whatever column the workbook happened to carry, and nobody checks it against the decision
log.

## Instructions

`$ARGUMENTS` is a list of ids, a path to a file or spreadsheet column containing them, or
a SQL query that returns them. Resolve the history table, the id column, and its type
first (see the single-record skill — the STRING/INT64 mismatch between history and
enriched tables is the usual trap).

### Query — ORIGINAL decision reason per record

```sql
with cohort as (
  select id from unnest(['<ID1>','<ID2>','<ID3>']) as id
),
ranked as (
  select h.id, h.decision_reason, h.record_status, h.valid_from,
         row_number() over (partition by h.id order by h.valid_from) as rn
  from `<project>.<history_dataset>.<entity>_history` h
  join cohort c using (id)
  where h.decision_reason is not null
    and h.decision_reason != '<terminal placeholder>'
),
latest as (
  select id, record_status, decision_reason as current_reason,
         row_number() over (partition by id order by valid_from desc) as rn
  from `<project>.<history_dataset>.<entity>_history`
  where id in (select id from cohort)
)
select c.id,
       r.decision_reason as original_reason,
       r.valid_from      as first_decided_at,
       l.record_status   as current_status,
       l.current_reason
from cohort c
left join ranked r on r.id = c.id and r.rn = 1
left join latest l on l.id = c.id and l.rn = 1
order by original_reason, id
```

For a large cohort, stage the ids in a temp table instead of `unnest`, or join directly
to the query that produced them.

**`left join`, not inner** — a record with no history row at all is itself a finding (it
never reached the deciding system), and an inner join silently hides it.

### Then report the distribution

```sql
select coalesce(original_reason, '(no decision history)') as reason,
       count(*) as n,
       round(100 * count(*) / sum(count(*)) over (), 1) as pct
from <the result above>
group by 1
order by n desc
```

## Required output

1. **Cohort verdict distribution** — original reason × count × pct, with an explicit
   `(no decision history)` bucket. Never drop that bucket; it is usually the most
   interesting row.
2. **Per-record table** — id, original reason, first decided at, current status.
3. **Reconciliation** — *only after 1 and 2*, compare against whatever upstream or
   workbook column prompted the investigation, and state plainly where the two disagree.
   If the ticket or spreadsheet asserted a root cause, say whether the decision log
   supports it.

Do not lead with the upstream column. If the cohort came from a fallout workbook, its
columns are snapshots from a different system and carry exactly the same conflation risk
as the single-record case.

## Gotchas

- **Filter the terminal placeholder.** A pipeline that overwrites the reason column on
  successful resolution will otherwise report that placeholder as the cohort's dominant
  "denial reason". Check what share of the cohort it would have captured and say so.
- **Cast explicitly.** History and enriched tables often disagree on the id's type;
  joining them needs a cast on one side.
- **Original ≠ current.** A record can be denied, resolved, and re-denied. The original
  reason and the current status are different questions — report both.

## Related

- [audit-record-history](../audit-record-history/SKILL.md) · [tracker-lookup](../tracker-lookup/SKILL.md)
