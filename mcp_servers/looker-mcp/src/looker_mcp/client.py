from __future__ import annotations

import asyncio
import os
import sys
from typing import Any

import httpx


class LookerAuthError(RuntimeError):
    pass


class LookerAPIError(RuntimeError):
    def __init__(self, status: int, body: str, method: str, path: str) -> None:
        super().__init__(f"Looker API {status} on {method} {path}: {body[:300]}")
        self.status = status
        self.body = body


_SHARED: "LookerClient | None" = None


def get_shared() -> "LookerClient":
    """Lazy singleton shared by all tool modules — one auth, one connection pool."""
    global _SHARED
    if _SHARED is None:
        _SHARED = LookerClient()
    return _SHARED


class LookerClient:
    """Async wrapper around the Looker 4.0 REST API.

    Auth via OAuth client credentials (LOOKER_CLIENT_ID + LOOKER_CLIENT_SECRET).
    Tokens are cached in-memory and refreshed on 401.
    """

    def __init__(
        self,
        base_url: str | None = None,
        client_id: str | None = None,
        client_secret: str | None = None,
        timeout: float = 60.0,
        verify_ssl: bool | None = None,
    ) -> None:
        self.base_url = (base_url or os.environ.get("LOOKER_BASE_URL") or "").rstrip("/")
        self.client_id = client_id or os.environ.get("LOOKER_CLIENT_ID")
        self.client_secret = client_secret or os.environ.get("LOOKER_CLIENT_SECRET")
        if not self.base_url or not self.client_id or not self.client_secret:
            raise LookerAuthError(
                "LOOKER_BASE_URL, LOOKER_CLIENT_ID, LOOKER_CLIENT_SECRET must be set."
            )
        verify = verify_ssl
        if verify is None:
            v = os.environ.get("LOOKER_VERIFY_SSL", "true").lower()
            verify = v not in ("false", "0", "no")
        self._client = httpx.AsyncClient(
            base_url=f"{self.base_url}/api/4.0",
            timeout=timeout,
            verify=verify,
        )
        self._token: str | None = None
        self._lock = asyncio.Lock()

    async def aclose(self) -> None:
        await self._client.aclose()

    async def _login(self) -> str:
        resp = await self._client.post(
            "/login",
            data={"client_id": self.client_id, "client_secret": self.client_secret},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        if resp.status_code != 200:
            raise LookerAuthError(f"login failed {resp.status_code}: {resp.text[:200]}")
        return resp.json()["access_token"]

    async def _ensure_token(self) -> str:
        if self._token is None:
            async with self._lock:
                if self._token is None:
                    self._token = await self._login()
        return self._token

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
    ) -> Any:
        token = await self._ensure_token()
        clean_params = {k: v for k, v in (params or {}).items() if v is not None}
        for attempt in range(2):
            resp = await self._client.request(
                method,
                path,
                params=clean_params or None,
                json=json,
                headers={"Authorization": f"Bearer {token}"},
            )
            if resp.status_code == 401 and attempt == 0:
                self._token = None
                token = await self._ensure_token()
                continue
            if resp.status_code >= 400:
                raise LookerAPIError(resp.status_code, resp.text, method, path)
            if resp.status_code == 204 or not resp.content:
                return {"ok": True}
            ctype = resp.headers.get("content-type", "")
            if "application/json" in ctype:
                return resp.json()
            return {"raw": resp.text}
        raise LookerAPIError(401, "auth retry exhausted", method, path)
