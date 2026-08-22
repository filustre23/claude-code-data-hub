---
name: review-data-change
description: "Run a full data-pipeline change review end-to-end in this session: code diff, row-count delta, downstream impact map, and a QA verdict. Accepts a ticket id, PR/MR URL, branch name, or 'local'."
argument-hint: [ticket | PR/MR url | branch | local]
requires: [bigquery]
disable-model-invocation: true
---

# Review a data change, end to end

Review a change to the transformation and/or processing repos and produce a `REPORT.md`
containing the code diff, row-count delta, behaviour delta, downstream impact map, and a
QA verdict.

The single mandate: **nothing should silently drop a record that should have been
processed, or unsafely write to a system of record.** Decisioning logic usually ships
without a real test suite; this review, plus dry-run gates and assertions, is the safety
net.

## Inputs (`$ARGUMENTS`)

Free-form. Examples:

- `PROJ-456` — ticket id; look up the linked PR/MR/branch
- `PR https://github.com/org/repo/pull/123` or `MR !42 in <repo>`
- `branch feat/new-matcher in <repo>`
- `local` — uncommitted working tree, all repos
- Any of the above plus reviewer notes: `PROJ-456 — focus on the new search model`

Parse out: change source, repo(s), optional ticket id, optional reviewer notes. If
genuinely ambiguous, ask **one** clarifying question.

## Setup

1. **Generate a run id**: `YYYYMMDD_HHMM_<slug>` (slug = lowercased ticket id, `local`, or
   `pr123`). Use the real current date — do not invent one.
2. Create the run directory under the user's analysis folder (e.g.
   `~/Documents/analysis/data-change-review/<run-id>`). Never inside this repo.
3. **Resolve ticket context** if a ticket id was given: fetch summary, description, and
   linked branch/PR; save to `<run-id>/ticket.md`. If the ticket links a source and the
   user didn't name one, use it.

## Phase 1a — Transformation changes

1. **Resolve the diff.** PR → `gh pr diff`; MR → `glab mr diff`; branch →
   `git diff <default-branch>...<branch>`; local → `git diff` plus `git diff --staged`.
   Save to `<run-id>/transforms.diff`. Empty diff → note it and skip.
2. **List changed models.** For each, identify the table/view it produces and its `ref()`
   dependencies.
3. **Compile.** Fail fast on compile errors.
4. **Materialize somewhere disposable.** Prefer a dev project (see
   [model-test-dev](../model-test-dev/SKILL.md)). If the review must run against prod
   sources in a temp schema, that requires the user's **explicit standing authorization**
   for that specific pattern — and then:
   - Name the temp schema for the run: `<schema>_review_<run-id>`.
   - **Record every schema/table in `<run-id>/_temp_resources.txt` BEFORE creating it.**
     That file is the cleanup manifest; a resource created before it is recorded is a
     resource that leaks when the review fails halfway.
5. **Row-count delta vs prod** per changed model: prod rows, candidate rows, difference,
   plus an `except distinct` sample. Save to `<run-id>/rowdelta.csv`.

## Phase 1b — Processing/service changes

1. **Resolve the diff** the same way. Save to `<run-id>/processing.diff`.
2. **Classify**: which units changed; version bumped?; prompt/config changed?; code
   changed?; dependencies changed?
3. **Run the unit's tests** if it has any. Save the output; **no tests is an explicit
   finding**, not a silent pass.
4. **Behaviour replay** — only if a prompt, model config, or extraction rule changed:
   - Sample ~5 real inputs from the unit's source table; cache them under
     `<run-id>/samples/`.
   - **Record the worktree in `_temp_resources.txt` before creating it**, then
     `git worktree add <path> <base-sha>`.
   - Run BASE and HEAD against each sample; write a side-by-side diff to
     `<run-id>/behaviour_delta.md`.
5. Never deploy, never bump versions, never push.

## Phase 2 — Downstream impact map

