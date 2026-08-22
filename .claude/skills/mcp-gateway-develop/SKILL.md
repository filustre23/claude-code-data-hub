---
name: mcp-gateway-develop
description: "Develop and deploy MCP tools in a self-hosted MCP server gateway (FastAPI + MCP on Cloud Run behind IAP)."
argument-hint: [tool-suite | task]
---

Build, test, and deploy tools in a self-hosted **MCP server gateway** — a FastAPI + MCP
server on Cloud Run that exposes your data platform to non-technical users through an MCP
client, a REST API, and a chat UI with tool calling.

This skill documents the *pattern*, using placeholder names throughout. Substitute your
own repo, project, and domain on first use; if your org's bundle documents the real
gateway, `/knowledge-lookup mcp gateway` will route you there.

## Repository (substitute your own)

- **Local path:** `~/Documents/<mcp-gateway-repo>`
- **Remote:** `<git-host>:<org>/<mcp-gateway-repo>.git`
- **Artifact Registry:** `<region>-docker.pkg.dev/<gcp-project>/<repo>/<image>`
- **Gateway URL:** `https://mcp.<your-domain>`

The gateway exposes tools via three interfaces: `/mcp` (MCP Streamable HTTP), `/api/*` (REST), `/chat` (Gemini chat UI with tool calling).

Full project structure, GCP/SA configuration, tool-suite reference table, and Terraform pointers are in [references/gateway-reference.md](references/gateway-reference.md).

## Instructions: adding a new tool suite

1. **Create the tool module** in `tools/my_tool.py`:

```python
from __future__ import annotations
import json
from mcp.server.fastmcp import FastMCP
from auth.audit import audited
from auth.context import get_current_user_email

def register_tools(mcp: FastMCP) -> None:
    """Register all MyTool tools on the given MCP server instance."""

    @mcp.tool()
    @audited("my_action")
    async def my_action(param: str) -> str:
        """Tool description shown to Claude/Gemini.

        Args:
            param: What this parameter does.

        Returns human-readable JSON result.
        """
        return json.dumps({"result": "..."}, indent=2)
```

2. **Register in `gateway.py`**: `from tools.my_tool import register_tools as register_my_tools` then `register_my_tools(mcp)` after the other register calls.
3. **Add dependencies** to `pyproject.toml` if needed.
4. **Add secrets/env_vars** to `config.yml` if needed (secrets must exist in Secret Manager).
5. **Update `config/system_prompt.py`** so the Gemini chat UI knows about the new tools.
6. **Bump `version` in `config.yml`** — commit and push; CI auto-builds and deploys.

## Key Patterns

- **Auth**: IAP enforces `domain:<your-domain>`; user email via `get_current_user_email()` (contextvars); per-user Atlassian OAuth for Jira/Confluence (tokens in Datastore); ADC for GCP services; AWS creds via Secret Manager for S3. Defense-in-depth domain check:
  ```python
  def _require_domain() -> str:
      email = get_current_user_email()
      if not email or not email.endswith("@<your-domain>"):
          raise PermissionError("Access restricted to @<your-domain> users.")
      return email
  ```
- **Audit logging**: every tool gets `@audited("tool_name")` — logs `{event, user, tool, params, status, latency_ms, timestamp, error}` as structured JSON.
- **Return format**: always `json.dumps(...)` strings. Success: `{"message", "data"}`. Error: `{"error", "hint", "detail"}` — errors should suggest what to try next.
- **Tool descriptions are critical** — they guide Claude/Gemini on when and how to use each tool.
- **No lazy registration** — the gateway must start and register all tools at import time.
- **Confluence publishing**: `tools/confluence.py` has `create_page`/`update_page` with `_md_to_storage()` markdown conversion; doc-generating tools should produce markdown and defer to those tools.

## Testing

```bash
# Local run
cd ~/Documents/<mcp-gateway-repo>/<package>
pip install -e .
python gateway.py  # localhost:8080

# REST
curl http://localhost:8080/api/tools | python3 -m json.tool
curl -X POST http://localhost:8080/api/tools/list_datasets -H "Content-Type: application/json" -d '{}' | python3 -m json.tool

# MCP via Claude Code
claude mcp add --transport http mcp-local http://localhost:8080/mcp
```

## Common Tasks

- **Add a secret**: add to `secrets.tf` in `~/Documents/<platform-terraform-repo>/projects/<gcp-project>/`, merge TF MR, `echo -n "value" | gcloud secrets versions add SECRET_NAME --data-file=- --project=<gcp-project>`, add to `secrets:` in `config.yml`, read via `os.environ.get(...)`.
- **Bump version**: update `version` in `config.yml`, commit, push — CI handles build + deploy.
- **Add IAP users**: `google_iap_web_backend_service_iam_member.mcp_gateway_users` in `mcp_gateway.tf` (currently `domain:<your-domain>`).
- **Infrastructure changes** (buckets, IAM, services): edit TF in the Terraform repo; CI plans on MR, applies on merge to main.

Notes: use `command bq` (not `bq`) to bypass the zsh alias; use `glab` for GitLab operations.

Use $ARGUMENTS as the development task if provided.
