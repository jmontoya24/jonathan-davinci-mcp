"""Marker and flag tools for timelines, timeline clips, and media pool clips."""

from __future__ import annotations

from typing import Any

from jonathan_davinci_mcp.lookup import find_clip, find_media_clip, find_timeline, require_ok
from jonathan_davinci_mcp.results import guard, ok


def _markers(target: Any) -> dict:
    markers = target.GetMarkers() or {}
    return {str(frame): info for frame, info in markers.items()}


@guard
def marker_timeline_add(
    frame: int,
    color: str = "Blue",
    name: str = "",
    note: str = "",
    duration: int = 1,
    timeline_name: str | None = None,
) -> dict:
    """Add a marker on the timeline at a frame offset from the timeline start."""
    timeline = find_timeline(timeline_name)
    require_ok(timeline.AddMarker(frame, color, name, note, duration, ""), "add a timeline marker")
    return ok(frame=frame, color=color, name=name)


@guard
def marker_timeline_list(timeline_name: str | None = None) -> dict:
    """List markers on a timeline."""
    return ok(markers=_markers(find_timeline(timeline_name)))


@guard
def marker_timeline_delete(
    frame: int | None = None,
    color: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Delete a timeline marker by frame, or every marker of one color. Use color All for every marker."""
    timeline = find_timeline(timeline_name)
    if frame is not None:
        require_ok(timeline.DeleteMarkerAtFrame(frame), f"delete marker at frame {frame}")
        return ok(deleted_frame=frame)
    if color:
        require_ok(timeline.DeleteMarkersByColor(color), f"delete {color} markers")
        return ok(deleted_color=color)
    raise ValueError("Pass frame, or color.")


@guard
def marker_clip_add(
    frame: int,
    color: str = "Blue",
    name: str = "",
    note: str = "",
    duration: int = 1,
    track_type: str = "video",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Add a marker on a timeline clip. frame is relative to the start of the clip."""
    item = find_clip(track_type, track_index, clip_index, clip_name, timeline_name)
    require_ok(item.AddMarker(frame, color, name, note, duration, ""), "add a clip marker")
    return ok(clip=item.GetName(), frame=frame, color=color, name=name)


@guard
def marker_clip_list(
    track_type: str = "video",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """List markers on a timeline clip."""
    item = find_clip(track_type, track_index, clip_index, clip_name, timeline_name)
    return ok(clip=item.GetName(), markers=_markers(item))


@guard
def marker_clip_delete(
    frame: int | None = None,
    color: str | None = None,
    track_type: str = "video",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Delete a clip marker by frame, or every marker of one color."""
    item = find_clip(track_type, track_index, clip_index, clip_name, timeline_name)
    if frame is not None:
        require_ok(item.DeleteMarkerAtFrame(frame), f"delete clip marker at frame {frame}")
        return ok(clip=item.GetName(), deleted_frame=frame)
    if color:
        require_ok(item.DeleteMarkersByColor(color), f"delete {color} clip markers")
        return ok(clip=item.GetName(), deleted_color=color)
    raise ValueError("Pass frame, or color.")


@guard
def flag_add(
    color: str,
    track_type: str = "video",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Add a flag color to a timeline clip."""
    item = find_clip(track_type, track_index, clip_index, clip_name, timeline_name)
    require_ok(item.AddFlag(color), f"add {color} flag")
    return ok(clip=item.GetName(), flags=list(item.GetFlagList() or []))


@guard
def flag_list(
    track_type: str = "video",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """List flag colors on a timeline clip."""
    item = find_clip(track_type, track_index, clip_index, clip_name, timeline_name)
    return ok(clip=item.GetName(), flags=list(item.GetFlagList() or []))


@guard
def flag_clear(
    color: str = "All",
    track_type: str = "video",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Clear one flag color, or every flag when color is All."""
    item = find_clip(track_type, track_index, clip_index, clip_name, timeline_name)
    require_ok(item.ClearFlags(color), f"clear flags {color}")
    return ok(clip=item.GetName(), flags=list(item.GetFlagList() or []))


@guard
def marker_media_add(
    clip_name: str,
    frame: int,
    color: str = "Blue",
    name: str = "",
    note: str = "",
    duration: int = 1,
    folder_path: str | None = None,
) -> dict:
    """Add a marker on a media pool clip."""
    clip = find_media_clip(name=clip_name, folder_path=folder_path)
    require_ok(clip.AddMarker(frame, color, name, note, duration, ""), "add a media marker")
    return ok(clip=clip.GetName(), frame=frame, color=color)


@guard
def marker_media_list(clip_name: str, folder_path: str | None = None) -> dict:
    """List markers on a media pool clip."""
    clip = find_media_clip(name=clip_name, folder_path=folder_path)
    return ok(clip=clip.GetName(), markers=_markers(clip))


@guard
def marker_media_delete(
    clip_name: str,
    frame: int | None = None,
    color: str | None = None,
    folder_path: str | None = None,
) -> dict:
    """Delete a media pool marker by frame, or every marker of one color."""
    clip = find_media_clip(name=clip_name, folder_path=folder_path)
    if frame is not None:
        require_ok(clip.DeleteMarkerAtFrame(frame), f"delete media marker at frame {frame}")
        return ok(clip=clip.GetName(), deleted_frame=frame)
    if color:
        require_ok(clip.DeleteMarkersByColor(color), f"delete {color} media markers")
        return ok(clip=clip.GetName(), deleted_color=color)
    raise ValueError("Pass frame, or color.")


TOOLS = [
    marker_timeline_add,
    marker_timeline_list,
    marker_timeline_delete,
    marker_clip_add,
    marker_clip_list,
    marker_clip_delete,
    flag_add,
    flag_list,
    flag_clear,
    marker_media_add,
    marker_media_list,
    marker_media_delete,
]
