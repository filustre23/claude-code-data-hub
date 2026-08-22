---
name: setup-health-check
description: "Diagnostic health check across hub and services."
argument-hint: [service]
allowed-tools: Bash(gcloud auth list*) Bash(gh auth status*) Bash(glab auth status*) Bash(bq ls *) Bash(uv sync*)
---

Run a diagnostic health check across all hub components and external services. Reports status only — does not fix issues.

## Instructions

Run each check below independently. Collect the results and present them in a single markdown table at the end.

For each check, record:
- **Component** — the name of the service or component
- **Status** — `PASS` or `FAIL`
- **Details** — a short explanation (e.g., the authenticated user, or the error message)

### Checks

#### 1. GCP Auth

```bash
gcloud auth application-default print-access-token 2>/dev/null
```

- **PASS** if the command exits 0 (token is returned).
- **FAIL** if it errors or is not installed.
- **Details**: Show the authenticated account from `gcloud config get-value account 2>/dev/null`, or the error.

#### 2. BigQuery

```bash
bq ls --max_results=1 acme-analytics-prod: 2>/dev/null
```

- **PASS** if the command exits 0.
- **FAIL** if it errors, times out, or `bq` is not found.
- **Details**: Note if `bq` is missing vs. auth failure vs. project access issue.

#### 3. GitLab

```bash
glab auth status 2>/dev/null
```

- **PASS** if the command exits 0 and shows an authenticated user.
- **FAIL** if it errors or `glab` is not installed.
- **Details**: Show the authenticated host/user, or the error.

#### 4. Atlassian

Check if both `ATLASSIAN_EMAIL` and `ATLASSIAN_API_TOKEN` environment variables are set (non-empty).

- **PASS** if both are set.
- **FAIL** if either is missing or empty.
- **Details**: Show `ATLASSIAN_EMAIL` value (mask the token — just confirm it is set). If missing, say which var(s) are unset.

#### 5. Smartsheet

Check if `SMARTSHEET_API_TOKEN` environment variable is set (non-empty).

- **PASS** if set.
- **FAIL** if missing or empty.
- **Details**: Confirm the token is set (do NOT print the value). If missing, say so.

#### 6. SQL Server

```bash
uv run python scripts/sqlserver_query.py --database master --query "SELECT 1 AS ok" 2>&1 | head -10
```

This checks the **prod** default (the health check always targets prod; a specific environment
can be checked with `--environment <env>`). The helper prints a diagnostic to stderr
(`account=… env=… scope=… login=…`) showing the environment and which credential set was
resolved (standard vs restricted), then the query result.

- **PASS** if it returns the result row (`ok: 1`).
- **FAIL** if it errors. Distinguish the cause from the helper output:
  - **Permission denied reading a secret** → the user isn't authorized for the resolved
    credential set (expected for a restricted user reaching the standard secret) — IAM boundary.
  - **Connection timeout / "Adaptive Server is unavailable"** → network. Check whether the
    instance is reachable from where you are (VPC peering, VPN, or an allowlisted IP).
  - **pymssql not installed** → `uv add pymssql`.
- **Details**: Report the resolved `scope`/`login` and the failure category.

#### 7. Knowledge Bundle

```bash
ls ../data-team-knowledge/index.md >/dev/null 2>&1 && echo BUNDLE_OK
git -C ../data-team-knowledge fetch --dry-run 2>/dev/null && echo UPSTREAM_REACHABLE
python3 ../data-team-knowledge/tools/validate_okf.py >/dev/null 2>&1 && echo BUNDLE_VALID
```

- **PASS** if the sibling bundle is present and validates. `CLAUDE.md` `@`-imports
  `../data-team-knowledge/index.md`, so a missing clone means every session starts with a
  broken import and no domain routing.
- **FAIL** if the clone is missing — fix with
  `git clone https://github.com/filustre23/data-team-knowledge ../data-team-knowledge`.
- **WARN** (not fail) if the remote is unreachable; the local checkout still routes fine.
- **Details**: report the bundle's HEAD date, so a months-stale clone is visible.

#### 8. uv Environment

```bash
uv sync --check 2>/dev/null
```

- **PASS** if the command exits 0 (venv is in sync with `pyproject.toml`).
- **FAIL** if it exits non-zero or `uv` is not installed.
- **Details**: If out of sync, note that. If `.venv` directory does not exist at all, note that separately. If `uv` is not found, say so.

