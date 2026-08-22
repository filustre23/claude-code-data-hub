---
name: connection-sqlserver
description: "Query and explore SQL Server with pymssql — run SQL, list databases and tables, inspect schemas. Credentials route per user through Secret Manager; prod is read-only."
argument-hint: [query|list-databases|list-tables|schema] [args]
requires: [sqlserver]
allowed-tools: Bash(uv run python scripts/sqlserver_query.py --action list-databases*) Bash(uv run python scripts/sqlserver_query.py --action list-tables*) Bash(uv run python scripts/sqlserver_query.py --action schema*)
---

Query and explore SQL Server databases using `pymssql` with credentials from GCP Secret Manager.

## Connection Details

- **Environments** (`--environment`, default `prod`): `prod` is the **default for every
  query** — only target a non-prod environment when the user explicitly names it. The
  instances themselves live in `config/sqlserver_hosts.json` (gitignored; copy
  `config/sqlserver_hosts.example.json`). Point `prod` at a **read replica**, and treat
  it and any load-test replica as read-only.
- **Port**: `1433`
- **Auth**: the SQL Server login is selected automatically from your Google identity. Most users get the standard read-only login; principals listed under `restricted_principals` in the host config get a more limited one. Credentials are per-environment Secret Manager secrets — `SQLSERVER_<ENV>_USER` / `SQLSERVER_<ENV>_PASSWORD`, plus `_RESTRICTED` variants. Routing is handled by `scripts/sqlserver_query.py` and **enforced by Secret Manager IAM** — the config file decides which secret to ask for, IAM decides whether you may read it.
- **Access level**: grant read-only (`db_datareader`) on prod and any replica. Non-prod
  environments typically allow writes and DDL so developers can build and migrate.
  **Treat any write or DDL (`INSERT`/`UPDATE`/`DELETE`/`CREATE`/`ALTER`/`DROP`/`TRUNCATE`)
  as a change**: run it only against a non-prod environment, and only when the user clearly
  intends a modification. The `bash_safety_guard` hook allows `DROP`/`TRUNCATE` only when
  the command explicitly names a non-prod `--environment`; it blocks them everywhere else,
  including raw SQL that bypasses this helper.
- **Databases**: run `--action list-databases` to discover them. If the bundle documents
  the databases for your org, `/knowledge-lookup sql server databases` will route you there.
  - Note: a SQL Server database named `FHIR` is an operational HL7 store and is **not** the
    same thing as a GCP Healthcare FHIR Store — that one is served by `connection-fhir`
    over HTTPS. Don't conflate them.

## Instructions

1. **Parse $ARGUMENTS** for the action and parameters. Supported actions:
   - **query** (default): Run a SQL query
   - **list-databases**: List available databases
   - **list-tables**: List tables in a database
   - **schema**: Inspect a table's schema

2. **Connection**: Always go through the routing helper `scripts/sqlserver_query.py`. It
   resolves your Google identity, fetches the correct credential set (standard vs restricted),
   and connects via `pymssql`. Do **not** fetch `SQLSERVER_*` secrets or call
   `pymssql.connect(...)` directly — that bypasses the per-user routing/boundary.

   **Environment**: the helper defaults to the **prod read replica**. Add
   `--environment <non-prod-env>` **only when the user explicitly names a non-prod
   environment** — never infer it; if ambiguous, ask. All examples below run against prod
   unless an `--environment` flag is added.

3. **Execute the action** by invoking the helper via `uv run` (run from the repo root):

   ### Query
   ```bash
   uv run python scripts/sqlserver_query.py --database <database> --query "<query>"
   ```
   - Add a default `TOP 100` unless the user specifies otherwise.
   - The helper prints a one-line diagnostic to stderr (`account=… env=… scope=… login=… db=…`)
     and the result rows as JSON to stdout.

   ### Query a non-prod environment (only when the user asks for it)
   ```bash
   uv run python scripts/sqlserver_query.py --environment qa --database <database> --query "<query>"
   ```

   ### List databases
   ```bash
   uv run python scripts/sqlserver_query.py --action list-databases
   ```

   ### List tables in a database
   ```bash
   uv run python scripts/sqlserver_query.py --action list-tables --database <database>
   ```

   ### Schema
   ```bash
   uv run python scripts/sqlserver_query.py --action schema --database <database> --table <table>
   ```

4. **Format results** as readable markdown tables.

5. **If it fails**: check the helper's stderr diagnostic, then:
   - **Permission denied reading a secret** → your account isn't authorized for that
     credential set (e.g. a restricted user reaching for the standard secret). The helper
     prints which account/scope it resolved. This is the IAM boundary working as intended.
   - **Failed to read secret 'SQLSERVER_<ENV>_…'** → that non-prod environment isn't
     provisioned yet (logins/secrets not created). Prod is always available.
   - **Connection timeout / "Adaptive Server is unavailable"** → network. Check whether the
     instance is reachable from where you are (VPC peering, VPN, or an allowlisted IP).
   - User has `gcloud` authenticated (`gcloud config get-value account`) with the
     `acme-analytics-prod` project; `pymssql` is installed (`uv add pymssql`).

Use $ARGUMENTS for the action and parameters.
