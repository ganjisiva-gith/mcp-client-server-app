# MCP Client & Server Architecture App

This project provides a simple, dependency-light scaffold for an MCP-style client/server architecture without using FastAPI or cache folders.

## What is included

- A lightweight MCP-like server that accepts JSON-RPC-style requests over HTTP
- A simple client that sends requests to the server
- A minimal Python package structure you can extend for real MCP workflows

## Project layout

- `mcp_architecture/server.py` - minimal server implementation
- `mcp_architecture/client.py` - minimal client implementation
- `pyproject.toml` - package metadata and Python configuration
- `.gitignore` - ignores common local artifacts

## Prerequisites

- Python 3.10 or newer

## Setup

1. Open a terminal in the project folder:
   ```powershell
   cd C:\Users\Administrator\source\repos\mcp-client-server-app
   ```
2. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install the project in editable mode:
   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -e .
   ```

## Run the server

Open one terminal and run:

```powershell
python -m mcp_architecture.server
```

The server listens on `http://127.0.0.1:8765`.

## Run the client

Open a second terminal and run:

```powershell
python -m mcp_architecture.client ping
```

You can also try:

```powershell
python -m mcp_architecture.client echo hello
```

## Example response

A successful `ping` call returns:

```json
{"jsonrpc": "2.0", "id": 1, "result": {"status": "ok", "message": "pong"}}
```

## Next steps

You can extend this scaffold by adding:

- real MCP message handling
- tool registration on the server
- authentication and authorization
- logging and observability
- transport upgrades such as WebSocket or stdio-based messaging