#### 9. Hooks

Check that every file in `hooks/` is executable (`test -x`).

- **PASS** if all hook scripts are executable.
- **FAIL** if any script is not executable.
- **Details**: List any non-executable scripts by filename.

#### 10. Skills

```bash
bash tests/test_frontmatter.sh 2>/dev/null
```

- **PASS** if the command exits 0 (all skill frontmatter is valid).
- **FAIL** if it exits non-zero or the test script is not found.
- **Details**: Show the error output if it fails. If the script is missing, say so.

#### 11. Data Live Docs

Check if data-live-docs is installed at `~/.data-live-docs/`.

```bash
test -d ~/.data-live-docs && test -f ~/.data-live-docs/data-docs-helper.sh && echo "OK" || echo "NOT INSTALLED"
```

- **PASS** if the directory exists and `data-docs-helper.sh` is present.
- **FAIL** if not installed.
- **Details**: If installed, run `~/.data-live-docs/data-docs-helper.sh list_sources 2>/dev/null | head -3` to show available doc sources. If missing, suggest: "Install with: `curl -fsSL https://raw.githubusercontent.com/filustre23/data-live-docs/main/install.sh | bash`"

#### 12. MCP Server

Check that `.mcp.json` exists in the repo root and is valid JSON.

- **PASS** if the file exists and parses as valid JSON.
- **FAIL** if the file is missing or contains invalid JSON.
- **Details**: If valid, note how many servers are configured (count top-level keys in `mcpServers` if present). If invalid, note the parse error.

#### 13. Outlook / Teams / Power BI sign-in

These use delegated auth-code + PKCE (browser sign-in, loopback redirect), so the
check is whether *this person* has signed in — there is no shared credential to
inspect.

Check whether `outlook` and `teams` are registered in `.mcp.json`, and whether
the MSAL token cache exists at `~/.config/claude-code-data-hub/msal_token_cache.json`.

- **PASS** if both servers are registered and the cache file exists.
- **WARN** if the servers are registered but no cache file exists — the person
  has not signed in yet. Point them at the `authenticate` tool on either server.
- **SKIP** if neither server is registered (optional services; `.mcp.json` is
  gitignored so a fresh checkout will not have them — see `/setup-init` Step 5b).
- `powerbi` is optional and only reported if registered. Its consent is separate
  from Graph (different resource), so the shared cache existing does **not** mean
  Power BI works — the only real check is calling `mcp__powerbi__list_workspaces`.
- **Details**: Never print cache contents; report only whether it exists, and
  its mode (expect `600`).

### Output Format

After running all checks, present the results in this table:

```
| # | Component | Status | Details |
|---|-----------|--------|---------|
| 1 | GCP Auth | PASS | Authenticated as user@example.com |
| 2 | BigQuery | FAIL | `bq` command not found |
| 3 | GitLab | PASS | Logged in to gitlab.com as username |
| ... | ... | ... | ... |
```

After the table, print a summary line:

```
Health check complete: X/12 passed.
```

If any checks failed, add a suggestion:

```
Run `/setup-init` to configure missing services.
```

### Auth quick reference (for failed checks)

| Service | Check | Login / fix |
|---------|-------|-------------|
| `bigquery` / `fhir` | `gcloud auth application-default print-access-token` | `gcloud auth application-default login` |
| `gitlab` | `glab auth status` | `glab auth login` |
| `atlassian` | `ATLASSIAN_EMAIL` + `ATLASSIAN_API_TOKEN` env vars set | Create a token at https://id.atlassian.com/manage-profile/security/api-tokens and export both vars |
| `s3` | `gcloud secrets versions access latest --secret=AWS_ACCESS_KEY_ID --project=acme-analytics-prod` | `gcloud auth application-default login` (creds come from Secret Manager) |
| `sqlserver` | `uv run python -c "import pymssql"` + secret access | `uv add pymssql`, connect to VPN (laptop only), and authenticate `gcloud` with access to `acme-analytics-prod` |

## Rules

- Do NOT attempt to fix any issues — this skill is diagnostic only.
- Do NOT print secrets, tokens, or access tokens in the output. Only confirm they exist.
- Run checks independently — a failure in one check must not prevent other checks from running.
- Timeout long-running commands after 10 seconds to avoid blocking.
- Run all checks from the repo root (`/Users/fidelilustre/Documents/claude-code-data-hub` or wherever the hub is cloned).
