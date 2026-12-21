"""Timeline tools."""

from __future__ import annotations

from typing import Any

from jonathan_davinci_mcp.lookup import (
    current_project,
    current_timeline,
    describe_clip,
    find_media_clips,
    find_timeline,
    list_timelines,
    media_pool,
    require_ok,
    track_items,
)
from jonathan_davinci_mcp.results import guard, ok
from jonathan_davinci_mcp.session import get_resolve

EXPORT_TYPES = {
    "aaf": "EXPORT_AAF",
    "drt": "EXPORT_DRT",
    "edl": "EXPORT_EDL",
    "fcpxml": "EXPORT_FCPXML_1_10",
    "fcpxml_1_8": "EXPORT_FCPXML_1_8",
    "fcpxml_1_9": "EXPORT_FCPXML_1_9",
    "fcpxml_1_10": "EXPORT_FCPXML_1_10",
    "fcp_7_xml": "EXPORT_FCP_7_XML",
    "csv": "EXPORT_TEXT_CSV",
    "tab": "EXPORT_TEXT_TAB",
    "otio": "EXPORT_OTIO",
    "ale": "EXPORT_ALE",
}


@guard
def timeline_list() -> dict:
    """List timelines in the open project."""
    return ok(timelines=list_timelines())


@guard
def timeline_create(name: str) -> dict:
    """Create an empty timeline and make it current."""
    timeline = media_pool().CreateEmptyTimeline(name)
    require_ok(timeline, f"create timeline {name!r}")
    return ok(name=timeline.GetName())


@guard
def timeline_create_from_clips(name: str, clip_names: list[str], folder_path: str | None = None) -> dict:
    """Create a timeline from media pool clips, in the order given."""
    clips = find_media_clips(clip_names, folder_path)
    timeline = media_pool().CreateTimelineFromClips(name, clips)
    require_ok(timeline, f"create timeline {name!r} from clips")
    return ok(name=timeline.GetName(), clips=clip_names)


@guard
def timeline_rename(name: str, timeline_name: str | None = None) -> dict:
    """Rename a timeline. Uses the current timeline when timeline_name is omitted."""
    timeline = find_timeline(timeline_name)
    require_ok(timeline.SetName(name), f"rename timeline to {name!r}")
    return ok(name=name)


@guard
def timeline_duplicate(new_name: str | None = None, timeline_name: str | None = None) -> dict:
    """Duplicate a timeline. Resolve picks a name when new_name is omitted."""
    timeline = find_timeline(timeline_name)
    duplicate = timeline.DuplicateTimeline(new_name) if new_name else timeline.DuplicateTimeline()
    require_ok(duplicate, "duplicate the timeline")
    return ok(name=duplicate.GetName())


@guard
def timeline_switch(name: str) -> dict:
    """Make a timeline current by name."""
    timeline = find_timeline(name)
    require_ok(current_project().SetCurrentTimeline(timeline), f"switch to timeline {name!r}")
    return ok(name=timeline.GetName())


@guard
def timeline_delete(name: str) -> dict:
    """Delete a timeline from the project."""
    timeline = find_timeline(name)
    require_ok(media_pool().DeleteTimelines([timeline]), f"delete timeline {name!r}")
    return ok(deleted=name)


@guard
def timeline_info(timeline_name: str | None = None) -> dict:
    """Summarize a timeline: name, frame range, timecode, tracks, and playhead."""
    timeline = find_timeline(timeline_name)
    tracks = {}
    for track_type in ("video", "audio", "subtitle"):
        count = int(timeline.GetTrackCount(track_type) or 0)
        tracks[track_type] = [
            {
                "index": index,
                "name": timeline.GetTrackName(track_type, index),
                "enabled": timeline.GetIsTrackEnabled(track_type, index),
                "locked": timeline.GetIsTrackLocked(track_type, index),
                "clips": len(track_items(track_type, index, timeline.GetName())),
            }
            for index in range(1, count + 1)
        ]
    return ok(
        name=timeline.GetName(),
        start_frame=timeline.GetStartFrame(),
        end_frame=timeline.GetEndFrame(),
        start_timecode=timeline.GetStartTimecode(),
        playhead=timeline.GetCurrentTimecode(),
        tracks=tracks,
    )


def _clip_infos(
    clip_names: list[str],
    folder_path: str | None,
    track_index: int | None,
    record_frame: int | None,
    media_type: int | None,
    start_frame: int | None,
    end_frame: int | None,
) -> list[dict[str, Any]]:
    infos = []
    for clip in find_media_clips(clip_names, folder_path):
        info: dict[str, Any] = {"mediaPoolItem": clip}
        if start_frame is not None:
            info["startFrame"] = start_frame
        if end_frame is not None:
            info["endFrame"] = end_frame
        if track_index is not None:
            info["trackIndex"] = track_index
        if record_frame is not None:
            info["recordFrame"] = record_frame
        if media_type is not None:
            info["mediaType"] = media_type
        infos.append(info)
    return infos


