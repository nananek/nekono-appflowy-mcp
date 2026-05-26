# appflowy-mcp

An [MCP](https://modelcontextprotocol.io/) server that exposes the
[AppFlowy Cloud](https://appflowy.com/) REST API as tools an LLM can call.

A clean reimplementation — no code shared with upstream.

## Install

Using [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

Or with pip in a virtualenv:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
```

## Configure

The server reads credentials from environment variables at startup:

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `APPFLOWY_ACCESS_TOKEN` | yes | — | Bearer token for the AppFlowy API. |
| `APPFLOWY_BASE_URL` | no | `https://beta.appflowy.cloud` | Base URL of your AppFlowy instance. |
| `APPFLOWY_WORKSPACE_ID` | no | — | Default workspace UUID. Tools that take `workspace_id` fall back to this when omitted. |

## Run

```bash
appflowy-mcp           # installed script
# or
python -m appflowy_mcp
```

The server communicates over stdio, so it's normally launched by an MCP-aware
client (Claude Desktop, Claude Code, etc.) rather than run directly.

### Claude Desktop / Claude Code config

```jsonc
{
  "mcpServers": {
    "appflowy": {
      "command": "appflowy-mcp",
      "env": {
        "APPFLOWY_ACCESS_TOKEN": "...",
        "APPFLOWY_WORKSPACE_ID": "..."
      }
    }
  }
}
```

## Tools

| Tool | Purpose |
| --- | --- |
| `list_workspaces` | List all workspaces the user can access. |
| `get_workspace_folder` | Get the workspace's page/folder tree. |
| `create_page` | Create a new page under a parent view. |
| `get_page` | Fetch a single page's metadata + content. |
| `update_page` | Patch a page's name / icon / lock / extra. |
| `move_page_to_trash` | Soft-delete a page. |
| `list_trash` | List trashed pages. |
| `restore_page_from_trash` | Undo a trash. |
| `delete_page_permanently` | Hard-delete a trashed page. |
| `list_favorites` | List favorited pages. |
| `set_page_favorite` | Add or remove a page from favorites. |

All workspace-scoped tools accept an optional `workspace_id`; it falls back to
`APPFLOWY_WORKSPACE_ID` when omitted.

## Errors

Tools never raise to the client. API errors come back as:

```json
{ "error": "HTTP 401", "detail": { ... } }
```

## License

MIT
