"""Toolbelt assembly for agents.

Collects third-party tools and local tools (like RAG) into a single list that
graphs can bind to their language models.
"""
from __future__ import annotations

from typing import List
import os
from pathlib import Path

from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_community.tools.arxiv.tool import ArxivQueryRun
from app.rag import retrieve_information

# Optional MCP integration
_CACHED_MCP_TOOLS: List | None = None


def _load_mcp_tools_if_available() -> List:
    """Return MCP tools if the MCP client is available; otherwise empty list.

    This will launch the local MCP server (stdio) as a subprocess and fetch tools.
    Tools are cached after first load to avoid repeated subprocess launches.
    """
    global _CACHED_MCP_TOOLS
    if _CACHED_MCP_TOOLS is not None:
        return _CACHED_MCP_TOOLS

    try:
        import asyncio
        from langchain_mcp_adapters.client import MultiServerMCPClient  # type: ignore
    except Exception:
        return []

    # Resolve server script path
    repo_root = Path(__file__).resolve().parents[1]
    server_path = repo_root / "mcp_server.py"

    command = os.environ.get("MCP_SERVER_COMMAND", "python")
    # Allow override of args via env; otherwise default to local server script
    env_args = os.environ.get("MCP_SERVER_ARGS")
    if env_args:
        args = env_args.split()
    else:
        args = [str(server_path)]

    client = MultiServerMCPClient(
        {
            "local_mcp": {
                "command": command,
                "args": args,
                "transport": "stdio",
            }
        }
    )

    async def _fetch():
        return await client.get_tools()

    try:
        # First try the simple approach - run the async function in a new event loop
        tools = asyncio.run(_fetch())
    except RuntimeError:
        # This error happens if we're already inside an event loop
        # For example, if this code is called from another async function
        # In that case, we need to:
        # 1. Create a brand new event loop
        loop = asyncio.new_event_loop()
        try:
            # 2. Set it as the current loop
            asyncio.set_event_loop(loop)
            # 3. Run our async function in this new loop
            tools = loop.run_until_complete(_fetch())
        finally:
            # 4. Clean up by removing the loop reference and closing it
            # This prevents memory leaks
            asyncio.set_event_loop(None)
            loop.close()

    _CACHED_MCP_TOOLS = list(tools) if tools else []
    return _CACHED_MCP_TOOLS


def get_tool_belt() -> List:
    """Return the list of tools available to agents (Tavily, Arxiv, RAG, MCP)."""
    tavily_tool = TavilySearchResults(max_results=5)
    tools: List = [tavily_tool, ArxivQueryRun(), retrieve_information]
    # Try to include MCP tools (if adapter is installed and server is available)
    tools.extend(_load_mcp_tools_if_available())
    return tools


