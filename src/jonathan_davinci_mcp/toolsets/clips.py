"""Timeline clip property tools."""

from __future__ import annotations

from typing import Any

from jonathan_davinci_mcp.lookup import describe_clip, find_clip, find_timeline, require_ok, track_items
from jonathan_davinci_mcp.results import guard, ok

COMPOSITE_MODES = {
    "normal": 0,
    "add": 1,
    "subtract": 2,
    "difference": 3,
    "multiply": 4,
    "screen": 5,
    "overlay": 6,
    "hardlight": 7,
    "softlight": 8,
    "darken": 9,
    "lighten": 10,
    "color_dodge": 11,
    "color_burn": 12,
    "exclusion": 13,
    "hue": 14,
    "saturate": 15,
    "colorize": 16,
    "luma_mask": 17,
    "divide": 18,
    "linear_dodge": 19,
    "linear_burn": 20,
    "linear_light": 21,
    "vivid_light": 22,
    "pin_light": 23,
    "hard_mix": 24,
    "lighter_color": 25,
    "darker_color": 26,
    "foreground": 27,
    "alpha": 28,
    "inverted_alpha": 29,
    "lum": 30,
    "inverted_lum": 31,
}

SCALING = {"project": 0, "crop": 1, "fit": 2, "fill": 3, "stretch": 4}
RETIME = {"project": 0, "nearest": 1, "frame_blend": 2, "optical_flow": 3}


def _clip(
    track_type: str,
    track_index: int,
    clip_index: int,
    clip_name: str | None,
    timeline_name: str | None,
) -> Any:
    return find_clip(track_type, track_index, clip_index, clip_name, timeline_name)


def _set_props(item: Any, values: dict[str, Any]) -> dict[str, Any]:
    applied = {}
    for key, value in values.items():
        if value is None:
            continue
        require_ok(item.SetProperty(key, value), f"set {key}")
        applied[key] = value
    if not applied:
        raise ValueError("No clip properties were provided.")
    return applied


@guard
def clip_list(track_type: str = "video", track_index: int = 1, timeline_name: str | None = None) -> dict:
    """List clips on one timeline track. Clip indexes are 1-based."""
    items = track_items(track_type, track_index, timeline_name)
    return ok(
        track_type=track_type,
        track_index=track_index,
        clips=[describe_clip(item, index) for index, item in enumerate(items, start=1)],
    )


@guard
def clip_properties_get(
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    property_name: str | None = None,
    track_type: str = "video",
    timeline_name: str | None = None,
) -> dict:
    """Read one clip property, or every property the scripting API exposes."""
    item = _clip(track_type, track_index, clip_index, clip_name, timeline_name)
    if property_name:
        return ok(name=item.GetName(), property=property_name, value=item.GetProperty(property_name))
    return ok(name=item.GetName(), properties=item.GetProperty())


@guard
def clip_property_set(
    property_name: str,
    value: float | int | bool | str,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    track_type: str = "video",
    timeline_name: str | None = None,
) -> dict:
    """Set one documented clip property, such as Opacity, ZoomX, or Pan."""
    item = _clip(track_type, track_index, clip_index, clip_name, timeline_name)
    require_ok(item.SetProperty(property_name, value), f"set {property_name}")
    return ok(name=item.GetName(), property=property_name, value=value)


