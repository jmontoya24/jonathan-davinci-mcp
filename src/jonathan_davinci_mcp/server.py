"""MCP server entry for Jonathan Montoya's DaVinci Resolve tools."""

from __future__ import annotations

import inspect
from typing import Any

from mcp.server import MCPServer

from jonathan_davinci_mcp.registry import all_tools

INSTRUCTIONS = (
    "Jonathan Montoya's DaVinci Resolve tools. "
    "Open DaVinci Resolve before calling edit tools. "
    "Studio can connect directly when external scripting is set to Local. "
    "The Free edition needs the in-app link started from Workspace > Scripts. "
    "Clip and track indexes are 1-based. "
    "Local AI tools run on this computer and need the optional ai extra."
)


def _signature_without_none_defaults(fn):
    """Keep MCP schemas simple: optional values stay optional."""
    return fn


def build_server() -> MCPServer:
    server = MCPServer(
        "jonathan-davinci-mcp",
        title="Jonathan DaVinci MCP",
        version="1.0.0",
        instructions=INSTRUCTIONS,
    )
    for tool in all_tools():
        server.add_tool(
            tool,
            name=tool.__name__,
            description=(tool.__doc__ or tool.__name__).strip(),
        )
    return server


def run() -> None:
    build_server().run(transport="stdio")


def tool_count() -> int:
    return len(all_tools())


def describe_tool(name: str) -> dict[str, Any]:
    from jonathan_davinci_mcp.registry import tool_map

    tool = tool_map()[name]
    return {
        "name": name,
        "description": (tool.__doc__ or "").strip(),
        "parameters": list(inspect.signature(tool).parameters),
    }
