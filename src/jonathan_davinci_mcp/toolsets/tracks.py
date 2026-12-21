"""Timeline track tools."""

from __future__ import annotations

from jonathan_davinci_mcp.lookup import current_timeline, require_ok
from jonathan_davinci_mcp.results import guard, ok

TRACK_TYPES = {"video", "audio", "subtitle"}
AUDIO_TYPES = {
    "mono",
    "stereo",
    "lrc",
    "lcr",
    "lrcs",
    "lcrs",
    "quad",
    "5.0",
    "5.0film",
    "5.1",
    "5.1film",
    "7.0",
    "7.0film",
    "7.1",
    "7.1film",
}


def _check_type(track_type: str) -> str:
    key = track_type.strip().lower()
    if key not in TRACK_TYPES:
        raise ValueError("track_type must be video, audio, or subtitle.")
    return key


@guard
def track_list(track_type: str | None = None) -> dict:
    """List timeline tracks. Pass video, audio, or subtitle, or omit it for every type."""
    timeline = current_timeline()
    types = [_check_type(track_type)] if track_type else ["video", "audio", "subtitle"]
    tracks = {}
    for kind in types:
        count = int(timeline.GetTrackCount(kind) or 0)
        tracks[kind] = [
            {
                "index": index,
                "name": timeline.GetTrackName(kind, index),
                "enabled": timeline.GetIsTrackEnabled(kind, index),
                "locked": timeline.GetIsTrackLocked(kind, index),
                "subtype": timeline.GetTrackSubType(kind, index) if kind == "audio" else None,
            }
            for index in range(1, count + 1)
        ]
    return ok(tracks=tracks)


@guard
def track_add(track_type: str, audio_type: str = "stereo", index: int | None = None) -> dict:
    """Add a video, audio, or subtitle track. audio_type applies to audio tracks."""
    kind = _check_type(track_type)
    timeline = current_timeline()
    if kind == "audio":
        audio_key = audio_type.strip().lower()
        if audio_key not in AUDIO_TYPES and not audio_key.startswith("adaptive"):
            raise ValueError(f"Unsupported audio track type {audio_type!r}.")
        options = {"audioType": audio_key}
        if index is not None:
            options["index"] = index
        require_ok(timeline.AddTrack(kind, options), "add an audio track")
    else:
        require_ok(timeline.AddTrack(kind), f"add a {kind} track")
    return ok(track_type=kind, count=timeline.GetTrackCount(kind))


@guard
def track_delete(track_type: str, track_index: int) -> dict:
    """Delete a timeline track."""
    kind = _check_type(track_type)
    require_ok(current_timeline().DeleteTrack(kind, track_index), f"delete {kind} track {track_index}")
    return ok(deleted={"track_type": kind, "track_index": track_index})


@guard
def track_rename(track_type: str, track_index: int, name: str) -> dict:
    """Rename a timeline track."""
    kind = _check_type(track_type)
    require_ok(current_timeline().SetTrackName(kind, track_index, name), "rename track")
    return ok(track_type=kind, track_index=track_index, name=name)


@guard
def track_lock_set(track_type: str, track_index: int, locked: bool) -> dict:
    """Lock or unlock a timeline track."""
    kind = _check_type(track_type)
    require_ok(current_timeline().SetTrackLock(kind, track_index, locked), "set track lock")
    return ok(track_type=kind, track_index=track_index, locked=locked)


@guard
def track_enable_set(track_type: str, track_index: int, enabled: bool) -> dict:
    """Enable or disable a timeline track."""
    kind = _check_type(track_type)
    require_ok(current_timeline().SetTrackEnable(kind, track_index, enabled), "set track enable")
    return ok(track_type=kind, track_index=track_index, enabled=enabled)


TOOLS = [
    track_list,
    track_add,
    track_delete,
    track_rename,
    track_lock_set,
    track_enable_set,
]
