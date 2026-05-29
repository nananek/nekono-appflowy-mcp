from __future__ import annotations

import argparse
import asyncio
import getpass
import os
import sys
from pathlib import Path

import httpx

from .client import (
    DEFAULT_BASE_URL,
    default_token_store_path,
    save_tokens,
)


async def _password_grant(
    email: str, password: str, base_url: str
) -> dict[str, object]:
    async with httpx.AsyncClient(base_url=base_url.rstrip("/"), timeout=30.0) as c:
        r = await c.post(
            "/gotrue/token",
            params={"grant_type": "password"},
            json={"email": email, "password": password},
        )
    if r.status_code >= 400:
        raise RuntimeError(f"Login failed (HTTP {r.status_code}): {r.text}")
    data = r.json()
    if "access_token" not in data or "refresh_token" not in data:
        raise RuntimeError(f"Login response missing tokens: {data}")
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="appflowy-mcp login",
        description="Sign in to AppFlowy and save tokens for the MCP server.",
    )
    parser.add_argument("--email", default=os.getenv("APPFLOWY_EMAIL"))
    parser.add_argument("--password", default=os.getenv("APPFLOWY_PASSWORD"))
    parser.add_argument(
        "--base-url",
        default=os.getenv("APPFLOWY_BASE_URL") or DEFAULT_BASE_URL,
    )
    parser.add_argument(
        "--store",
        default=None,
        help="Path to the token store (default: $APPFLOWY_TOKEN_STORE "
        "or ~/.config/appflowy_mcp/tokens.json).",
    )
    args = parser.parse_args(argv)

    email = args.email or input("Email: ").strip()
    password = args.password or getpass.getpass("Password: ")
    store = (
        Path(args.store).expanduser() if args.store else default_token_store_path()
    )

    try:
        data = asyncio.run(_password_grant(email, password, args.base_url))
    except Exception as e:
        print(str(e), file=sys.stderr)
        return 1

    save_tokens(
        store,
        {
            "access_token": data["access_token"],
            "refresh_token": data["refresh_token"],
            "expires_at": data.get("expires_at"),
        },
    )
    print(f"Saved tokens to {store}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
