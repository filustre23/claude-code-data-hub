---
name: pipeline-health-check
description: "Read-only health check across a pipeline: orchestrating workflow, transformation repos, jobs, services, schedulers, and output freshness. Reports status only, never fixes."
argument-hint: [chain|transforms|jobs|services|schedulers|freshness|<name>]
requires: [bigquery]
context: fork
agent: Explore
background: false
allowed-tools: Bash(gcloud run jobs executions list*) Bash(gcloud run services list*) Bash(gcloud scheduler jobs list*) Bash(gcloud workflows executions list*) Bash(bq query *) Bash(bq show *)
---

# Pipeline health check

Run a **read-only** health check across every moving part of a pipeline. Report status
only — never fix, restart, re-run, resume, or deploy anything. The output of this skill is
a diagnosis that a human decides what to do with.

## Scope

`$ARGUMENTS` optionally narrows the run: `chain` (the orchestrator), `transforms`,
`services`, `jobs`, `schedulers`, `freshness`, or a specific job/service name. No argument
runs everything.

## Before you start

Resolve the pipeline's **resource inventory** — from the knowledge bundle, the tenant
catalog, or by asking. You cannot health-check a pipeline you can't enumerate, and the
inventory is what separates "nothing failed" from "nothing ran":

1. **Orchestrated steps** — what the scheduled workflow runs, in order. These must *not*
   have their own schedulers; a step with both is a double-run waiting to happen.
2. **Independently scheduled jobs** — job → cadence. Write the cadence down; it is the
   only way to judge staleness.
3. **Always-on services** — request-driven, so "no recent execution" is not a failure.
4. **On-demand or deliberately dormant jobs** — never flag these for staleness. Note
   *why* each is dormant (and if a schedule is paused by design, report it as INFO, not
   FAIL — otherwise every run produces the same false alarm and people stop reading).
5. **Transformation repos** and where their assertion results land.

Then note the environment gotchas:

- **Timezones.** Scheduler cron strings are usually local; cloud APIs report UTC. Convert
  before judging "should today's run have happened yet".
- **Shadowed CLIs.** Check that `bq`/`gcloud` resolve to the real binary and not a shell
  alias or version-manager shim that exits 0 with no output — a silent no-op reads as a
  clean check.
- Run independent checks in parallel; one failing check must not abort the others.
- Use a 600000 ms Bash timeout for warehouse queries.

## Checks

### 1. The orchestrator — start here

List recent executions of the scheduled workflow.

- **PASS** — every scheduled run whose time has passed today succeeded, or the most
  recent is still running.
- **FAIL** — any of today's runs failed. Describe the execution to name the failing step;
  orchestrators typically embed the failing stage in the error payload.
- **WARN** — no executions today at all.

**Silence is not health.** This is the single most important judgement in the skill. A
notification step that swallows its own errors means a dead webhook mutes alerts while
runs continue; a dead scheduler mutes the runs entirely. Both look identical to a check
that only inspects *failed* runs. Always assert that the expected number of runs
*happened*, not merely that none failed.

### 2. Transformation repos

Fetch recent workflow invocations per repo.

Watch for **unsorted API pages**: several orchestration APIs return invocations in
arbitrary order, so a small page size can miss today's runs entirely. Request a large page
and sort client-side by start time.

- **PASS** — latest invocation per repo succeeded and started today, after an orchestrator
  run.
- **FAIL** — latest is failed or cancelled. Assertion failures land in the assertions
  dataset; point at it.
- **WARN** — the orchestrator succeeded today but there is no invocation today (a
  chain/transform mismatch — investigate the step that triggers it), or something has been
  running far longer than its normal duration.

### 3. Container jobs — last execution per job

List recent executions once, with a limit high enough that high-frequency jobs don't crowd
out the rest, then reduce to the latest execution per job. For any job in the inventory
that is absent from the list — weekly and monthly jobs age out — query it directly rather
than reporting it as missing.

Judge each against its **cadence from the inventory**: a daily job with a 26-hour-old
execution is stale; a monthly job with a 26-hour-old execution is healthy.

### 4. Services

Check that each always-on service is serving and its latest revision is healthy. Do not
judge services by execution recency.

### 5. Schedulers

List schedulers and check `state` and `lastAttemptTime`. Every job in the inventory should
have exactly one enabled scheduler, and every orchestrated step should have none. Report
paused schedulers against the inventory's "dormant by design" list.

### 6. Output freshness

For the pipeline's terminal tables, check last-modified time against the expected cadence.
This is the end-to-end assertion: everything above can pass while the data is stale, and a
fresh output with a failed job upstream tells you the failure was non-fatal.

## Output format

Lead with a verdict line, then a section per check:

```
## PIPELINE HEALTH: [HEALTHY | DEGRADED | FAILING]  <date/time, with timezone>

### Orchestrator          [PASS/WARN/FAIL]  <runs expected vs observed today>
### Transformations       [PASS/WARN/FAIL]  <per repo: state, start time>
### Jobs                  [PASS/WARN/FAIL]  <only the jobs that are not PASS, plus a count of those that are>
### Services              [PASS/WARN/FAIL]
### Schedulers            [PASS/WARN/FAIL]  <disabled/paused vs inventory>
### Freshness             [PASS/WARN/FAIL]  <table, last modified, expected cadence>

### Needs attention
1. <finding — what is wrong, what it implies, where to look next>
```

List failures and warnings individually; collapse passes into counts. A wall of green
lines buries the one red one.
