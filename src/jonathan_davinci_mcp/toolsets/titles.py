"""Title and generator tools."""

from __future__ import annotations

from jonathan_davinci_mcp.lookup import current_timeline, describe_clip, require_ok
from jonathan_davinci_mcp.results import guard, ok


def _inserted(item, kind: str, name: str | None = None) -> dict:
    require_ok(item, f"insert {kind}")
    payload = {"kind": kind, "clip": describe_clip(item)}
    if name:
        payload["name"] = name
    return ok(**payload)


@guard
def title_insert(title_name: str = "Text+") -> dict:
    """Insert a title at the playhead. Text+ is the usual built-in title."""
    return _inserted(current_timeline().InsertTitleIntoTimeline(title_name), "title", title_name)


@guard
def title_fusion_insert(title_name: str) -> dict:
    """Insert a Fusion title at the playhead."""
    return _inserted(current_timeline().InsertFusionTitleIntoTimeline(title_name), "fusion title", title_name)


@guard
def generator_insert(generator_name: str) -> dict:
    """Insert a generator at the playhead, such as Solid Color or 10 Step."""
    return _inserted(current_timeline().InsertGeneratorIntoTimeline(generator_name), "generator", generator_name)


@guard
def generator_fusion_insert(generator_name: str) -> dict:
    """Insert a Fusion generator at the playhead."""
    return _inserted(
        current_timeline().InsertFusionGeneratorIntoTimeline(generator_name),
        "fusion generator",
        generator_name,
    )


@guard
def fusion_composition_insert() -> dict:
    """Insert an empty Fusion composition at the playhead."""
    return _inserted(current_timeline().InsertFusionCompositionIntoTimeline(), "fusion composition")


@guard
def generator_ofx_insert(generator_name: str) -> dict:
    """Insert an OFX generator at the playhead."""
    return _inserted(current_timeline().InsertOFXGeneratorIntoTimeline(generator_name), "ofx generator", generator_name)


TOOLS = [
    title_insert,
    title_fusion_insert,
    generator_insert,
    generator_fusion_insert,
    fusion_composition_insert,
    generator_ofx_insert,
]
