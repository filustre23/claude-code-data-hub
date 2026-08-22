# External Services

Skills that touch an external service declare it in frontmatter: `requires: [service]`.
The session checks auth before running the skill and reports what to fix if it fails —
`/setup-health-check` runs the same checks across everything at once, and `/setup-init`
walks you through authenticating interactively.

Authentication is always **your own identity**. Nothing in this repo holds a credential;
skills read them from your local CLI session, your environment, or a secret manager that
authorizes you specifically. That is deliberate — access control then lives in the
service's IAM rather than in a config file anyone could copy.

| Service | Auth | Setup |
|---|---|---|
| BigQuery / FHIR | `gcloud` ADC | `gcloud auth application-default login` |
| GitHub | `gh` CLI | `gh auth login` |
| GitLab | `glab` CLI | `glab auth login` |
| Linear | `LINEAR_API_KEY` | Token from <https://linear.app/settings/api> |
| Snowflake | env vars or `profiles.yml` | Set `SNOWFLAKE_*`, or configure `profiles.yml` |
| SQL Server | Secret Manager, routed per user | `config/sqlserver_hosts.json` + `SQLSERVER_*` secrets — see [`connection-sqlserver`](../.claude/skills/connection-sqlserver/SKILL.md) |
| Looker | `LOOKER_*` env vars | `LOOKER_BASE_URL`, `LOOKER_CLIENT_ID`, `LOOKER_CLIENT_SECRET` (Looker admin → Users → API Keys) |
| Atlassian (Jira/Confluence) | per-user OAuth | `/connection-atlassian` walks the flow |
| Zephyr Squad | `ZEPHYR_API_TOKEN`, or per-user secret | Jira → Apps → Zephyr Squad → API access token |
| AWS S3 | env vars or Secret Manager | `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` |
| SharePoint / OneDrive | Microsoft Graph (delegated) | `MS_GRAPH_TENANT_ID` / `MS_GRAPH_CLIENT_ID` |
| Outlook / Teams | Microsoft Graph (delegated) | Same app registration; own mailbox and chats only |
| Power BI | Power BI REST (delegated) | Own workspaces only; needs *Dataset Execute Queries REST API* enabled |
| Smartsheet | `SMARTSHEET_API_TOKEN` | Smartsheet → Personal Settings → API Access |
| Langfuse | HTTP Basic via MCP | Export the base64 auth from your login shell profile |

## Secrets

Never commit a credential. The patterns in use here, in order of preference:

1. **A CLI session you already have** (`gcloud`, `gh`, `glab`) — nothing to store.
2. **A secret manager, read as you** — the skill fetches the secret at call time, so the
   service's IAM decides whether you get it. A stale allowlist then fails *closed*, which
   is the property you want.
3. **An environment variable** from your login shell profile — for services with no better
   option. Keep it out of `.mcp.json` and out of any committed file; reference it as
   `${VAR}` so it interpolates from the parent environment at startup.

`hooks/check_no_secrets.sh` runs as a pre-commit hook and CI repeats the scan, but treat
both as a backstop rather than a license to be careless.

## MCP servers

Several services are also reachable through MCP servers declared in `.mcp.json`. They are
**disabled by default** — an MCP server pulls its entire tool list into context at
startup, which is exactly the cost this repo tries not to pay by accident. Opt in per user
in `.claude/settings.local.json`; see [`mcp.md`](mcp.md) for the full list and setup.

When an MCP server is available, prefer it for "query / fetch / current state" operations,
and use the matching `connection-*` skill for "how we do things here" methodology. The
skill is the playbook; the MCP server is the transport.
