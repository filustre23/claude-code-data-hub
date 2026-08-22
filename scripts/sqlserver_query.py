#!/usr/bin/env python3
"""SQL Server query helper with per-environment routing and per-user credential routing.

Two independent routing dimensions:

1. Environment (`--environment`, default `prod`). Selects which SQL Server instance to
   hit. Prod is expected to be a read replica and is the default for every call —
   non-prod environments are opt-in only and must be named explicitly by the user.
   Hosts come from `config/sqlserver_hosts.json` (see `config/sqlserver_hosts.example.json`),
   which is gitignored so instance endpoints never land in the repo.

2. Login (per-user). One place decides which SQL Server login a given user connects as.
   A restricted group (defined in the same config file under `restricted_principals`)
   connects with a more limited login; everyone else uses the standard one. Routing is
   keyed to the user's own Google identity (`gcloud config get-value account`).

Credentials are fetched at runtime via `gcloud secrets versions access`, which runs as
that user — so Secret Manager IAM is the real boundary, not this file. Grant restricted
principals `secretAccessor` on the restricted secret only. If the routing list goes
stale, a restricted user falls through to the standard secret and is denied by IAM
(fails safe). Secrets are named per environment: `SQLSERVER_<ENV>_USER` /
`SQLSERVER_<ENV>_PASSWORD`, plus `_RESTRICTED` variants.

Actions: query (default), list-databases, list-tables, schema.

Examples:
  uv run python scripts/sqlserver_query.py --database SalesDB \
    --query "SELECT TOP 10 * FROM dbo.Orders"
  uv run python scripts/sqlserver_query.py --action list-databases
  uv run python scripts/sqlserver_query.py --environment qa --action list-tables --database SalesDB
  uv run python scripts/sqlserver_query.py --action schema --database SalesDB --table Orders
"""

import argparse
import json
import os
import pathlib
import subprocess
import sys

import pymssql

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
CONFIG_PATH = REPO_ROOT / "config" / "sqlserver_hosts.json"

PROJECT = os.environ.get("GCP_PROJECT", "").strip()
PORT = 1433
DEFAULT_ENV = "prod"


def load_config() -> dict:
    """Load environment hosts and restricted-principal routing.

    The config file is gitignored on purpose — instance endpoints are environment
    detail, not source. Copy config/sqlserver_hosts.example.json to get started.
    """
    if not CONFIG_PATH.exists():
        raise SystemExit(
            f"Missing {CONFIG_PATH.relative_to(REPO_ROOT)}. Copy "
            "config/sqlserver_hosts.example.json to config/sqlserver_hosts.json "
            "and fill in your instances."
        )
    cfg = json.loads(CONFIG_PATH.read_text())
    if not cfg.get("environments"):
        raise SystemExit(f"{CONFIG_PATH.name} has no 'environments' mapping.")
    return cfg


def active_account() -> str:
    """Return the user's active gcloud account, lowercased."""
    try:
        out = subprocess.check_output(
            ["gcloud", "config", "get-value", "account"],
            stderr=subprocess.DEVNULL,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""
    acct = out.decode().strip().lower()
    return "" if acct in ("", "(unset)") else acct


def access_secret(name: str, allow_missing: bool = False):
    """Fetch a secret version as the current user (IAM is enforced here).

    Returns the secret string, or None when `allow_missing` and it does not exist.
    PERMISSION_DENIED always hard-fails — that is the access boundary, never a fallback.
    """
    if not PROJECT:
        raise SystemExit(
            "GCP_PROJECT is not set. Export it, or set it in "
            '.claude/settings.local.json under "env".'
        )
    try:
        out = subprocess.check_output(
            ["gcloud", "secrets", "versions", "access", "latest",
             f"--secret={name}", f"--project={PROJECT}"],
            stderr=subprocess.PIPE,
        )
    except subprocess.CalledProcessError as e:
        stderr = e.stderr.decode(errors="replace") if e.stderr else ""
        if "PERMISSION_DENIED" in stderr or "Permission denied" in stderr:
            raise SystemExit(
                f"Permission denied reading secret '{name}'. Your account "
                f"({active_account() or 'unknown'}) isn't authorized for this SQL "
                f"Server credential."
            )
        if allow_missing and ("NOT_FOUND" in stderr or "was not found" in stderr):
            return None
        raise SystemExit(f"Failed to read secret '{name}': {stderr.strip()}")
    return out.decode().strip()


def resolve_credentials(env: str, cfg: dict):
    """Pick the credential set for the active user + environment.

    Returns (user, password, scope).
    """
    account = active_account()
    restricted = {a.lower() for a in cfg.get("restricted_principals", [])}
    suffix = "_RESTRICTED" if account in restricted else ""
    scope = "restricted" if suffix else "standard"
    user = access_secret(f"SQLSERVER_{env.upper()}_USER{suffix}")
    password = access_secret(f"SQLSERVER_{env.upper()}_PASSWORD{suffix}")
    return user, password, scope


def run_query(env: str, database: str, sql: str, cfg: dict):
    host = cfg["environments"][env]
    user, password, scope = resolve_credentials(env, cfg)
    print(f"[sqlserver] account={active_account() or 'unknown'} env={env} scope={scope} "
          f"login={user} db={database}", file=sys.stderr)
    conn = pymssql.connect(
        server=host, port=PORT, user=user, password=password,
        database=database, login_timeout=15,
    )
    try:
        cur = conn.cursor(as_dict=True)
        cur.execute(sql)
        rows = cur.fetchall() if cur.description else []
    finally:
        conn.close()
    return rows


def main():
    cfg = load_config()
    environments = list(cfg["environments"])

    p = argparse.ArgumentParser(description="SQL Server query helper with credential routing.")
    p.add_argument("--action", default="query",
                   choices=["query", "list-databases", "list-tables", "schema"])
    p.add_argument("--environment", default=DEFAULT_ENV, choices=environments,
                   help="Target environment (default: prod). Only use a non-prod "
                        "environment when the user explicitly asks for it.")
    p.add_argument("--database", default="master")
    p.add_argument("--query", help="SQL to run (action=query)")
    p.add_argument("--table", help="Table name (action=schema)")
    args = p.parse_args()

    if args.action == "list-databases":
        database, sql = "master", "SELECT name FROM sys.databases ORDER BY name"
    elif args.action == "list-tables":
        database = args.database
        sql = ("SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.TABLES "
               "WHERE TABLE_TYPE='BASE TABLE' ORDER BY TABLE_SCHEMA, TABLE_NAME")
    elif args.action == "schema":
        if not args.table:
            raise SystemExit("--table is required for action=schema")
        database = args.database
        sql = ("SELECT COLUMN_NAME, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH, IS_NULLABLE "
               "FROM INFORMATION_SCHEMA.COLUMNS "
               "WHERE TABLE_NAME=%(table)s ORDER BY ORDINAL_POSITION")
        rows = run_query(args.environment, database,
                         sql.replace("%(table)s", "'" + args.table.replace("'", "''") + "'"),
                         cfg)
        print(json.dumps(rows, default=str, indent=2))
        return
    else:  # query
        if not args.query:
            raise SystemExit("--query is required for action=query")
        database, sql = args.database, args.query

    rows = run_query(args.environment, database, sql, cfg)
    print(json.dumps(rows, default=str, indent=2))


if __name__ == "__main__":
    main()
