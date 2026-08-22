# MCP Gateway reference

## Project structure

```
<package>/
├── gateway.py                 # FastMCP + Starlette entrypoint
├── config.yml                 # Version, Cloud Run config, secrets, env_vars
├── Dockerfile                 # Python 3.12 slim
├── pyproject.toml             # Dependencies (hatchling build)
├── auth/
│   ├── middleware.py          # IAP JWT + API key auth
│   ├── atlassian_oauth.py     # Per-user Atlassian OAuth 2.0 (3LO)
│   ├── context.py             # Request-scoped user email (contextvars)
│   └── audit.py               # Structured audit logging decorator
├── config/
│   ├── settings.py            # Environment-based config
│   └── system_prompt.py       # Gemini system instruction
├── routes/
│   ├── registry.py            # Shared mcp + tool_names state
│   ├── api.py                 # REST /api/tools, /api/chat
│   ├── auth_routes.py         # Atlassian OAuth flow
│   ├── gemini.py              # Gemini chat with auto tool-calling
│   ├── chats.py               # Chat history (Datastore)
│   ├── workflows.py           # Saved workflows (Datastore)
│   └── uploads.py             # File upload proxy + S3 downloads
├── tools/                     # MCP tool suites (see table below)
└── static/                    # chat.html, css/, js/
```

## Tool suites

| Suite | Tools | Auth | Description |
|-------|-------|------|-------------|
| `jira.py` | search_issues, get_issue, create_issue, add_comment | Per-user Atlassian OAuth | Jira Cloud API |
| `confluence.py` | search_docs, create_page, update_page | Per-user Atlassian OAuth | Confluence Cloud API |
| `bigquery.py` | list_datasets, get_schema, query_data | ADC (SA) | Read-only BQ queries |
| `s3.py` | s3_list_objects, s3_get_object_info, s3_get_download_url | AWS creds | S3 bucket explorer |
| `fhir.py` | search_fhir, get_fhir_resource | ADC (SA) | Healthcare API FHIR |
| `gitlab.py` | 19 tools | Shared PAT | GitLab projects, MRs, pipelines, issues |
| `uploads.py` | read_uploaded_file | None | Read uploaded files |
| `rules.py` | 10 tools (add/search/list/get/update/deprecate + categories + confluence publish) | ADC (SA) + domain check | Rules knowledge base (Vector Search + GCS) |

## GCP configuration

- **Project:** `<gcp-project>`, **Region:** `us-east1`
- **Service Account:** `mcp-gateway@<gcp-project>.iam.gserviceaccount.com`
- **IAP Client ID:** `546753284880-ukg3r244n3org76gpnoph8lv382c42ut.apps.googleusercontent.com`
- **Gateway URL:** `https://mcp.<your-domain>` (also `https://<load-balancer-ip>`)
- **Cloud Run:** 4Gi, 2 vCPU, min 1 / max 10 instances, 80 concurrency, 300s timeout

### SA permissions

- `roles/aiplatform.user` — Vertex AI (embeddings, Vector Search)
- `roles/bigquery.jobUser` + `roles/bigquery.dataViewer` — BQ queries
- `roles/secretmanager.secretAccessor` — read secrets
- `roles/logging.logWriter` — audit logs
- `roles/storage.objectAdmin` on `<gcp-project>-rules` — rules KB
- Cloud Datastore read/write — Atlassian tokens, chat history

## Terraform (separate repo)

- **Local path:** `~/Documents/<platform-terraform-repo>`
- `projects/<gcp-project>/mcp_gateway.tf` — IAP, LB, NEG, SSL, IAM
- `projects/<gcp-project>/rules_kb.tf` — Vector Search index, GCS bucket
- `projects/<gcp-project>/secrets.tf` — secret containers

## CI/CD

Path trigger on `<package>/**/*`:
1. **Build:** Cloud Build → Artifact Registry (skips if version tag exists)
2. **Deploy:** `gcloud run deploy` with secrets (`--set-secrets=NAME=NAME:latest`) + env_vars (`--set-env-vars`) from `config.yml`
