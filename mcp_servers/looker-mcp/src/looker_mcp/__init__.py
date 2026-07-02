"""Custom Looker MCP server.

Wraps the Looker REST API (https://your-instance.cloud.looker.com/api/4.0) and exposes
~110 tools covering Dashboard, Query, Look, Folder, ColorCollection, Theme,
Content, and LookmlModel — read + create + update + copy/move. No DELETE methods
(deletions are intentionally manual).
"""

__version__ = "0.1.0"