@guard
def timeline_append_clips(
    clip_names: list[str],
    folder_path: str | None = None,
    track_index: int | None = None,
    media_type: int | None = None,
) -> dict:
    """Append media pool clips to the current timeline. media_type 1 is video only, 2 is audio only."""
    if track_index is None and media_type is None:
        items = media_pool().AppendToTimeline(find_media_clips(clip_names, folder_path))
    else:
        items = media_pool().AppendToTimeline(
            _clip_infos(clip_names, folder_path, track_index, None, media_type, None, None)
        )
    require_ok(items, "append clips to the timeline")
    return ok(added=[describe_clip(item, index) for index, item in enumerate(items, start=1)])


@guard
def timeline_place_clips(
    clip_names: list[str],
    record_frame: int,
    track_index: int = 1,
    folder_path: str | None = None,
    start_frame: int | None = None,
    end_frame: int | None = None,
    media_type: int | None = None,
) -> dict:
    """Place media pool clips at a record frame on the current timeline.

    The scripting API places the clip at that frame. It does not ripple later clips
    to make room, so leave a gap or append when you need the clips at the end.
    """
    items = media_pool().AppendToTimeline(
        _clip_infos(clip_names, folder_path, track_index, record_frame, media_type, start_frame, end_frame)
    )
    require_ok(items, f"place clips at frame {record_frame}")
    return ok(added=[describe_clip(item) for item in items], record_frame=record_frame)


def _delete_clips(
    track_type: str,
    track_index: int,
    clip_indexes: list[int],
    ripple: bool,
    timeline_name: str | None,
) -> dict:
    timeline = find_timeline(timeline_name)
    items = track_items(track_type, track_index, timeline.GetName())
    chosen = []
    for clip_index in clip_indexes:
        if clip_index < 1 or clip_index > len(items):
            raise ValueError(f"Clip index {clip_index} is out of range.")
        chosen.append(items[clip_index - 1])
    require_ok(timeline.DeleteClips(chosen, ripple), "delete timeline clips")
    return ok(deleted=clip_indexes, ripple=ripple)


@guard
def timeline_remove_clips(
    clip_indexes: list[int],
    track_type: str = "video",
    track_index: int = 1,
    timeline_name: str | None = None,
) -> dict:
    """Remove clips by 1-based index and leave a gap."""
    return _delete_clips(track_type, track_index, clip_indexes, False, timeline_name)


@guard
def timeline_ripple_delete(
    clip_indexes: list[int],
    track_type: str = "video",
    track_index: int = 1,
    timeline_name: str | None = None,
) -> dict:
    """Remove clips by 1-based index and close the gap."""
    return _delete_clips(track_type, track_index, clip_indexes, True, timeline_name)


@guard
def timeline_playhead_get() -> dict:
    """Return the current playhead timecode."""
    return ok(timecode=current_timeline().GetCurrentTimecode())


@guard
def timeline_playhead_set(timecode: str) -> dict:
    """Move the playhead to a timecode such as 01:00:05:00."""
    require_ok(current_timeline().SetCurrentTimecode(timecode), f"move the playhead to {timecode}")
    return ok(timecode=timecode)


@guard
def timeline_export(file_path: str, export_type: str = "fcpxml", timeline_name: str | None = None) -> dict:
    """Export the timeline. export_type can be fcpxml, fcpxml_1_8, fcpxml_1_9, fcpxml_1_10, edl, aaf, drt, csv, otio, or ale."""
    key = export_type.strip().lower()
    if key not in EXPORT_TYPES:
        raise ValueError(f"Unknown export type {export_type!r}.")
    resolve = get_resolve()
    constant_name = EXPORT_TYPES[key]
    export_value = getattr(resolve, constant_name)
    subtype = getattr(resolve, "EXPORT_NONE")
    timeline = find_timeline(timeline_name)
    require_ok(timeline.Export(file_path, export_value, subtype), f"export timeline to {file_path}")
    return ok(path=file_path, export_type=key)


@guard
def timeline_detect_scene_cuts() -> dict:
    """Detect scene cuts on the current timeline."""
    require_ok(current_timeline().DetectSceneCuts(), "detect scene cuts")
    return ok(detected=True)


@guard
def timeline_marks_get() -> dict:
    """Read timeline mark in and mark out."""
    return ok(marks=current_timeline().GetMarkInOut())


@guard
def timeline_marks_set(mark_in: int, mark_out: int, mark_type: str = "all") -> dict:
    """Set timeline mark in and mark out. mark_type is video, audio, or all."""
    require_ok(current_timeline().SetMarkInOut(mark_in, mark_out, mark_type), "set timeline marks")
    return ok(mark_in=mark_in, mark_out=mark_out, mark_type=mark_type)


@guard
def timeline_marks_clear(mark_type: str = "all") -> dict:
    """Clear timeline marks."""
    require_ok(current_timeline().ClearMarkInOut(mark_type), "clear timeline marks")
    return ok(cleared=mark_type)


TOOLS = [
    timeline_list,
    timeline_create,
    timeline_create_from_clips,
    timeline_rename,
    timeline_duplicate,
    timeline_switch,
    timeline_delete,
    timeline_info,
    timeline_append_clips,
    timeline_place_clips,
    timeline_remove_clips,
    timeline_ripple_delete,
    timeline_playhead_get,
    timeline_playhead_set,
    timeline_export,
    timeline_detect_scene_cuts,
    timeline_marks_get,
    timeline_marks_set,
    timeline_marks_clear,
]
