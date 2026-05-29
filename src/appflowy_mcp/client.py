from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Any

import httpx

DEFAULT_BASE_URL = "https://beta.appflowy.cloud"
DEFAULT_TOKEN_STORE = "~/.config/appflowy_mcp/tokens.json"


class AppFlowyConfigError(RuntimeError):
    pass


class AppFlowyAuthError(RuntimeError):
    pass


def default_token_store_path() -> Path:
    return Path(os.getenv("APPFLOWY_TOKEN_STORE", DEFAULT_TOKEN_STORE)).expanduser()


def load_tokens(path: Path) -> dict[str, Any] | None:
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        return None


def save_tokens(path: Path, tokens: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(tokens))
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    tmp.replace(path)


class AppFlowyClient:
    def __init__(
        self,
        base_url: str | None = None,
        access_token: str | None = None,
        refresh_token: str | None = None,
        token_store: Path | None = None,
        timeout: float = 30.0,
    ) -> None:
        resolved_base = base_url or os.getenv("APPFLOWY_BASE_URL") or DEFAULT_BASE_URL
        self._base_url = resolved_base.rstrip("/")
        self._token_store = token_store or default_token_store_path()

        stored = load_tokens(self._token_store) or {}
        self._access_token: str | None = (
            access_token
            or stored.get("access_token")
            or os.getenv("APPFLOWY_ACCESS_TOKEN")
        )
        self._refresh_token: str | None = (
            refresh_token
            or stored.get("refresh_token")
            or os.getenv("APPFLOWY_REFRESH_TOKEN")
        )

        if not self._access_token and not self._refresh_token:
            raise AppFlowyConfigError(
                "No AppFlowy credentials found. "
                "Run `appflowy-mcp login` to sign in, or set "
                "APPFLOWY_REFRESH_TOKEN / APPFLOWY_ACCESS_TOKEN."
            )

        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers={"Accept": "application/json"},
            timeout=timeout,
        )
        self._refresh_lock = asyncio.Lock()

    async def aclose(self) -> None:
        await self._client.aclose()

    def _auth_header(self) -> dict[str, str]:
        if not self._access_token:
            return {}
        return {"Authorization": f"Bearer {self._access_token}"}

    async def _refresh(self) -> None:
        if not self._refresh_token:
            raise AppFlowyAuthError(
                "Access token rejected and no refresh_token available. "
                "Run `appflowy-mcp login` to re-authenticate."
            )
        async with self._refresh_lock:
            token_before = self._refresh_token
            response = await self._client.post(
                "/gotrue/token",
                params={"grant_type": "refresh_token"},
                json={"refresh_token": token_before},
            )
            if response.status_code >= 400:
                try:
                    detail: Any = response.json()
                except ValueError:
                    detail = response.text
                raise AppFlowyAuthError(
                    f"Refresh failed (HTTP {response.status_code}): {detail}"
                )
            data = response.json()
            new_access = data.get("access_token")
            new_refresh = data.get("refresh_token")
            if not new_access or not new_refresh:
                raise AppFlowyAuthError(
                    f"Refresh response missing tokens: {data}"
                )
            self._access_token = new_access
            self._refresh_token = new_refresh
            try:
                save_tokens(
                    self._token_store,
                    {
                        "access_token": new_access,
                        "refresh_token": new_refresh,
                        "expires_at": data.get("expires_at"),
                    },
                )
            except OSError:
                pass

    async def request(
        self,
        method: str,
        path: str,
        *,
        json: Any | None = None,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        async def _send() -> httpx.Response:
            return await self._client.request(
                method,
                path,
                json=json,
                params=params,
                headers=self._auth_header(),
            )

        try:
            response = await _send()
            if response.status_code == 401 and self._refresh_token:
                await self._refresh()
                response = await _send()
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            try:
                body: Any = e.response.json()
            except ValueError:
                body = e.response.text
            return {"error": f"HTTP {e.response.status_code}", "detail": body}
        except AppFlowyAuthError as e:
            return {"error": "AuthError", "detail": str(e)}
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
