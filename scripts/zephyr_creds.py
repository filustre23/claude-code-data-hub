#!/usr/bin/env python3
"""Resolve Zephyr Squad Cloud API credentials (bearer token) per user.

Zephyr Squad Cloud's v2 REST API (https://prod-api.zephyr4jiracloud.com/v2)
authenticates with a long-lived bearer token generated in Jira under
Apps -> Zephyr Squad -> API Keys / API access token. Each user stores their own
token in Secret Manager under a per-user secret name; this resolver picks it up
(same model as scripts/atlassian_creds.py).

Resolution precedence (first match wins):
  1. ZEPHYR_API_TOKEN already in the environment.
  2. Per-user secret ZEPHYR_API_TOKEN_<key>, where <key> is derived from the
     active gcloud account local-part (e.g. jane.doe@example.com -> jane_doe).
  3. Shared fallback secret ZEPHYR_API_TOKEN.

Secret access runs as the current user via gcloud, so Secret Manager IAM is the
real boundary: grant each user secretAccessor on their own per-user secret only.

Usage (from repo root) - load the routed token into the current shell:
    eval "$(uv run python scripts/zephyr_creds.py)"
    # now $ZEPHYR_API_TOKEN is set for curl / zephyr_client.py

It prints an `export` statement to stdout and a one-line diagnostic to stderr.
It never prints the token anywhere but the export line.
"""
import os
import re
import shutil
import subprocess
import sys

# GCP project holding the per-user Zephyr secrets. Set GCP_PROJECT in your
# environment (or .claude/settings.local.json "env") — there is no default.
PROJECT = os.environ.get("GCP_PROJECT", "").strip()

# On Windows gcloud is a `.cmd` shim that bare subprocess can't find by name.
GCLOUD = shutil.which("gcloud") or shutil.which("gcloud.cmd") or "gcloud"


def active_account() -> str:
    try:
        out = subprocess.check_output(
            [GCLOUD, "config", "get-value", "account"], stderr=subprocess.DEVNULL,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""
    acct = out.decode().strip().lower()
    return "" if acct in ("", "(unset)") else acct


def user_key(account: str) -> str:
    local = account.split("@", 1)[0]
    return re.sub(r"[^a-z0-9]+", "_", local).strip("_")


def access_secret(name: str) -> str:
    try:
        out = subprocess.check_output(
            [GCLOUD, "secrets", "versions", "access", "latest",
             f"--secret={name}", f"--project={PROJECT}"],
            stderr=subprocess.DEVNULL,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""
    return out.decode().strip()


def resolve():
    """Return (token, scope) using the precedence above."""
    env_token = os.environ.get("ZEPHYR_API_TOKEN", "").strip()
    if env_token:
        return env_token, "env"

    account = active_account()
    key = user_key(account) if account else ""
    if key:
        token = access_secret(f"ZEPHYR_API_TOKEN_{key}")
        if token:
            return token, f"personal:{key}"

    token = access_secret("ZEPHYR_API_TOKEN")
    return token, "shared"


def _sh_single_quote(value: str) -> str:
    return "'" + value.replace("'", "'\\''") + "'"


def main():
    token, scope = resolve()
    if not token:
        print("[zephyr] could not resolve token (no env, personal, or shared "
              "secret found). Run `gcloud auth login`, or store your token: "
              "gcloud secrets create ZEPHYR_API_TOKEN_$(gcloud config get-value "
              "account | cut -d@ -f1 | tr -c 'a-z0-9' '_' | sed 's/_*$//') "
              "--data-file=- --project=<gcp-project>", file=sys.stderr)
        sys.exit(1)
    if scope == "shared":
        print("[zephyr] scope=shared (WARNING: test cases will be attributed to "
              "the shared token owner, not you - add a personal token to act as "
              "yourself)", file=sys.stderr)
    else:
        print(f"[zephyr] scope={scope}", file=sys.stderr)
    print(f"export ZEPHYR_API_TOKEN={_sh_single_quote(token)}")


if __name__ == "__main__":
    main()
