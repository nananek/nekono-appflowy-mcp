from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import Context

from ..server import mcp
from ._common import client_from, resolve_workspace_id


@mcp.tool()
async def list_favorites(
    ctx: Context,
    workspace_id: str | None = None,
) -> dict[str, Any]:
    """List all pages favorited in the workspace."""
    wid = resolve_workspace_id(ctx, workspace_id)
    return await client_from(ctx).get(f"/api/workspace/{wid}/favorite")


@mcp.tool()
async def set_page_favorite(
    ctx: Context,
    page_id: str,
    is_favorite: bool,
    workspace_id: str | None = None,
) -> dict[str, Any]:
    """Add or remove a page from favorites."""
    wid = resolve_workspace_id(ctx, workspace_id)
    return await client_from(ctx).post(
        f"/api/workspace/{wid}/page-view/{page_id}/favorite",
        json={"is_favorite": is_favorite},
    )
