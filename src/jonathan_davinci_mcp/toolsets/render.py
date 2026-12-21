"""Render and export tools."""

from __future__ import annotations

from typing import Any

from jonathan_davinci_mcp.lookup import current_project, require_ok
from jonathan_davinci_mcp.results import guard, ok


@guard
def render_formats_list() -> dict:
    """List render formats and their file extensions."""
    return ok(formats=current_project().GetRenderFormats())


@guard
def render_codecs_list(render_format: str) -> dict:
    """List codecs available for a render format."""
    return ok(format=render_format, codecs=current_project().GetRenderCodecs(render_format))


@guard
def render_format_set(render_format: str, codec: str) -> dict:
    """Set the current render format and codec, for example mp4 and H264."""
    require_ok(
        current_project().SetCurrentRenderFormatAndCodec(render_format, codec),
        f"set render format {render_format} / {codec}",
    )
    return ok(format=render_format, codec=codec)


@guard
def render_format_get() -> dict:
    """Return the current render format and codec."""
    return ok(current=current_project().GetCurrentRenderFormatAndCodec())


@guard
def render_settings_set(settings: dict[str, Any]) -> dict:
    """Set render settings such as TargetDir, CustomName, SelectAllFrames, FormatWidth, and FormatHeight."""
    require_ok(current_project().SetRenderSettings(settings), "set render settings")
    return ok(settings=settings)


@guard
def render_job_add() -> dict:
    """Add the current render settings to the render queue."""
    job_id = current_project().AddRenderJob()
    require_ok(job_id, "add a render job")
    return ok(job_id=job_id)


@guard
def render_jobs_list() -> dict:
    """List render jobs in the queue."""
    return ok(jobs=current_project().GetRenderJobList())


@guard
def render_job_delete(job_id: str) -> dict:
    """Delete one render job by id."""
    require_ok(current_project().DeleteRenderJob(job_id), f"delete render job {job_id}")
    return ok(deleted=job_id)


@guard
def render_jobs_clear() -> dict:
    """Delete every render job in the queue."""
    require_ok(current_project().DeleteAllRenderJobs(), "clear the render queue")
    return ok(cleared=True)


@guard
def render_start(job_ids: list[str] | None = None, interactive: bool = False) -> dict:
    """Start rendering. Pass job ids, or omit them to render the whole queue."""
    project = current_project()
    if job_ids:
        require_ok(project.StartRendering(job_ids, interactive), "start rendering")
    else:
        require_ok(project.StartRendering(interactive), "start rendering")
    return ok(started=True, job_ids=job_ids)


@guard
def render_stop() -> dict:
    """Stop the current render."""
    current_project().StopRendering()
    return ok(stopped=True)


@guard
def render_status(job_id: str | None = None) -> dict:
    """Report whether a render is running, and optionally one job's status."""
    project = current_project()
    payload = {"rendering": bool(project.IsRenderingInProgress())}
    if job_id:
        payload["job"] = project.GetRenderJobStatus(job_id)
    return ok(**payload)


@guard
def render_quick_presets() -> dict:
    """List Quick Export preset names."""
    return ok(presets=list(current_project().GetQuickExportRenderPresets() or []))


@guard
def render_quick_export(
    preset_name: str,
    target_dir: str,
    custom_name: str | None = None,
    video_quality: str | int | None = None,
) -> dict:
    """Run Quick Export on the current timeline."""
    params: dict[str, Any] = {"TargetDir": target_dir}
    if custom_name:
        params["CustomName"] = custom_name
    if video_quality is not None:
        params["VideoQuality"] = video_quality
    result = current_project().RenderWithQuickExport(preset_name, params)
    require_ok(result, f"quick export with {preset_name}")
    return ok(result=result)


@guard
def render_preset_list() -> dict:
    """List saved render presets."""
    return ok(presets=current_project().GetRenderPresetList())


@guard
def render_preset_load(name: str) -> dict:
    """Load a saved render preset."""
    require_ok(current_project().LoadRenderPreset(name), f"load render preset {name!r}")
    return ok(preset=name)


@guard
def render_mode_set(mode: str) -> dict:
    """Set render mode to single or individual. single renders one clip, individual renders clips separately."""
    key = mode.strip().lower()
    if key not in {"single", "individual"}:
        raise ValueError("mode must be single or individual.")
    value = 1 if key == "single" else 0
    require_ok(current_project().SetCurrentRenderMode(value), f"set render mode {key}")
    return ok(mode=key)


TOOLS = [
    render_formats_list,
    render_codecs_list,
    render_format_set,
    render_format_get,
    render_settings_set,
    render_job_add,
    render_jobs_list,
    render_job_delete,
    render_jobs_clear,
    render_start,
    render_stop,
    render_status,
    render_quick_presets,
    render_quick_export,
    render_preset_list,
    render_preset_load,
    render_mode_set,
]
