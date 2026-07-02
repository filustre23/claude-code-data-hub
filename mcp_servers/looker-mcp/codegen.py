#!/usr/bin/env python3
"""Generate tool wrappers from the Looker 4.0 OpenAPI spec.

Run: `python3 codegen.py /tmp/looker_swagger.json`

Reads swagger.json (download from <looker_base>/api/4.0/swagger.json) and
emits one Python module per API tag under `src/looker_mcp/tools/`. Each module
exports a `register(mcp, get_client)` function that adds tools to the MCP.

Excluded:
 - DELETE verbs (deletions are intentionally manual)
 - Tags outside the BI-authoring scope (Auth, User, Group, Role, Project,
   Connection, Config, etc.)

Re-run whenever Looker bumps swagger.json.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from textwrap import dedent
from typing import Any

TARGET_TAGS = {
    "Dashboard",
    "Query",
    "Look",
    "Folder",
    "ColorCollection",
    "Theme",
    "Content",
    "LookmlModel",
}
EXCLUDED_VERBS = {"DELETE"}

PY_KEYWORDS = {
    "False", "None", "True", "and", "as", "assert", "async", "await", "break",
    "class", "continue", "def", "del", "elif", "else", "except", "finally",
    "for", "from", "global", "if", "import", "in", "is", "lambda", "nonlocal",
    "not", "or", "pass", "raise", "return", "try", "while", "with", "yield",
    "match", "case",
}
# These shadow common Python builtins; renamed for clarity.
RENAME_PARAMS = {
    "format": "result_format_",
    "from": "from_",
    "type": "type_",
    "id": "id_",
}

PY_TYPES = {
    "string": "str",
    "boolean": "bool",
    "integer": "int",
    "number": "float",
    "array": "list",
    "object": "dict[str, Any]",
}


def sanitize(name: str) -> str:
    n = re.sub(r"[^A-Za-z0-9_]", "_", name)
    if n in PY_KEYWORDS:
        n += "_"
    return RENAME_PARAMS.get(n, n)


def py_type(p: dict[str, Any]) -> str:
    t = p.get("type") or "object"
    return PY_TYPES.get(t, "Any")


def gen_function(op: dict[str, Any], verb: str, path: str) -> str:
    name = op.get("operationId") or op.get("nickname")
    if not name:
        return ""
    summary = (op.get("summary") or "").strip()
    desc = (op.get("description") or "").strip()
    params = op.get("parameters") or []

    path_params = [p for p in params if p.get("in") == "path"]
    query_params = [p for p in params if p.get("in") == "query"]
    body_params = [p for p in params if p.get("in") == "body"]

    sig_args: list[str] = []
    for p in path_params:
        sig_args.append(f"{sanitize(p['name'])}: {py_type(p)}")
    for p in body_params:
        if p.get("required", False):
            sig_args.append("body: dict[str, Any] | list[Any]")
        else:
            sig_args.append("body: dict[str, Any] | list[Any] | None = None")
    for p in query_params:
        nm = sanitize(p["name"])
        t = py_type(p)
        if p.get("required"):
            sig_args.append(f"{nm}: {t}")
        else:
            sig_args.append(f"{nm}: {t} | None = None")

    path_expr = path
    for p in path_params:
        orig = p["name"]
        path_expr = path_expr.replace("{" + orig + "}", "{" + sanitize(orig) + "}")
    path_quoted = f'f"{path_expr}"' if "{" in path_expr else f'"{path_expr}"'

    body_send = "body" if body_params else "None"

    # Docstring
    doc_lines = [summary or name, "", f"{verb} {path}"]
    if desc and desc != summary:
        doc_lines.append("")
        # Cap description length to avoid massive docstrings
        for line in desc.splitlines()[:30]:
            doc_lines.append(line.rstrip())
    for p in path_params + body_params + query_params:
        d = (p.get("description") or "").strip().splitlines()
        if d:
            doc_lines.append(f":param {sanitize(p['name'])}: {d[0]}")

    out: list[str] = []
    out.append("@_register")
    if not sig_args:
        out.append(f"async def {name}() -> Any:")
    elif len(sig_args) == 1:
        out.append(f"async def {name}({sig_args[0]}) -> Any:")
    else:
        out.append(f"async def {name}(")
        for a in sig_args:
            out.append(f"    {a},")
        out.append(") -> Any:")
    out.append('    """' + doc_lines[0])
    for ln in doc_lines[1:]:
        out.append(f"    {ln}".rstrip())
    out.append('    """')
    if query_params:
        out.append("    params = {")
        for p in query_params:
            out.append(f'        "{p["name"]}": {sanitize(p["name"])},')
        out.append("    }")
    else:
        out.append("    params = None")
    out.append(f'    return await _client().request("{verb}", {path_quoted}, params=params, json={body_send})')
    return "\n".join(out) + "\n\n"


