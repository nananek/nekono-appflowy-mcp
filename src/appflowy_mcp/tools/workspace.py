from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import Context

from ..server import mcp
from ._common import client_from, resolve_workspace_id


@mcp.tool()
async def list_workspaces(ctx: Context) -> dict[str, Any]:
    """List all workspaces the authenticated user can access."""
    return await client_from(ctx).get("/api/workspace")


@mcp.tool()
async def get_workspace_folder(
    ctx: Context,
    workspace_id: str | None = None,
    depth: int = 10,
    root_view_id: str | None = None,
) -> dict[str, Any]:
    """Get the folder/page hierarchy of a workspace.

    Args:
        workspace_id: Workspace UUID. Defaults to APPFLOWY_WORKSPACE_ID env var.
        depth: Maximum hierarchy depth to traverse.
        root_view_id: Optional view ID to use as the traversal root.
    """
    wid = resolve_workspace_id(ctx, workspace_id)
    params: dict[str, Any] = {"depth": depth}
    if root_view_id:
        params["root_view_id"] = root_view_id
    return await client_from(ctx).get(
        f"/api/workspace/{wid}/folder", params=params
    )
