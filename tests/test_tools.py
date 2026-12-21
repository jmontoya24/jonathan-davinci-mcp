from jonathan_davinci_mcp.registry import all_tools, grouped_names, tool_map
from jonathan_davinci_mcp.toolsets import clips, color, markers, media, project, render, timeline, tracks
from jonathan_davinci_mcp import local_ai


def test_every_tool_has_a_docstring():
    missing = [tool.__name__ for tool in all_tools() if not (tool.__doc__ or "").strip()]
    assert missing == []


def test_tool_names_are_unique():
    names = [tool.__name__ for tool in all_tools()]
    assert len(names) == len(set(names))
    assert len(names) >= 120


def test_groups_cover_requested_areas():
    groups = grouped_names()
    for area in (
        "Timelines",
        "Clips",
        "Markers and flags",
        "Media pool",
        "Color",
        "Fusion",
        "Render",
        "Titles and generators",
        "Audio",
        "Gallery",
        "Tracks",
        "Projects",
        "Local AI",
    ):
        assert groups[area]


def test_project_and_timeline_flow(resolve):
    listed = project.project_list()
    assert listed["ok"] is True
    assert "Demo" in listed["projects"]

    created = timeline.timeline_create("Assembly")
    assert created["ok"] is True
    assert created["name"] == "Assembly"

    renamed = timeline.timeline_rename("Assembly Cut")
    assert renamed["ok"] is True

    duplicated = timeline.timeline_duplicate("Assembly Copy")
    assert duplicated["name"] == "Assembly Copy"

    switched = timeline.timeline_switch("Main")
    assert switched["ok"] is True

    info = timeline.timeline_info()
    assert info["name"] == "Main"
    assert info["tracks"]["video"][0]["clips"] == 1


def test_append_place_and_ripple_delete(resolve):
    media.media_import(["/media/broll.mov"])
    appended = timeline.timeline_append_clips(["broll.mov"])
    assert appended["ok"] is True
    assert appended["added"][0]["name"] == "broll.mov"

    placed = timeline.timeline_place_clips(["intro.mov"], record_frame=96, track_index=1)
    assert placed["ok"] is True

    clips_before = clips.clip_list()
    count = len(clips_before["clips"])
    deleted = timeline.timeline_ripple_delete([count])
    assert deleted["ok"] is True
    assert deleted["ripple"] is True
    assert resolve.manager.current.current_timeline.last_ripple is True


def test_clip_properties(resolve):
    transformed = clips.clip_transform_set(zoom=1.2, pan=0.1, tilt=-0.05, rotation=3)
    assert transformed["ok"] is True
    props = clips.clip_properties_get()
    assert props["properties"]["ZoomX"] == 1.2
    assert props["properties"]["Pan"] == 0.1

    cropped = clips.clip_crop_set(left=10, right=12, top=4, bottom=6)
    assert cropped["ok"] is True
    composite = clips.clip_composite_set(opacity=70, composite_mode="multiply")
    assert composite["ok"] is True
    flipped = clips.clip_flip_set(flip_x=True)
    assert flipped["ok"] is True
    disabled = clips.clip_enabled_set(False)
    assert disabled["enabled"] is False
    colored = clips.clip_color_set("Orange")
    assert colored["color"] == "Orange"
    scaled = clips.clip_scaling_set("fit")
    assert scaled["ok"] is True


def test_markers_and_flags(resolve):
    added = markers.marker_timeline_add(24, "Green", "intro ends", "cut here")
    assert added["ok"] is True
    listed = markers.marker_timeline_list()
    assert "24.0" in listed["markers"] or 24.0 in listed["markers"] or "24" in listed["markers"]

    clip_marker = markers.marker_clip_add(5, "Blue", "beat")
    assert clip_marker["ok"] is True
    flag = markers.flag_add("Red")
    assert "Red" in flag["flags"]
    cleared = markers.flag_clear("All")
    assert cleared["flags"] == []


def test_media_pool(resolve):
    imported = media.media_import(["/media/voice.wav", "/media/wide.mov"])
    assert imported["ok"] is True
    synced = media.media_audio_sync(["intro.mov", "voice.wav"], mode="waveform")
    assert synced["ok"] is True, synced
    folder = media.media_folder_create("Selects")
    assert folder["ok"] is True
    moved = media.media_clips_move(["voice.wav"], "Selects")
    assert moved["ok"] is True
    listed = media.media_folder_list("Selects")
    assert listed["clips"][0]["name"] == "voice.wav"
    meta = media.media_metadata_set("wide.mov", {"Description": "wide shot"})
    assert meta["ok"] is True
    read = media.media_metadata_get("wide.mov", "Description")
    assert read["value"] == "wide shot"
    relinked = media.media_relink(["wide.mov"], "/new/media")
    assert relinked["ok"] is True


def test_color_versions_and_groups(resolve):
    lut = color.color_lut_set("/luts/show.cube", node_index=1)
    assert lut["ok"] is True
    assert color.color_lut_get()["lut"] == "/luts/show.cube"
    cdl = color.color_cdl_set(slope="1.1 1.0 0.9", saturation="1.05")
    assert cdl["ok"] is True
    version = color.color_version_add("Warm")
    assert version["ok"] is True
    loaded = color.color_version_load("Warm")
    assert loaded["ok"] is True
    group = color.color_group_create("Interview")
    assert group["ok"] is True
    assigned = color.color_group_assign("Interview")
    assert assigned["ok"] is True
    reset = color.color_grade_reset()
    assert reset["ok"] is True


def test_render_queue(resolve):
    formats = render.render_formats_list()
    assert "mp4" in formats["formats"]
    chosen = render.render_format_set("mp4", "H264")
    assert chosen["ok"] is True
    settings = render.render_settings_set({"TargetDir": "/tmp/out", "CustomName": "cut"})
    assert settings["ok"] is True
    job = render.render_job_add()
    assert job["job_id"] == "job-1"
    started = render.render_start([job["job_id"]])
    assert started["ok"] is True
    status = render.render_status(job["job_id"])
    assert status["rendering"] is True
    stopped = render.render_stop()
    assert stopped["ok"] is True
    exported = timeline.timeline_export("/tmp/main.fcpxml", "fcpxml")
    assert exported["ok"] is True


def test_tracks(resolve):
    added = tracks.track_add("video")
    assert added["count"] == 2
    renamed = tracks.track_rename("video", 2, "B-roll")
    assert renamed["name"] == "B-roll"
    locked = tracks.track_lock_set("video", 2, True)
    assert locked["locked"] is True
    disabled = tracks.track_enable_set("video", 2, False)
    assert disabled["enabled"] is False


def test_local_ai_status_does_not_need_models():
    status = local_ai.ai_runtime_status()
    assert status["ok"] is True
    assert "faster_whisper" in status
    missing = local_ai.ai_transcribe("/no/such/file.wav")
    assert missing["ok"] is False


def test_unknown_clip_returns_error(resolve):
    result = clips.clip_properties_get(clip_index=9)
    assert result["ok"] is False
    assert "out of range" in result["error"]


def test_tool_map_matches_registry():
    assert set(tool_map()) == {tool.__name__ for tool in all_tools()}