@guard
def clip_transform_set(
    zoom: float | None = None,
    zoom_x: float | None = None,
    zoom_y: float | None = None,
    pan: float | None = None,
    tilt: float | None = None,
    rotation: float | None = None,
    anchor_x: float | None = None,
    anchor_y: float | None = None,
    pitch: float | None = None,
    yaw: float | None = None,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Set zoom, pan, tilt, rotation, anchor, pitch, or yaw on a video clip.

    zoom sets ZoomX and ZoomY together and turns ZoomGang on. Values are static.
    The scripting API does not write keyframe animation.
    """
    item = _clip("video", track_index, clip_index, clip_name, timeline_name)
    values: dict[str, Any] = {
        "Pan": pan,
        "Tilt": tilt,
        "RotationAngle": rotation,
        "AnchorPointX": anchor_x,
        "AnchorPointY": anchor_y,
        "Pitch": pitch,
        "Yaw": yaw,
    }
    if zoom is not None:
        values["ZoomGang"] = True
        values["ZoomX"] = zoom
        values["ZoomY"] = zoom
    if zoom_x is not None:
        values["ZoomX"] = zoom_x
    if zoom_y is not None:
        values["ZoomY"] = zoom_y
    return ok(name=item.GetName(), applied=_set_props(item, values))


@guard
def clip_crop_set(
    left: float | None = None,
    right: float | None = None,
    top: float | None = None,
    bottom: float | None = None,
    softness: float | None = None,
    retain_position: bool | None = None,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Crop a video clip. Softness and retain-image-position are optional."""
    item = _clip("video", track_index, clip_index, clip_name, timeline_name)
    values = {
        "CropLeft": left,
        "CropRight": right,
        "CropTop": top,
        "CropBottom": bottom,
        "CropSoftness": softness,
        "CropRetain": retain_position,
    }
    return ok(name=item.GetName(), applied=_set_props(item, values))


@guard
def clip_composite_set(
    opacity: float | None = None,
    composite_mode: str | None = None,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Set clip opacity from 0 to 100, and optionally a composite mode name such as normal, multiply, or screen."""
    item = _clip("video", track_index, clip_index, clip_name, timeline_name)
    values: dict[str, Any] = {"Opacity": opacity}
    if composite_mode is not None:
        key = composite_mode.strip().lower().replace(" ", "_")
        if key not in COMPOSITE_MODES:
            raise ValueError(f"Unknown composite mode {composite_mode!r}.")
        values["CompositeMode"] = COMPOSITE_MODES[key]
    return ok(name=item.GetName(), applied=_set_props(item, values))


@guard
def clip_flip_set(
    flip_x: bool | None = None,
    flip_y: bool | None = None,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Flip a video clip horizontally, vertically, or both."""
    item = _clip("video", track_index, clip_index, clip_name, timeline_name)
    return ok(name=item.GetName(), applied=_set_props(item, {"FlipX": flip_x, "FlipY": flip_y}))


@guard
def clip_enabled_set(
    enabled: bool,
    track_type: str = "video",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Enable or disable a timeline clip."""
    item = _clip(track_type, track_index, clip_index, clip_name, timeline_name)
    require_ok(item.SetClipEnabled(enabled), "set clip enabled state")
    return ok(name=item.GetName(), enabled=enabled)


@guard
def clip_color_set(
    color: str | None = None,
    clear: bool = False,
    track_type: str = "video",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Set or clear a timeline clip color, such as Orange, Yellow, or Teal."""
    item = _clip(track_type, track_index, clip_index, clip_name, timeline_name)
    if clear:
        require_ok(item.ClearClipColor(), "clear clip color")
        return ok(name=item.GetName(), color=None)
    if not color:
        raise ValueError("Pass a color name, or clear=true.")
    require_ok(item.SetClipColor(color), f"set clip color {color}")
    return ok(name=item.GetName(), color=color)


@guard
def clip_rename(
    name: str,
    track_type: str = "video",
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Rename a timeline clip."""
    item = _clip(track_type, track_index, clip_index, clip_name, timeline_name)
    require_ok(item.SetName(name), f"rename clip to {name!r}")
    return ok(name=name)


@guard
def clip_link_set(
    clip_indexes: list[int],
    linked: bool,
    track_type: str = "video",
    track_index: int = 1,
    timeline_name: str | None = None,
) -> dict:
    """Link or unlink timeline clips on one track."""
    timeline = find_timeline(timeline_name)
    items = track_items(track_type, track_index, timeline.GetName())
    chosen = []
    for clip_index in clip_indexes:
        if clip_index < 1 or clip_index > len(items):
            raise ValueError(f"Clip index {clip_index} is out of range.")
        chosen.append(items[clip_index - 1])
    require_ok(timeline.SetClipsLinked(chosen, linked), "change clip linking")
    return ok(clip_indexes=clip_indexes, linked=linked)


@guard
def clip_scaling_set(
    scaling: str,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Set clip scaling: project, crop, fit, fill, or stretch."""
    key = scaling.strip().lower()
    if key not in SCALING:
        raise ValueError("scaling must be project, crop, fit, fill, or stretch.")
    item = _clip("video", track_index, clip_index, clip_name, timeline_name)
    require_ok(item.SetProperty("Scaling", SCALING[key]), "set scaling")
    return ok(name=item.GetName(), scaling=key)


@guard
def clip_retime_set(
    process: str,
    track_index: int = 1,
    clip_index: int = 1,
    clip_name: str | None = None,
    timeline_name: str | None = None,
) -> dict:
    """Set retime process: project, nearest, frame_blend, or optical_flow."""
    key = process.strip().lower()
    if key not in RETIME:
        raise ValueError("process must be project, nearest, frame_blend, or optical_flow.")
    item = _clip("video", track_index, clip_index, clip_name, timeline_name)
    require_ok(item.SetProperty("RetimeProcess", RETIME[key]), "set retime process")
    return ok(name=item.GetName(), process=key)


TOOLS = [
    clip_list,
    clip_properties_get,
    clip_property_set,
    clip_transform_set,
    clip_crop_set,
    clip_composite_set,
    clip_flip_set,
    clip_enabled_set,
    clip_color_set,
    clip_rename,
    clip_link_set,
    clip_scaling_set,
    clip_retime_set,
]
