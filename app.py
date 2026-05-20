"""Databricks MCP Server — hosted as a Databricks App.

Wraps the ai-dev-kit MCP server with Streamable HTTP transport
so the Databricks AI Playground can connect to it as a tool source.
"""

import os

from starlette.middleware.cors import CORSMiddleware

from databricks_mcp_server.server import mcp


def _get_allowed_origins() -> list[str]:
    """Build allowed origins from the workspace host + any extras.

    Inside a Databricks App, DATABRICKS_HOST is set automatically.
    The app's own URL (DATABRICKS_APP_URL) is also added if present.
    """
    origins: list[str] = []

    host = os.environ.get("DATABRICKS_HOST", "").rstrip("/")
    if host:
        if not host.startswith("https://"):
            host = f"https://{host}"
        origins.append(host)

    app_url = os.environ.get("DATABRICKS_APP_URL", "").rstrip("/")
    if app_url:
        origins.append(app_url)

    extra = os.environ.get("CORS_EXTRA_ORIGINS", "")
    if extra:
        origins.extend(o.strip() for o in extra.split(",") if o.strip())

    return origins


# ASGI app for uvicorn — Streamable HTTP on /mcp
app = mcp.http_app(path="/mcp", stateless_http=True)

allowed_origins = _get_allowed_origins()
if allowed_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
