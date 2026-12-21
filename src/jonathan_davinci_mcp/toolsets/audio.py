"""Fairlight and audio tools."""

from __future__ import annotations

from jonathan_davinci_mcp.lookup import current_project, current_timeline, find_clip, require_ok
from jonathan_davinci_mcp.results import guard, ok
from jonathan_davinci_mcp.session import get_resolve


@guard
def audio_fairlight_presets() -> dict:
    """List Fairlight presets available in this Resolve install."""
    return ok(presets=list(get_resolve().GetFairlightPresets() or []))


@guard
def audio_fairlight_apply(preset_name: str) -> dict:
    """Apply a Fairlight preset to the current timeline."""
    require_ok(
        current_project().ApplyFairlightPresetToCurrentTimeline(preset_name),
        f"apply Fairlight preset {preset_name!r}",
    )
    return ok(preset=preset_name)


@guard
def audio_insert_at_playhead(media_path: str, start_offset_samples: int = 0, duration_samples: int = 0) -> dict:
    """Insert an audio file at the playhead on the selected Fairlight track.

    duration_samples 0 asks Resolve to use the rest of the file. Switch to the
    Fairlight page and select the target track first.
    """
    require_ok(
        current_project().InsertAudioToCurrentTrackAtPlayhead(
            media_path, start_offset_samples, duration_samples
        ),
        f"insert audio from {media_path}",
    )
    return ok(path=media_path)


@guard
def audio_voice_isolation_get(track_index: int | None = None, clip_index: int | None = None) -> dict:
    """Read Studio voice isolation for an audio track, or for one audio clip when clip_index is set."""
    if clip_index is not None:
        item = find_clip("audio", track_index or 1, clip_index)
        return ok(clip=item.GetName(), state=item.GetVoiceIsolationState())
    if track_index is None:
        raise ValueError("Pass track_index, or track_index and clip_index.")
    return ok(track_index=track_index, state=current_timeline().GetVoiceIsolationState(track_index))


@guard
def audio_voice_isolation_set(
    enabled: bool,
    amount: int = 100,
    track_index: int | None = None,
    clip_index: int | None = None,
) -> dict:
    """Set Studio voice isolation. This needs DaVinci Resolve Studio. amount is 0 to 100.

    On the Free edition, use ai_isolate_vocals instead. That runs Demucs on your computer.
    """
    state = {"isEnabled": enabled, "amount": amount}
    if clip_index is not None:
        item = find_clip("audio", track_index or 1, clip_index)
        result = item.SetVoiceIsolationState(state)
        if not result:
            return {
                "ok": False,
                "error": "Resolve did not enable voice isolation. That API needs Studio. Use ai_isolate_vocals on the Free edition.",
                "studio_required": True,
            }
        return ok(clip=item.GetName(), state=state)
    if track_index is None:
        raise ValueError("Pass track_index, or track_index and clip_index.")
    result = current_timeline().SetVoiceIsolationState(track_index, state)
    if not result:
        return {
            "ok": False,
            "error": "Resolve did not enable voice isolation. That API needs Studio. Use ai_isolate_vocals on the Free edition.",
            "studio_required": True,
        }
    return ok(track_index=track_index, state=state)


@guard
def audio_subtitles_from_speech(language: str | None = None, chars_per_line: int | None = None) -> dict:
    """Create subtitles from timeline audio with Resolve's own transcription. This needs Studio.

    On the Free edition, use ai_transcribe on the source audio file.
    """
    resolve = get_resolve()
    settings = {}
    if language:
        settings[resolve.SUBTITLE_LANGUAGE] = language
    if chars_per_line is not None:
        settings[resolve.SUBTITLE_CHARS_PER_LINE] = chars_per_line
    result = current_timeline().CreateSubtitlesFromAudio(settings)
    if not result:
        return {
            "ok": False,
            "error": "Resolve did not create subtitles. Built-in transcription needs Studio. Use ai_transcribe on the Free edition.",
            "studio_required": True,
        }
    return ok(created=True)


TOOLS = [
    audio_fairlight_presets,
    audio_fairlight_apply,
    audio_insert_at_playhead,
    audio_voice_isolation_get,
    audio_voice_isolation_set,
    audio_subtitles_from_speech,
]
