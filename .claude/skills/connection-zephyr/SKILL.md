---
name: connection-zephyr
description: "Connect to Zephyr Squad Cloud (test management in Jira) to read, create, and load test cases, folders, and test steps via the v2 REST API."
argument-hint: [GET|POST|PUT] [path] [params]
requires: [zephyr]
allowed-tools: Bash(uv run python scripts/zephyr_client.py GET *)
---

Connect to **Zephyr Squad Cloud** (the `com.thed.zephyr.je` app in Jira) to read and create
test cases, folders, and test steps using the Zephyr Squad Cloud **v2 REST API**.

> Zephyr Squad stores test cases *outside* Jira's issue store, so the standard Jira REST API
> (see `connection-atlassian`) **cannot** reach them. Use this skill instead.

## Auth

Zephyr Squad Cloud v2 uses a **long-lived bearer token** (generated in Jira: **Apps → Zephyr
Squad → API Keys / API access token**). Tokens are per-user and stored in Secret Manager.

Load the routed token into the shell (resolver mirrors `atlassian_creds.py` precedence:
env `ZEPHYR_API_TOKEN` → per-user secret `ZEPHYR_API_TOKEN_<key>` → shared `ZEPHYR_API_TOKEN`):

```bash
eval "$(uv run python scripts/zephyr_creds.py)"   # from repo root; prints scope=personal:… to stderr
```

The client (`scripts/zephyr_client.py`) also **auto-resolves** the token if `ZEPHYR_API_TOKEN`
is unset, so `eval` is optional. If the resolver warns `scope=shared`, stop before creating
anything and tell the user — writes would be attributed to the shared token owner.

**Storing a personal token** (one-time, per user):
```bash
KEY=$(gcloud config get-value account | cut -d@ -f1 | tr -c 'a-z0-9' '_' | sed 's/_*$//')
printf '%s' "$ZEPHYR_TOKEN" | gcloud secrets create ZEPHYR_API_TOKEN_$KEY --data-file=- --project=acme-analytics-prod
# (use `gcloud secrets versions add` instead of `create` if it already exists)
```

## API basics

- Base URL: `https://prod-api.zephyr4jiracloud.com/v2`
- Header: `Authorization: Bearer <token>`
- Pagination: responses have `{startAt, maxResults, total, isLast, values:[...]}`. Use
  `zephyr_client.get_all(path, **params)` to follow it.
- Project context: pass `projectKey` — the Jira project key the tests live under
  (`ACME` in the examples below). Look yours up in Jira if you don't know it.

## Using the client

**Library (recommended — no shell path-mangling):**
```python
import sys; sys.path.insert(0, "scripts")
import zephyr_client as z
folders = z.get_all("/folders", projectKey="ACME", folderType="TEST_CASE")
st, tc  = z.get("/testcases/ACME-T101")
```

**CLI:** on Git Bash the leading-slash path gets rewritten to a Windows path, so prefix with
`MSYS_NO_PATHCONV=1`:
```bash
MSYS_NO_PATHCONV=1 uv run python scripts/zephyr_client.py GET /folders projectKey=ACME folderType=TEST_CASE
MSYS_NO_PATHCONV=1 uv run python scripts/zephyr_client.py GET /testcases/ACME-T101
```

## Usage — common operations

### List folders (test-case tree)
```python
z.get_all("/folders", projectKey="ACME", folderType="TEST_CASE")   # folderType: TEST_CASE | TEST_PLAN | TEST_CYCLE
```

### List / read test cases
```python
z.get_all("/testcases", projectKey="ACME", folderId=48201790)
z.get("/testcases/ACME-T101")
z.get("/testcases/ACME-T101/teststeps")
```

### Create a folder
```python
z.post("/folders", {"projectKey":"ACME","name":"My Folder","folderType":"TEST_CASE","parentId":48201786})
```

### Create a test case
```python
z.post("/testcases", {
  "projectKey":"ACME", "name":"MY-001: short title", "folderId":48201790,
  "objective":"<b>What/why (HTML ok)</b>", "precondition":"setup (HTML ok)",
  "priorityName":"High",         # High | Normal | Low
  "statusName":"Approved",       # test-case statuses: Draft | Approved | Deprecated
  "labels":["Regression","ClaimsProcessing"],   # single tokens, no spaces
})
# -> returns {"id":..., "key":"ACME-T####"}
```

### Add test steps (one row per step)
```python
z.post(f"/testcases/{key}/teststeps", {"mode":"OVERWRITE", "items":[
  {"inline":{"description":"Step 1 (HTML)","testData":"input","expectedResult":""}},
  {"inline":{"description":"Step 2","testData":"","expectedResult":"final expected result"}},
]})
```
Fields `objective`, `precondition`, and step `description/testData/expectedResult` are HTML —
escape user text and use `<br/>` for line breaks.

### Move a test case to another folder
No PATCH; do a full-object PUT with `folder` changed (test steps are preserved):
```python
st, tc = z.get(f"/testcases/{key}")
tc["folder"] = {"id": target_folder_id}
z.put(f"/testcases/{key}", tc)
```

## Gotchas

- **Folder names cannot contain `/` or `\`** (HTTP 400). Use `&` or ` - ` instead.
- **Folder rename and delete via the API return 405** — do those in the Zephyr UI.
- `priorityName`/`statusName`/`folderId` are used on **create/PUT**; GET returns nested
  `priority`/`status`/`folder` objects (`{id, self}`). Look up ids via `/priorities`,
  `/statuses`, `/folders` if needed.
- Labels must be single tokens (no spaces).

## Reference: a worked suite layout

A regression suite that has held up well in practice, for shape reference:

- `Regression Test Suite` (top-level folder)
  - one subfolder per pipeline stage (ingestion, routing, validation, reversal,
    pre-processing, costing, eligibility, end-to-end)
- One test case per stage-level behaviour, each labelled with: `Regression`, the
  subsystem, the stage, the upstream data source, and a priority.

Labels are the only cheap filter Zephyr gives you across folders — spend them on the
axes you will actually slice by (subsystem, stage, source, priority), not on prose.

Use $ARGUMENTS for the action and parameters.
