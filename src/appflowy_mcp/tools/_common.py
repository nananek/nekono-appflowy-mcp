from __future__ import annotations

from mcp.server.fastmcp import Context

from ..client import AppFlowyClient
from ..server import AppContext


def app_context(ctx: Context) -> AppContext:
    return ctx.request_context.lifespan_context  # type: ignore[return-value]


def client_from(ctx: Context) -> AppFlowyClient:
    return app_context(ctx).client


def resolve_workspace_id(ctx: Context, workspace_id: str | None) -> str:
    if workspace_id:
        return workspace_id
    default = app_context(ctx).default_workspace_id
    if default:
        return default
    raise ValueError(
        "workspace_id was not provided and APPFLOWY_WORKSPACE_ID is not set."
    )
