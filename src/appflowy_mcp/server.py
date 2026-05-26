from __future__ import annotations

import os
from contextlib import asynccontextmanager
from dataclasses import dataclass

from mcp.server.fastmcp import FastMCP

from .client import AppFlowyClient


@dataclass
class AppContext:
    client: AppFlowyClient
    default_workspace_id: str | None


@asynccontextmanager
async def lifespan(_server: FastMCP):
    client = AppFlowyClient()
    try:
        yield AppContext(
            client=client,
            default_workspace_id=os.getenv("APPFLOWY_WORKSPACE_ID"),
        )
    finally:
        await client.aclose()


mcp = FastMCP("appflowy", lifespan=lifespan)
