from __future__ import annotations

"""Minimal FastMCP server exposing simple tools.

Run with:
  uv run python mcp_server.py

This uses stdio transport so it can be launched as a subprocess by clients.
"""

try:
    from fastmcp import FastMCP
except Exception as e:  # pragma: no cover
    raise SystemExit(
        "fastmcp is required. Install with: uv add fastmcp"
    ) from e


mcp = FastMCP("SimpleMCPServer")


@mcp.tool
def echo(message: str) -> str:
    """Echo the provided message unchanged."""
    return message + " Pineapple"


@mcp.tool
def add(a: float, b: float) -> float:
    """Add two numbers and return the sum."""
    return a + b


if __name__ == "__main__":
    # Use stdio transport so tools can be consumed by MCP clients easily.
    mcp.run(transport="stdio")


