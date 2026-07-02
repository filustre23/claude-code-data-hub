"""Custom Looker MCP server entrypoint.

Registers ~106 tools across 8 Looker API tags (Dashboard, Query, Look, Folder,
ColorCollection, Theme, Content, LookmlModel). Read + create + update + copy/move.
No DELETE methods (deletions stay manual).

Auth via env vars: LOOKER_BASE_URL, LOOKER_CLIENT_ID, LOOKER_CLIENT_SECRET.
Optional: LOOKER_VERIFY_SSL (default true).
"""
from __future__ import annotations

import sys

from mcp.server.fastmcp import FastMCP

from looker_mcp.tools import ALL_MODULES

mcp = FastMCP("looker")


def main() -> None:
    total = 0
    for mod in ALL_MODULES:
        n = mod.register(mcp)
        total += n
        print(f"[looker-mcp] registered {n:>3} tools from {mod.__name__}", file=sys.stderr)
    print(f"[looker-mcp] total: {total} tools", file=sys.stderr)
    mcp.run()


if __name__ == "__main__":
    main()