def gen_module(tag: str, ops: list[tuple[str, str, dict[str, Any]]]) -> str:
    header = (
        f'"""Auto-generated from Looker OpenAPI spec — tag: {tag}.\n\n'
        'Re-generate via `python3 codegen.py`. Do not edit by hand.\n"""\n'
        "from __future__ import annotations\n\n"
        "from typing import Any\n\n"
        "from looker_mcp.client import get_shared as _client\n\n"
        "_REGISTERED: list = []\n\n\n"
        "def _register(fn):\n"
        "    _REGISTERED.append(fn)\n"
        "    return fn\n\n\n"
        "def register(mcp) -> int:\n"
        '    """Attach this module\'s tools to `mcp`. Returns the tool count."""\n'
        "    for fn in _REGISTERED:\n"
        "        mcp.tool()(fn)\n"
        "    return len(_REGISTERED)\n\n\n"
    )
    body_parts = []
    for verb, path, op in sorted(ops, key=lambda x: (x[2].get("operationId") or "")):
        body_parts.append(gen_function(op, verb, path))
    return header + "".join(body_parts)


def main(spec_path: str) -> None:
    spec = json.loads(Path(spec_path).read_text())
    by_tag: dict[str, list[tuple[str, str, dict[str, Any]]]] = defaultdict(list)
    for path, methods in (spec.get("paths") or {}).items():
        for verb, op in methods.items():
            v = verb.upper()
            if v not in ("GET", "POST", "PATCH", "PUT"):
                continue
            tags = op.get("tags") or []
            for tag in tags:
                if tag in TARGET_TAGS:
                    by_tag[tag].append((v, path, op))

    out_dir = Path(__file__).parent / "src" / "looker_mcp" / "tools"
    out_dir.mkdir(parents=True, exist_ok=True)

    init_lines = ['"""Auto-generated tool registry. Re-generate via codegen.py."""', ""]
    total = 0
    for tag, ops in sorted(by_tag.items()):
        # Skip the create_query duplicate (already in Query tag)
        modname = re.sub(r"(?<!^)(?=[A-Z])", "_", tag).lower()
        init_lines.append(f"from looker_mcp.tools import {modname}  # noqa: E402,F401")
        path = out_dir / f"{modname}.py"
        path.write_text(gen_module(tag, ops))
        print(f"  wrote {path.relative_to(Path(__file__).parent)} ({len(ops)} ops)")
        total += len(ops)

    init_lines.append("")
    init_lines.append("ALL_MODULES = [")
    for tag in sorted(by_tag.keys()):
        modname = re.sub(r"(?<!^)(?=[A-Z])", "_", tag).lower()
        init_lines.append(f"    {modname},")
    init_lines.append("]")

    (out_dir / "__init__.py").write_text("\n".join(init_lines) + "\n")
    print(f"\nGenerated {total} tools across {len(by_tag)} modules")


if __name__ == "__main__":
    spec = sys.argv[1] if len(sys.argv) > 1 else "/tmp/looker_swagger.json"
    main(spec)
