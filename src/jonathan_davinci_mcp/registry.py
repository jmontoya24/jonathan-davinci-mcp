"""Collect every MCP tool and the area it belongs to."""

from __future__ import annotations

from jonathan_davinci_mcp import local_ai
from jonathan_davinci_mcp.toolsets import (
    app,
    audio,
    clips,
    color,
    fusion,
    gallery,
    markers,
    media,
    project,
    render,
    studio,
    timeline,
    titles,
    tracks,
)

GROUPS = {
    "Resolve": app.TOOLS,
    "Projects": project.TOOLS,
    "Timelines": timeline.TOOLS,
    "Clips": clips.TOOLS,
    "Markers and flags": markers.TOOLS,
    "Media pool": media.TOOLS,
    "Color": color.TOOLS,
    "Fusion": fusion.TOOLS,
    "Render": render.TOOLS,
    "Titles and generators": titles.TOOLS,
    "Audio": audio.TOOLS,
    "Gallery": gallery.TOOLS,
    "Tracks": tracks.TOOLS,
    "Studio features": studio.TOOLS,
    "Local AI": local_ai.TOOLS,
}


def all_tools():
    tools = []
    for group in GROUPS.values():
        tools.extend(group)
    return tools


def tool_map():
    return {tool.__name__: tool for tool in all_tools()}


def grouped_names() -> dict[str, list[str]]:
    return {name: [tool.__name__ for tool in tools] for name, tools in GROUPS.items()}
