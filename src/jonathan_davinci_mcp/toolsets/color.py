"""Color grading tools."""

from __future__ import annotations

from jonathan_davinci_mcp.lookup import current_project, find_clip, require_ok, track_items
from jonathan_davinci_mcp.results import guard, ok
from jonathan_davinci_mcp.session import get_resolve


def _graph(track_index: int, clip_index: int, clip_name: str | None, timeline_name: str | None, layer: int | None):
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    graph = item.GetNodeGraph(layer) if layer else item.GetNodeGraph()
    if graph is None:
        raise ValueError("Resolve did not return a node graph for that clip.")
    return item, graph


@guard
def color_lut_set(
    lut_path: str,
    node_index: int = 1,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Apply a LUT to a node. Node indexes start at 1. Refresh the LUT list first if Resolve has not seen the file."""
    item, graph = _graph(track_index, clip_index, clip_name, timeline_name, None)
    require_ok(graph.SetLUT(node_index, lut_path), f"set LUT on node {node_index}")
    return ok(clip=item.GetName(), node=node_index, lut=lut_path)


@guard
def color_lut_get(
    node_index: int = 1,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Read the LUT path on a node."""
    item, graph = _graph(track_index, clip_index, clip_name, timeline_name, None)
    return ok(clip=item.GetName(), node=node_index, lut=graph.GetLUT(node_index))


@guard
def color_cdl_set(
    node_index: int = 1,
    slope: str = "1 1 1",
    offset: str = "0 0 0",
    power: str = "1 1 1",
    saturation: str = "1",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Set CDL slope, offset, power, and saturation on a node. RGB values are space-separated strings."""
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    payload = {
        "NodeIndex": str(node_index),
        "Slope": slope,
        "Offset": offset,
        "Power": power,
        "Saturation": str(saturation),
    }
    require_ok(item.SetCDL(payload), "set CDL")
    return ok(clip=item.GetName(), cdl=payload)


@guard
def color_grade_copy(
    source_clip_index: int,
    target_clip_indexes: list[int],
    track_index: int = 1,
    timeline_name: str | None = None,
) -> dict:
    """Copy the grade from one clip to other clips on the same video track."""
    source = find_clip("video", track_index, source_clip_index, None, timeline_name)
    items = track_items("video", track_index, timeline_name)
    targets = []
    for clip_index in target_clip_indexes:
        if clip_index < 1 or clip_index > len(items):
            raise ValueError(f"Clip index {clip_index} is out of range.")
        targets.append(items[clip_index - 1])
    require_ok(source.CopyGrades(targets), "copy grades")
    return ok(source=source.GetName(), targets=target_clip_indexes)


@guard
def color_grade_reset(
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Reset every grade on a clip."""
    item, graph = _graph(track_index, clip_index, clip_name, timeline_name, None)
    require_ok(graph.ResetAllGrades(), "reset grades")
    return ok(clip=item.GetName(), reset=True)


@guard
def color_version_add(
    name: str,
    version_type: int = 0,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Add a color version. version_type 0 is local, 1 is remote."""
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    require_ok(item.AddVersion(name, version_type), f"add version {name!r}")
    return ok(clip=item.GetName(), version=name, version_type=version_type)


@guard
def color_version_list(
    version_type: int = 0,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """List color versions on a clip, and show the current version."""
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    return ok(
        clip=item.GetName(),
        current=item.GetCurrentVersion(),
        versions=list(item.GetVersionNameList(version_type) or []),
    )


@guard
def color_version_load(
    name: str,
    version_type: int = 0,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Load a named color version."""
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    require_ok(item.LoadVersionByName(name, version_type), f"load version {name!r}")
    return ok(clip=item.GetName(), version=name)


@guard
def color_version_delete(
    name: str,
    version_type: int = 0,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Delete a named color version."""
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    require_ok(item.DeleteVersionByName(name, version_type), f"delete version {name!r}")
    return ok(clip=item.GetName(), deleted=name)


@guard
def color_version_rename(
    old_name: str,
    new_name: str,
    version_type: int = 0,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Rename a color version."""
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    require_ok(item.RenameVersionByName(old_name, new_name, version_type), "rename color version")
    return ok(clip=item.GetName(), version=new_name)


def _find_group(name: str):
    for group in current_project().GetColorGroupsList() or []:
        if group.GetName() == name:
            return group
    raise ValueError(f"No color group named {name!r}.")


@guard
def color_group_list() -> dict:
    """List color groups in the open project."""
    groups = current_project().GetColorGroupsList() or []
    return ok(groups=[group.GetName() for group in groups])


@guard
def color_group_create(name: str) -> dict:
    """Create a color group."""
    group = current_project().AddColorGroup(name)
    require_ok(group, f"create color group {name!r}")
    return ok(name=group.GetName())


@guard
def color_group_assign(
    group_name: str,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Assign a clip to a color group."""
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    require_ok(item.AssignToColorGroup(_find_group(group_name)), f"assign group {group_name!r}")
    return ok(clip=item.GetName(), group=group_name)


@guard
def color_group_remove(
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Remove a clip from its color group."""
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    require_ok(item.RemoveFromColorGroup(), "remove clip from color group")
    return ok(clip=item.GetName())


@guard
def color_drx_apply(
    path: str,
    grade_mode: int = 0,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Apply a .drx still grade to a clip. grade_mode: 0 no keyframes, 1 source timecode, 2 start frames."""
    item, graph = _graph(track_index, clip_index, clip_name, timeline_name, None)
    require_ok(graph.ApplyGradeFromDRX(path, grade_mode), f"apply grade from {path}")
    return ok(clip=item.GetName(), path=path)


@guard
def color_lut_export(
    path: str,
    size: str = "33",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Export a clip grade as a LUT. size is 17, 33, 65, or panasonic."""
    sizes = {
        "17": "EXPORT_LUT_17PTCUBE",
        "33": "EXPORT_LUT_33PTCUBE",
        "65": "EXPORT_LUT_65PTCUBE",
        "panasonic": "EXPORT_LUT_PANASONICVLUT",
    }
    key = str(size).strip().lower()
    if key not in sizes:
        raise ValueError("size must be 17, 33, 65, or panasonic.")
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    export_type = getattr(get_resolve(), sizes[key])
    require_ok(item.ExportLUT(export_type, path), f"export LUT to {path}")
    return ok(clip=item.GetName(), path=path, size=key)


@guard
def color_lut_refresh() -> dict:
    """Ask Resolve to refresh its LUT list."""
    require_ok(current_project().RefreshLUTList(), "refresh the LUT list")
    return ok(refreshed=True)


@guard
def color_nodes_list(
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """List color nodes on a clip, with labels, LUTs, and tools."""
    item, graph = _graph(track_index, clip_index, clip_name, timeline_name, None)
    count = int(graph.GetNumNodes() or 0)
    nodes = []
    for index in range(1, count + 1):
        nodes.append(
            {
                "index": index,
                "label": graph.GetNodeLabel(index),
                "lut": graph.GetLUT(index),
                "tools": list(graph.GetToolsInNode(index) or []),
            }
        )
    return ok(clip=item.GetName(), nodes=nodes)


TOOLS = [
    color_lut_set,
    color_lut_get,
    color_cdl_set,
    color_grade_copy,
    color_grade_reset,
    color_version_add,
    color_version_list,
    color_version_load,
    color_version_delete,
    color_version_rename,
    color_group_list,
    color_group_create,
    color_group_assign,
    color_group_remove,
    color_drx_apply,
    color_lut_export,
    color_lut_refresh,
    color_nodes_list,
]
