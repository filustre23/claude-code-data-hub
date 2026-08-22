#!/usr/bin/env python3
"""Reusable Zephyr Squad Cloud v2 API client + CLI.

Auth: bearer token from $ZEPHYR_API_TOKEN, or resolved via scripts/zephyr_creds.py
(per-user Secret Manager). Never prints the token.

Base: https://prod-api.zephyr4jiracloud.com/v2

Library use:
    from scripts import zephyr_client as z          # or: import zephyr_client as z
    z.get("/folders", projectKey="ACME", folderType="TEST_CASE")
    z.get_all("/testcases", projectKey="ACME", folderId=123)
    z.post("/testcases", {"projectKey":"ACME","name":"...","folderId":123,
                          "priorityName":"Normal","statusName":"Approved"})
    z.post(f"/testcases/{key}/teststeps",
           {"mode":"OVERWRITE","items":[{"inline":{"description":"...",
            "testData":"...","expectedResult":"..."}}]})

CLI:
    uv run python scripts/zephyr_client.py GET /folders projectKey=ACME folderType=TEST_CASE
    uv run python scripts/zephyr_client.py GET /testcases/ACME-T101
    uv run python scripts/zephyr_client.py POST /testcases '{"projectKey":"ACME", ...}'
"""
import json
import os
import sys
import urllib.request
import urllib.parse
import urllib.error

BASE = "https://prod-api.zephyr4jiracloud.com/v2"


def _token():
    tok = os.environ.get("ZEPHYR_API_TOKEN", "").strip()
    if tok:
        return tok
    # fall back to the per-user resolver
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import zephyr_creds
    tok, scope = zephyr_creds.resolve()
    if not tok:
        raise RuntimeError("No Zephyr token: set $ZEPHYR_API_TOKEN or store a "
                           "per-user secret (see scripts/zephyr_creds.py).")
    return tok


def _req(method, path, params=None, body=None):
    url = path if path.startswith("http") else BASE + path
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + _token())
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"_raw": raw}


def get(path, **params):
    return _req("GET", path, params=params or None)


def post(path, body):
    return _req("POST", path, body=body)


def put(path, body):
    return _req("PUT", path, body=body)


def get_all(path, **params):
    """Follow pagination; return all 'values'."""
    params.setdefault("maxResults", 100)
    out, start = [], 0
    while True:
        params["startAt"] = start
        st, d = get(path, **params)
        if st != 200:
            raise RuntimeError(f"{st}: {d}")
        out.extend(d.get("values", []))
        if d.get("isLast", True) or not d.get("values"):
            break
        start += len(d["values"])
    return out


if __name__ == "__main__":
    method = sys.argv[1].upper()
    path = sys.argv[2]
    if method == "GET":
        kv = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
        st, d = get(path, **kv)
    elif method in ("POST", "PUT"):
        st, d = _req(method, path, body=json.loads(sys.argv[3]))
    else:
        raise SystemExit("method must be GET/POST/PUT")
    print(st)
    print(json.dumps(d, indent=2)[:6000])
