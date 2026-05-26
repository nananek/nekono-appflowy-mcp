from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import Context

from ..enums import ViewLayout
from ..server import mcp
from ._common import client_from, resolve_workspace_id


@mcp.tool()
async def create_page(
    ctx: Context,
    parent_view_id: str,
    name: str = "",
    view_layout: int = ViewLayout.Document.value,
    page_data: dict[str, Any] | None = None,
    workspace_id: str | None = None,
) -> dict[str, Any]:
    """Create a new page under a parent view.

    Args:
        parent_view_id: ID of the parent view/folder.
        name: Page title. Empty string uses the server default.
        view_layout: 0=Document, 1=Grid, 2=Board, 3=Calendar.
        page_data: Optional initial document content. AppFlowy block format,
            e.g. {"type": "page", "children": [
                {"type": "paragraph", "data": {"delta": [{"insert": "hello"}]}}
            ]}.
            Supported block types: paragraph, heading (data.level),
            bulleted_list, numbered_list, todo_list, divider, image
            (data: url, width, height). Delta insert attributes:
            href, bold, italic, underline, strikethrough, code, color.
        workspace_id: Defaults to APPFLOWY_WORKSPACE_ID.
    """
    wid = resolve_workspace_id(ctx, workspace_id)
    body: dict[str, Any] = {
        "parent_view_id": parent_view_id,
        "layout": view_layout,
    }
    if name:
        body["name"] = name
    if page_data:
        body["page_data"] = page_data
    return await client_from(ctx).post(
        f"/api/workspace/{wid}/page-view", json=body
    )


@mcp.tool()
async def get_page(
    ctx: Context,
    page_id: str,
    workspace_id: str | None = None,
) -> dict[str, Any]:
    """Get metadata and content for a single page."""
    wid = resolve_workspace_id(ctx, workspace_id)
    return await client_from(ctx).get(
        f"/api/workspace/{wid}/page-view/{page_id}"
    )


@mcp.tool()
async def update_page(
    ctx: Context,
    page_id: str,
    name: str | None = None,
    icon: dict[str, Any] | None = None,
    is_locked: bool | None = None,
    extra: dict[str, Any] | None = None,
    workspace_id: str | None = None,
) -> dict[str, Any]:
    """Update page metadata. Only provided fields are sent.

    Args:
        icon: Object with shape depending on IconType
            (0=Emoji, 1=Url, 2=Icon).
    """
    wid = resolve_workspace_id(ctx, workspace_id)
    body: dict[str, Any] = {}
    if name is not None:
        body["name"] = name
    if icon is not None:
        body["icon"] = icon
    if is_locked is not None:
        body["is_locked"] = is_locked
    if extra is not None:
        body["extra"] = extra
    return await client_from(ctx).patch(
        f"/api/workspace/{wid}/page-view/{page_id}", json=body
    )
