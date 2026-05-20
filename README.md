# Databricks MCP Server App

Host the [AI Dev Kit](https://github.com/databricks-solutions/ai-dev-kit) MCP server as a Databricks App — letting you experience 80+ Databricks tools from the AI Playground or any MCP-compatible client (Cursor, Claude Code, etc.), no local setup required.

## What This Is

A wrapper that takes the open-source `databricks-mcp-server` from the [Databricks Solutions](https://github.com/databricks-solutions) team (stdio transport) and deploys it as a Databricks App with Streamable HTTP transport. The Playground auto-discovers all tools.

```
app.py            # Import server, expose as Streamable HTTP
app.yaml          # Databricks App runtime config
mcp_bridge.py     # Local stdio bridge for Cursor / Claude Code
requirements.txt  # Pull ai-dev-kit from GitHub
databricks.yml    # Databricks Asset Bundle config
resources/        # DAB resource definitions
```

## Setup

### Prerequisites
- Databricks CLI v0.229.0+ (`databricks --version`)
- A Databricks workspace with Apps enabled
- Authenticated CLI profile (`databricks auth login --host <url>`)

### Deploy

This project uses [Databricks Asset Bundles](https://docs.databricks.com/dev-tools/bundles/index.html) for deployment.

```bash
# Authenticate
databricks auth login --host https://your-workspace.cloud.databricks.com

# Validate the bundle
databricks bundle validate

# Deploy the app resource and sync source code
databricks bundle deploy

# Start the app (installs packages and launches the server)
databricks bundle run mcp_app

# Deploy to a specific target
databricks bundle deploy -t prod
databricks bundle run mcp_app -t prod
```

> **Important:** The app name must start with `mcp-` for the Playground to discover it as a custom MCP server. The default name `mcp-ai-dev-kit-${bundle.target}` already handles this.

### Connect to AI Playground

1. Open your workspace → **AI Playground**
2. Select a model with the **Tools enabled** label
3. Click **Tools** → **Add tool** → **MCP Servers**
4. Add your app's MCP endpoint: `https://<app-url>/mcp`
5. The Playground auto-discovers all 80+ tools

### Connect to Cursor / Claude Code via MCP Bridge

The `mcp_bridge.py` script proxies the deployed Databricks App to any stdio-based MCP client. It authenticates through the App's OAuth layer using `DatabricksMCPClient` and re-exposes all remote tools as a local stdio MCP server.

Add this to your Cursor MCP config (`~/.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "databricks-mcp-app": {
      "command": "python3",
      "args": [
        "/path/to/databricks-mcp-app/mcp_bridge.py"
      ],
      "env": {
        "DATABRICKS_CONFIG_PROFILE": "your-profile",
        "MCP_SERVER_URL": "https://<app-name>-<workspace-id>.aws.databricksapps.com/mcp"
      }
    }
  }
}
```

| Environment Variable | Description | Default |
|---|---|---|
| `DATABRICKS_CONFIG_PROFILE` | CLI profile for OAuth authentication | `group-demo` |
| `MCP_SERVER_URL` | Streamable HTTP endpoint of the deployed app | *(see mcp_bridge.py)* |

The bridge requires `databricks-sdk`, `databricks-mcp`, and `mcp` packages installed in the Python environment used by `command`.

## Demo Script: Usage Dashboard in 3 Prompts

Once connected in the Playground:

1. **"Query system.billing.usage and show me total DBUs by sku_name for the last 30 days"**
   → Uses SQL tools

2. **"Create a view called main.default.monthly_usage_summary that aggregates DBUs from system.billing.usage by month and sku_name"**
   → Uses SQL tools

3. **"Build a clean AI/BI dashboard that shows weekly and monthly usage trends from that view — a line chart for weekly DBUs over time and a bar chart for monthly DBUs by SKU"**
   → Uses Dashboard tools

Switch to the workspace UI — a published Lakeview dashboard, built from conversation.

## Architecture

```
AI Playground ──Streamable HTTP──▶ Databricks App (this repo)
                                        │
Cursor / Claude Code                    │
     │                                  ▼
     │ stdio               ai-dev-kit MCP Server
     ▼                     (80+ tools via FastMCP)
  mcp_bridge.py ─── HTTP ──▶     │
     (OAuth via SDK)             ▼
                       Databricks APIs (SDK)
                       ├── SQL Warehouses
                       ├── Unity Catalog
                       ├── Jobs / Pipelines
                       ├── Vector Search
                       ├── Model Serving
                       ├── Agent Bricks
                       ├── AI/BI Dashboards
                       ├── Genie
                       └── ...
```
