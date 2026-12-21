"""Find projects, timelines, clips, and media pool items by name or position."""

from __future__ import annotations

from typing import Any

from jonathan_davinci_mcp.errors import ResolveError
from jonathan_davinci_mcp.session import get_resolve


def project_manager() -> Any:
    manager = get_resolve().GetProjectManager()
    if manager is None:
        raise ResolveError("Resolve did not return a project manager.")
    return manager


def current_project() -> Any:
    project = project_manager().GetCurrentProject()
    if project is None:
        raise ResolveError("No project is open in DaVinci Resolve.")
    return project


def current_timeline() -> Any:
    timeline = current_project().GetCurrentTimeline()
    if timeline is None:
        raise ResolveError("No timeline is open. Create or switch to a timeline first.")
    return timeline


def media_pool() -> Any:
    pool = current_project().GetMediaPool()
    if pool is None:
        raise ResolveError("Resolve did not return the media pool.")
    return pool


def find_timeline(name: str | None = None) -> Any:
    if not name:
        return current_timeline()
    project = current_project()
    count = int(project.GetTimelineCount() or 0)
    for index in range(1, count + 1):
        timeline = project.GetTimelineByIndex(index)
        if timeline and timeline.GetName() == name:
            return timeline
    raise ResolveError(f"No timeline named {name!r}.")


def list_timelines() -> list[dict[str, Any]]:
    project = current_project()
    current = project.GetCurrentTimeline()
    current_name = current.GetName() if current else None
    rows = []
    count = int(project.GetTimelineCount() or 0)
    for index in range(1, count + 1):
        timeline = project.GetTimelineByIndex(index)
        if not timeline:
            continue
        name = timeline.GetName()
        rows.append(
            {
                "index": index,
                "name": name,
                "current": name == current_name,
                "start_frame": timeline.GetStartFrame(),
                "end_frame": timeline.GetEndFrame(),
            }
        )
    return rows


def track_items(track_type: str, track_index: int, timeline_name: str | None = None) -> list[Any]:
    timeline = find_timeline(timeline_name)
    items = timeline.GetItemListInTrack(track_type, track_index)
    return list(items or [])


def find_clip(
    track_type: str = "video",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> Any:
    items = track_items(track_type, track_index, timeline_name)
    if clip_name:
        for item in items:
            if item.GetName() == clip_name:
                return item
        raise ResolveError(
            f"No clip named {clip_name!r} on {track_type} track {track_index}."
        )
    if clip_index < 1 or clip_index > len(items):
        raise ResolveError(
            f"Clip index {clip_index} is out of range on {track_type} track {track_index}. "
            f"That track has {len(items)} clip(s)."
        )
    return items[clip_index - 1]


def describe_clip(item: Any, index: int | None = None) -> dict[str, Any]:
    track = None
    try:
        track = item.GetTrackTypeAndIndex()
    except Exception:  # noqa: BLE001 - some items may not expose track info
        track = None
    row = {
        "name": item.GetName(),
        "start": item.GetStart(),
        "end": item.GetEnd(),
        "duration": item.GetDuration(),
        "enabled": item.GetClipEnabled(),
    }
    if index is not None:
        row["index"] = index
    if track:
        row["track_type"] = track[0]
        row["track_index"] = track[1]
    return row


def walk_folder(folder: Any) -> Any:
    return folder


def find_folder(path: str | None = None) -> Any:
    pool = media_pool()
    folder = pool.GetRootFolder()
    if not path or path in {".", "/", "Master", "root"}:
        return folder
    parts = [part for part in path.replace("\\", "/").split("/") if part and part != "Master"]
    for part in parts:
        match = None
        for child in folder.GetSubFolderList() or []:
            if child.GetName() == part:
                match = child
                break
        if match is None:
            raise ResolveError(f"Media pool folder {path!r} was not found.")
        folder = match
    return folder


def find_media_clip(name: str | None = None, media_id: str | None = None, folder_path: str | None = None) -> Any:
    folder = find_folder(folder_path)
    clips = list(folder.GetClipList() or [])
    if media_id:
        for clip in clips:
            if clip.GetMediaId() == media_id or clip.GetUniqueId() == media_id:
                return clip
        raise ResolveError(f"No media pool clip with id {media_id!r} in that folder.")
    if not name:
        raise ResolveError("Provide a media clip name or media id.")
    matches = [clip for clip in clips if clip.GetName() == name]
    if not matches:
        raise ResolveError(f"No media pool clip named {name!r} in that folder.")
    if len(matches) > 1:
        raise ResolveError(f"More than one clip is named {name!r}. Pass media_id instead.")
    return matches[0]


def find_media_clips(names: list[str], folder_path: str | None = None) -> list[Any]:
    return [find_media_clip(name=name, folder_path=folder_path) for name in names]


def require_ok(result: Any, action: str) -> Any:
    if result is False or result is None:
        raise ResolveError(f"Resolve did not complete: {action}.")
    return result
