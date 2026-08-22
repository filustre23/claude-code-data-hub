---
name: workflow-pr-review
description: "Review a GitLab MR / GitHub PR for bugs and secrets."
argument-hint: [PR/MR url | number | branch]
requires: [gitlab]
allowed-tools: Bash(gh pr view *) Bash(gh pr diff *) Bash(glab mr view *) Bash(glab mr diff *) Bash(git diff *)
---

Review a pull/merge request the way Claude Code's multi-agent Code Review does: fan
out across review dimensions, **verify each finding against the actual diff before
reporting it**, then return a severity-ranked report. Optionally post findings as
inline MR comments.

Pattern adapted from `livedocs claude-code code-review` and `claude-code ultrareview`.

## Inputs

Parse `$ARGUMENTS`:
- **MR/PR reference**: an ID (`9`), a full URL, or empty (review the current branch's diff).
- **`-R <project-path>`**: GitLab project path, e.g. `acme-data/analytics/data-services-cloud-run`. Infer from the URL if a URL was given.
- **`--comment`**: post findings as inline MR notes (default: report only, do **not** post).
- **`--effort low|medium|high`**: low/medium → fewer, high-confidence findings; high → broader coverage, may include uncertain findings (default: medium).

## Output policy

This is analysis output. **Do NOT write the report into the `claude-code-data-hub` repo.**
Write to `~/Documents/analysis/<project>/pr-review-<id>.md` (or `/tmp/`). The
`block_analysis_writes.sh` hook enforces this.

## Instructions

### 1. Detect platform and fetch the diff

- `.gitlab-ci.yml` present or a gitlab.com URL → **GitLab** (`glab`). `.github/` → **GitHub** (`gh`).
- Fetch metadata and the full diff:
  - GitLab: `glab mr view <id> -R <proj>` and `glab mr diff <id> -R <proj>`
  - GitHub: `gh pr view <id>` and `gh pr diff <id>`
- Save the diff to `/tmp/pr-<id>.diff`. Note the source/target branch and head SHA.
- If `glab`/`gh` auth fails, tell the user to run `glab auth login` / `gh auth login`.

### 2. Review across dimensions

Examine the diff (and surrounding code via the repo file API when context is needed)
along each dimension. Treat these as independent passes:

1. **🔒 Secrets & credentials** *(always run — highest priority)*
   - Scan **added lines only** for hardcoded secrets: passwords, API keys, tokens,
     `AKIA…` AWS keys, `client_secret`, tenant IDs, connection strings,
     `-----BEGIN … PRIVATE KEY-----`, long base64/hex literals, `.env` files,
     bearer tokens, OAuth secrets.
   - Flag risky fallbacks: `os.environ.get("SECRET", "<literal>")` with a real value.
   - **Good pattern (not a finding)**: secrets read from `os.environ[...]`, GCP
     Secret Manager, or a `secrets:` manifest injected at deploy time.
   - For each suspected secret, propose the fix: move to GCP Secret Manager and
     reference `--set-secrets=NAME=NAME:latest` (see `workflow-pr-review` → Secret
     Manager proposal section below).
   - Suggest the secret is **rotated** if it was ever committed (git history persists it).

2. **🐛 Correctness** — logic errors, off-by-one, wrong operators, null/empty
   handling, unhandled exceptions, race conditions, incorrect SQL joins/filters,
   resource leaks (unclosed connections/files), edge cases the change misses.

3. **🧩 Conventions & repo rules** — read the repo's `CLAUDE.md` / `REVIEW.md` (every
   level of the directory tree) and flag **newly introduced** violations. Match
   existing naming, structure, and idioms. Check warehouse routing if relevant.

4. **🧪 Tests & safety** — new code paths without tests, removed assertions, missing
   migrations/backward-compat, broken CI config. **Always grep the diff and changed
   YAML/config for merge-conflict markers** (`<<<<<<<`, `=======`, `>>>>>>>`) — a
   committed marker breaks parsing.

