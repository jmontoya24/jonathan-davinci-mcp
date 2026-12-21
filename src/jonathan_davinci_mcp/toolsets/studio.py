"""Studio analysis tools. These call Resolve directly and report when Studio is required."""

from __future__ import annotations

from jonathan_davinci_mcp.lookup import find_clip
from jonathan_davinci_mcp.results import guard, ok


def _studio_result(result, feature: str, clip_name: str) -> dict:
    if not result:
        return {
            "ok": False,
            "error": f"{feature} did not run. This needs DaVinci Resolve Studio, and the matching feature has to be available on this machine.",
            "studio_required": True,
            "clip": clip_name,
        }
    return ok(clip=clip_name, feature=feature)


@guard
def studio_smart_reframe(
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Run Smart Reframe on a clip. Studio only. There is no local replacement in this project."""
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    return _studio_result(item.SmartReframe(), "Smart Reframe", item.GetName())


@guard
def studio_stabilize(
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Stabilize a clip. The public API exposes Stabilize on timeline items. Studio is required when Resolve says so."""
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    return _studio_result(item.Stabilize(), "Stabilization", item.GetName())


@guard
def studio_magic_mask(
    mode: str = "BI",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Create a Magic Mask. mode is F, B, or BI. Studio only. For a local cutout, use ai_remove_background."""
    key = mode.strip().upper()
    if key not in {"F", "B", "BI"}:
        raise ValueError("mode must be F, B, or BI.")
    item = find_clip("video", track_index, clip_index, clip_name, timeline_name)
    return _studio_result(item.CreateMagicMask(key), "Magic Mask", item.GetName())


TOOLS = [studio_smart_reframe, studio_stabilize, studio_magic_mask]
