"""Fusion composition tools."""

from __future__ import annotations

from jonathan_davinci_mcp.lookup import find_clip, require_ok
from jonathan_davinci_mcp.results import guard, ok


def _item(track_index, clip_index, clip_name, timeline_name):
    return find_clip("video", track_index, clip_index, clip_name, timeline_name)


@guard
def fusion_comp_list(
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """List Fusion compositions on a timeline clip."""
    item = _item(track_index, clip_index, clip_name, timeline_name)
    return ok(clip=item.GetName(), compositions=list(item.GetFusionCompNameList() or []))


@guard
def fusion_comp_add(
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Add a new Fusion composition to a timeline clip."""
    item = _item(track_index, clip_index, clip_name, timeline_name)
    comp = item.AddFusionComp()
    require_ok(comp, "add a Fusion composition")
    return ok(clip=item.GetName(), compositions=list(item.GetFusionCompNameList() or []))


@guard
def fusion_comp_import(
    path: str,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Import a Fusion composition file onto a timeline clip."""
    item = _item(track_index, clip_index, clip_name, timeline_name)
    comp = item.ImportFusionComp(path)
    require_ok(comp, f"import Fusion composition from {path}")
    return ok(clip=item.GetName(), path=path, compositions=list(item.GetFusionCompNameList() or []))


@guard
def fusion_comp_export(
    path: str,
    comp_index: int = 1,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Export a Fusion composition from a clip to a file."""
    item = _item(track_index, clip_index, clip_name, timeline_name)
    require_ok(item.ExportFusionComp(path, comp_index), f"export Fusion composition to {path}")
    return ok(clip=item.GetName(), path=path, comp_index=comp_index)


@guard
def fusion_comp_delete(
    name: str,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Delete a Fusion composition by name."""
    item = _item(track_index, clip_index, clip_name, timeline_name)
    require_ok(item.DeleteFusionCompByName(name), f"delete Fusion composition {name!r}")
    return ok(clip=item.GetName(), deleted=name)


@guard
def fusion_comp_load(
    name: str,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Load a named Fusion composition as the active composition."""
    item = _item(track_index, clip_index, clip_name, timeline_name)
    comp = item.LoadFusionCompByName(name)
    require_ok(comp, f"load Fusion composition {name!r}")
    return ok(clip=item.GetName(), loaded=name)


@guard
def fusion_comp_rename(
    old_name: str,
    new_name: str,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Rename a Fusion composition on a clip."""
    item = _item(track_index, clip_index, clip_name, timeline_name)
    require_ok(item.RenameFusionCompByName(old_name, new_name), "rename Fusion composition")
    return ok(clip=item.GetName(), name=new_name)


TOOLS = [
    fusion_comp_list,
    fusion_comp_add,
    fusion_comp_import,
    fusion_comp_export,
    fusion_comp_delete,
    fusion_comp_load,
    fusion_comp_rename,
]