### 3. Verify every candidate before reporting (false-positive filter)

For each candidate finding, confirm it against the actual code — this is what
separates signal from noise:
- Cite the exact `file:line` from the diff. Behavior claims need a citation in the
  source, not an inference from a name.
- Re-read the surrounding lines to confirm the issue is real and **introduced by
  this PR** (not pre-existing context shown in the diff).
- Drop anything you cannot substantiate. At `--effort low`, drop anything uncertain.

### 4. Assign severity

| Marker | Severity | Meaning |
|---|---|---|
| 🔴 | **Important** | Must fix before merge: exposed secret, data leak, incorrect logic, broken CI/YAML, non-backward-compatible migration. |
| 🟡 | **Nit** | Worth fixing, not blocking: style, naming, minor cleanup. Cap at 5 inline; summarize the rest as a count. |
| 🟣 | **Pre-existing** | Real bug, but not introduced by this PR. Report separately, never block on it. |

### 5. Write the report

Write to `~/Documents/analysis/<project>/pr-review-<id>.md`:

```markdown
# PR Review: <title> (!<id>)

**Repo**: <project>  •  **Source → target**: <src> → <tgt>  •  **Head**: <sha>
**Tally**: <N> 🔴 Important · <N> 🟡 Nit · <N> 🟣 Pre-existing
**Secrets scan**: ✅ clean  |  ⚠️ N exposed

> One-line verdict. Lead with "No blocking issues" when there are none.

## 🔴 Important
- **`path/file.py:142`** — <issue>. <why it matters>. **Fix**: <action>.

## 🟡 Nit
- **`path:88`** — <issue>. (plus N similar items)

## 🟣 Pre-existing
- **`path:30`** — <issue> (not introduced here).

## Secret Manager proposal
<only if secrets found or config references secrets — see below>
```

Open the report body with the tally so the author sees the shape before the detail.

### 6. Secret Manager proposal (when relevant)

When the PR introduces or relies on secrets, propose wiring them through **GCP Secret
Manager** rather than committing them. Match the repo convention (`config.yml` lists a
`secrets:` array; the deploy template injects each as `--set-secrets=NAME=NAME:latest`
from `latest`). For each secret:

```bash
# Create (or add a version to) the secret in the project the job deploys to
printf '%s' "<VALUE>" | gcloud secrets create NAME \
  --project=<PROJECT_ID> --replication-policy=automatic --data-file=-
# If it already exists, add a new version instead:
printf '%s' "<VALUE>" | gcloud secrets versions add NAME \
  --project=<PROJECT_ID> --data-file=-
# Grant the Cloud Run runtime service account read access
gcloud secrets add-iam-policy-binding NAME --project=<PROJECT_ID> \
  --member="serviceAccount:<RUNTIME_SA>" --role="roles/secretmanager.secretAccessor"
```

Before recommending creation, **check what already exists**:
`gcloud secrets list --project=<PROJECT_ID>` and
`gcloud secrets versions list <NAME> --project=<PROJECT_ID>`. Don't tell the author to
create a secret that already has an enabled version — say so instead.

### 7. Post comments (only with `--comment`)

For each 🔴 / 🟡 finding, post an inline note. GitLab does not support per-line notes
via `glab mr note` for arbitrary lines easily, so post a single threaded summary note
unless line-level positioning is available:
- GitLab: `glab mr note <id> -R <proj> --message "<markdown body>"`
- GitHub: `gh pr review <id> --comment --body "..."` or `gh pr comment`.

Never approve or merge automatically. Reviews inform; they don't gate.

## Notes

- Scale depth to `--effort`: low = a few finders, high-confidence only; high = all
  dimensions, broader coverage.
- For a deeper cloud-based multi-agent review of a GitHub PR, mention the user can run
  `/code-review ultra <PR>` (see `livedocs claude-code ultrareview`). Not available on
  Vertex AI — this skill is the local/GitLab equivalent.

Use `$ARGUMENTS` for the MR reference and flags.