1. Extract changed model names and the tables touched by changed code.
2. Find downstream refs: grep `ref('<model>')` across every transformation repo, not just
   the one being changed.
3. Find warehouse consumers via `INFORMATION_SCHEMA.VIEWS` (`view_definition like
   '%<table>%'`) and `INFORMATION_SCHEMA.ROUTINES`.
4. Note dashboard/report consumers as "manual check needed" — you generally cannot resolve
   BI-tool lineage from here, and claiming you did is worse than flagging it.
5. Score each item `breaking` / `behavioural` / `additive` / `none`, and write
   `<run-id>/impact_map.md`.

## Phase 3 — QA gates

### Silent-failure checks

Confirm the change does not introduce, or fail to guard, these failure modes. Pull the
domain-specific list from the knowledge bundle (`/knowledge-lookup landmines`); the
recurring generic ones:

1. **NULL sentinels that mean "unbounded".** A NULL expiry/end date usually means *never
   expires*, not *expired*. Any new filter or join touching such a column must handle NULL
   explicitly.
2. **Widening a window mismatch.** When two systems each carry an eligibility/validity
   window, verify the change doesn't widen the gap between them.
3. **Unlogged short-circuits.** Any early `return`, `continue`, or `where` that abandons a
   record must emit a log line. An unlogged short-circuit is unreviewable in production —
   reject it.
4. **Parse failures that cascade as NULL.** Date and numeric parsing that NULLs out on bad
   input propagates silently. Confirm the guarding assertion still exists and its threshold
   wasn't loosened.
5. **Tier/rate regressions.** Where a pricing or rate tier is selected by logic, confirm
   the change doesn't flip records back to the wrong tier — these regressions are invisible
   in row counts and expensive in production.

Also confirm any allowlist/blocklist the change touches still admits everything it should:
allowlists fail closed and silently.

### Per-repo correctness gate

- **Transformations:** compile clean; a `--dry-run` of the changed models is the real
  correctness gate. New sources declared; scheduling tags correct; shared logic edited in
  the shared includes, not inlined into one model.
- **Services:** the version bump is usually the deploy trigger — check it's in the right
  file. New units need matching CI build/deploy jobs and IAM grants. Scrutinize any code
  path reaching a write to a system of record; non-prod targets only, and only when
  explicitly named.

### Verdict

Walk the decisioning flow end-to-end if decisioning logic changed. Confirm every
silent-failure check is either unaffected or explicitly guarded — **say which, per check**.
Confirm no secrets or sensitive data in logs, fixtures, or diffs.

Evaluate with skepticism: unexplained row drops are red; behaviour diffs in fields the
change didn't target are red; unclear is a *question*, not an approve.

Write `<run-id>/qa_verdict.md`:

```
## QA Verdict: [APPROVE | APPROVE WITH NOTES | BLOCK]

### Green
### Yellow (review with author)
### Red (must address before merge)
### Coverage gaps
```

## Phase 4 — Report

Assemble `<run-id>/REPORT.md` in this order: Change (source, author, repos, files,
ticket) → QA Verdict → Before/After (code diff, row-count delta, behaviour delta,
downstream impact) → Cleanup → Artifacts with absolute paths. Sections with no content
get "N/A — no changes in this repo".

## Cleanup — mandatory, runs even on failure

Walk `_temp_resources.txt` and drop every schema, table, and worktree it lists. Then
**sweep independently** of the manifest — list objects matching the review naming pattern
and drop any older than 24 hours, prune worktrees, and restore any config file the run
modified. The manifest catches what you recorded; the sweep catches what a crash lost.

If orphans remain, drop them now and say so in the final response.

## Hand back

A one-paragraph executive summary, the verdict, the absolute path to `REPORT.md`, and
cleanup confirmation.

## Rules

- All output to the user's analysis directory — never inside this repo.
- 600000 ms Bash timeout for warehouse, build, and model calls.
- If a phase fails, surface the error — never silently retry or skip.
