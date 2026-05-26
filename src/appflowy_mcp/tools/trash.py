from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import Context

from ..server import mcp
from ._common import client_from, resolve_workspace_id


@mcp.tool()
async def move_page_to_trash(
    ctx: Context,
    page_id: str,
    workspace_id: str | None = None,
) -> dict[str, Any]:
    """Move a page to the workspace trash (reversible)."""
    wid = resolve_workspace_id(ctx, workspace_id)
    return await client_from(ctx).post(
        f"/api/workspace/{wid}/page-view/{page_id}/move-to-trash", json={}
    )


@mcp.tool()
async def list_trash(
    ctx: Context,
    workspace_id: str | None = None,
) -> dict[str, Any]:
    """List all pages currently in the workspace trash."""
    wid = resolve_workspace_id(ctx, workspace_id)
    return await client_from(ctx).get(f"/api/workspace/{wid}/trash")


@mcp.tool()
async def restore_page_from_trash(
    ctx: Context,
    page_id: str,
    workspace_id: str | None = None,
) -> dict[str, Any]:
    """Restore a trashed page back into the workspace."""
    wid = resolve_workspace_id(ctx, workspace_id)
    return await client_from(ctx).post(
        f"/api/workspace/{wid}/page-view/{page_id}/restore-from-trash", json={}
    )


@mcp.tool()
async def delete_page_permanently(
    ctx: Context,
    page_id: str,
    workspace_id: str | None = None,
) -> dict[str, Any]:
    """Permanently delete a page from trash. Irreversible."""
    wid = resolve_workspace_id(ctx, workspace_id)
    return await client_from(ctx).delete(
        f"/api/workspace/{wid}/trash/{page_id}"
    )
