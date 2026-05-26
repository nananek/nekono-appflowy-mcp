from __future__ import annotations

import os
from typing import Any

import httpx

DEFAULT_BASE_URL = "https://beta.appflowy.cloud"


class AppFlowyConfigError(RuntimeError):
    pass


class AppFlowyClient:
    def __init__(
        self,
        base_url: str | None = None,
        access_token: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        resolved_base = base_url or os.getenv("APPFLOWY_BASE_URL") or DEFAULT_BASE_URL
        resolved_token = access_token or os.getenv("APPFLOWY_ACCESS_TOKEN")
        if not resolved_token:
            raise AppFlowyConfigError(
                "APPFLOWY_ACCESS_TOKEN is not set. "
                "Export it in the environment or pass access_token explicitly."
            )

        self._client = httpx.AsyncClient(
            base_url=resolved_base.rstrip("/"),
            headers={
                "Authorization": f"Bearer {resolved_token}",
                "Accept": "application/json",
            },
            timeout=timeout,
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def request(
        self,
        method: str,
        path: str,
        *,
        json: Any | None = None,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        try:
            response = await self._client.request(
                method, path, json=json, params=params
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            body: Any
            try:
                body = e.response.json()
            except ValueError:
                body = e.response.text
            return {
                "error": f"HTTP {e.response.status_code}",
                "detail": body,
            }
        except httpx.HTTPError as e:
            return {"error": type(e).__name__, "detail": str(e)}

        if not response.content:
            return {"ok": True}
        try:
            return response.json()
        except ValueError:
            return {"ok": True, "raw": response.text}

    async def get(self, path: str, *, params: dict[str, Any] | None = None) -> dict[str, Any]:
        return await self.request("GET", path, params=params)

    async def post(self, path: str, *, json: Any | None = None) -> dict[str, Any]:
        return await self.request("POST", path, json=json)

    async def patch(self, path: str, *, json: Any | None = None) -> dict[str, Any]:
        return await self.request("PATCH", path, json=json)

    async def delete(self, path: str) -> dict[str, Any]:
        return await self.request("DELETE", path)
