# Jonathan DaVinci MCP

Everything from my video on editing inside DaVinci Resolve with Claude: the setup, the prompts, my rules, and a free MCP server for people who cannot use Resolve's built-in one.

From Jonathan Montoya, Passive Income Lifestyles LLC.

## Which setup is yours

| You have | Use | Status |
| --- | --- | --- |
| DaVinci Resolve **Studio 21.1 or newer** and Claude Desktop | Resolve's own built-in MCP server. Nothing to install from this repo. | Tested on Studio 21.2.2, macOS, December 22 and 23, 2026. This is what the video uses. A new chat with only Resolve's tools ran all nine messages in [workflow/PROMPTS.md](workflow/PROMPTS.md) start to finish. |
| Resolve **Free**, or Studio older than 21.1 | The MCP server in this repo | Its unit tests pass. The Free 21.1+ link has not been tested on a live Free install. Treat it as an experiment. |

## Start here: the built-in setup (about 2 minutes)

1. Open DaVinci Resolve Studio. Choose **File > Setup AI Assistants...**. Resolve connects every AI assistant it finds on your computer. On my Mac it found Claude Desktop, Claude Code, and Codex.
2. Claude Desktop opens and asks to install the **DaVinci Resolve Studio** extension. Click Install.
3. Quit Claude Desktop completely and open it again.
4. Send the test prompt:

   ```
   What project and timelines are open in DaVinci Resolve right now? Don't change anything.
   ```

   The first time, Claude asks for permission to use the extension. Say yes.
5. To check it later, open Claude Desktop **Settings > Plugins** and look for DaVinci Resolve Studio under Desktop extensions. Older versions of Claude Desktop call this page **Settings > Extensions**. It should say Installed and Enabled.

If the answer names your real project, you are connected. If it is vague, three things fix almost every problem: Resolve is open, it is the Studio edition, and Claude was fully restarted after the install.

Resolve has to be open on the same computer as Claude. Nothing here is a cloud service.

## The workflow from the video

| File | What it is |
| --- | --- |
| [workflow/PROMPTS.md](workflow/PROMPTS.md) | The nine messages from the video (the test, the rules, five prompts, build and search), my real results and timings, three more to try, and how to prompt |
| [workflow/RULES.md](workflow/RULES.md) | The five rules I give Claude before every edit |
| [workflow/build_cut.py](workflow/build_cut.py) | An example of the script Claude writes for a cut. This one is from my first run (1:25 intro, 0:50 outro). The cut in the video came from a second run (1:29 intro) |

Start with one messy talking-head clip, 60 to 90 seconds, where you stopped and restarted a sentence. Run prompt 2. Compare the length before and after.

---

# The MCP server in this repo (Resolve Free, or Studio older than 21.1)

If the built-in setup above works for you, you can stop reading here.

This server lets an AI assistant such as Claude Desktop, Claude Code, or Cursor control DaVinci Resolve by ordinary requests: create a timeline, drop in clips, set opacity, add a marker, queue a render, and similar edit tasks. It talks to Resolve through Blackmagic's public scripting API.

## What you need

- DaVinci Resolve 18 or newer
- Python 3.11 or newer
- An MCP client

Resolve Studio can connect directly when external scripting is turned on. The Free edition cannot accept that outside connection, so this project includes a small link script that you start from Resolve's **Workspace > Scripts** menu.

## Install

### 1. Install the Python package

Download or copy this project folder, then install it from that folder.

Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install .
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

Optional local AI tools, still with no API keys:

```bash
pip install "jonathan-davinci-mcp[ai]"
```

`ai_extract_audio` also needs `ffmpeg` on your PATH.

### 2. Install the Resolve link

```bash
jonathan-davinci-mcp install-bridge
```

That copies two scripts into your user Scripts folder and creates a private token in `~/.jonathan-davinci-mcp`.

| System | Scripts folder |
| --- | --- |
| Windows | `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility` |
| macOS | `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility` |
| Linux | `~/.local/share/DaVinciResolve/Fusion/Scripts/Utility` |

Restart Resolve after the copy if it was already open. Resolve reads that folder when it starts.

### 3. Connect your MCP client

Use the Python from the virtual environment. Replace the paths with your own.

Cursor, in `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "jonathan-davinci": {
      "command": "/absolute/path/to/.venv/bin/python",
      "args": ["-m", "jonathan_davinci_mcp"]
    }
  }
}
```

On Windows the Python path looks like `C:\\Users\\you\\davinci\\.venv\\Scripts\\python.exe`.

Claude Desktop, in its MCP config file:

```json
{
  "mcpServers": {
    "jonathan-davinci": {
      "command": "/absolute/path/to/.venv/bin/python",
      "args": ["-m", "jonathan_davinci_mcp"]
    }
  }
}
```

Claude Code:

```bash
claude mcp add jonathan-davinci -- /absolute/path/to/.venv/bin/python -m jonathan_davinci_mcp
```

### 4. Start the link when you use the Free edition

1. Open DaVinci Resolve and open a project.
2. Choose **Workspace > Scripts > Jonathan_Resolve_Link**.
3. Leave that script running while you talk to the assistant.
4. To stop the link, create the file `~/.jonathan-davinci-mcp/stop`, or quit Resolve.

Studio users can skip the link if external scripting is set to Local:

**DaVinci Resolve > Preferences > System > General > External scripting > Local**

If direct scripting is unavailable, Studio can use the same link as the Free edition.

## Which link runs

| Resolve | How this server connects |
| --- | --- |
| Studio, any recent version | Direct scripting when Local external scripting is on. The in-app link also works. |
| Free 18 through 21.0 | Python link started from **Workspace > Scripts**. Resolve Free does not allow outside scripts to attach. |
| Free 21.1 and later | Lua link started from the same Scripts menu. Blackmagic moved Python scripting to Studio in 21.1, and the Free Lua runtime is sandboxed. The Lua link uses file exchange instead of a network socket. |

The Free 21.1 path depends on Resolve still allowing a Scripts-menu Lua file to read and write the mailbox with Fusion's file helpers. That behavior was checked against public reports, not against a live Resolve install in this build. If a later Resolve update closes that file access, the Free 21.1 link will stop working and Studio, or Free 21.0, will still be the supported options.

## Free and Studio

| Task | Studio | Free, with this project |
| --- | --- | --- |
| Timelines, clips, markers, tracks | Yes | Yes, through the link |
| Media pool, projects, render queue | Yes | Yes, through the link |
| Color, LUTs, CDL, versions, groups | Yes | Yes, through the link |
| Fusion compositions on a clip | Yes | Yes, through the link |
| Gallery stills | Yes | Yes, on the Color page |
| Fairlight presets and inserting audio | Yes | Yes, through the link |
| Resolve voice isolation | Yes | No. Use `ai_isolate_vocals`. |
| Resolve transcription and auto captions | Yes | No. Use `ai_transcribe`. |
| Magic Mask | Yes | No. Use `ai_remove_background` on a still image. |
| Smart Reframe | Yes | No local replacement |
| Stabilization | Yes, when Resolve allows the API call | Often unavailable. The tool reports the failure. |

Local AI tools run on the CPU. The first transcription, vocal, or background job downloads a model. Those models are not part of this repository.

## Example requests

- What project and timeline are open right now?
- Create a timeline called Assembly and append intro.mov and interview.mov.
- Set the first clip on video track 1 to 70 percent opacity.
- Zoom clip 1 to 120 percent and pan it slightly left.
- Add a green marker at frame 120 named Intro ends.
- Import these files into the media pool and move the selects into a folder named Picks.
- Apply this LUT to node 1 of the current clip.
- Insert a Text+ title at the playhead.
- Set up an MP4 H.264 render to this folder and start it.
- Export the current timeline as FCPXML.
- Transcribe `/path/to/interview.wav` with word timestamps.
- Isolate the vocals from `/path/to/song.wav`.
- Remove the background from `/path/to/portrait.png`.

Clip and track numbers start at 1.

## Tools

162 tools, grouped by area.

### Resolve (3)

`resolve_status`, `resolve_open_page`, `resolve_current_page`

### Projects (16)

`project_list`, `project_create`, `project_load`, `project_save`, `project_close`, `project_delete`, `project_rename`, `project_export`, `project_import`, `project_archive`, `project_restore`, `project_settings_get`, `project_setting_set`, `project_database_list`, `project_database_switch`, `project_folder_open`

### Timelines (19)

`timeline_list`, `timeline_create`, `timeline_create_from_clips`, `timeline_rename`, `timeline_duplicate`, `timeline_switch`, `timeline_delete`, `timeline_info`, `timeline_append_clips`, `timeline_place_clips`, `timeline_remove_clips`, `timeline_ripple_delete`, `timeline_playhead_get`, `timeline_playhead_set`, `timeline_export`, `timeline_detect_scene_cuts`, `timeline_marks_get`, `timeline_marks_set`, `timeline_marks_clear`

### Clips (13)

`clip_list`, `clip_properties_get`, `clip_property_set`, `clip_transform_set`, `clip_crop_set`, `clip_composite_set`, `clip_flip_set`, `clip_enabled_set`, `clip_color_set`, `clip_rename`, `clip_link_set`, `clip_scaling_set`, `clip_retime_set`

### Markers and flags (12)

`marker_timeline_add`, `marker_timeline_list`, `marker_timeline_delete`, `marker_clip_add`, `marker_clip_list`, `marker_clip_delete`, `flag_add`, `flag_list`, `flag_clear`, `marker_media_add`, `marker_media_list`, `marker_media_delete`

### Media pool (18)

`media_import`, `media_folder_list`, `media_folder_create`, `media_folder_open`, `media_clips_move`, `media_clips_delete`, `media_folder_delete`, `media_relink`, `media_unlink`, `media_audio_sync`, `media_metadata_export`, `media_metadata_get`, `media_metadata_set`, `media_clip_properties_get`, `media_storage_list`, `media_clip_rename`, `media_replace`, `media_selected_list`

### Color (18)

`color_lut_set`, `color_lut_get`, `color_cdl_set`, `color_grade_copy`, `color_grade_reset`, `color_version_add`, `color_version_list`, `color_version_load`, `color_version_delete`, `color_version_rename`, `color_group_list`, `color_group_create`, `color_group_assign`, `color_group_remove`, `color_drx_apply`, `color_lut_export`, `color_lut_refresh`, `color_nodes_list`

### Fusion (7)

`fusion_comp_list`, `fusion_comp_add`, `fusion_comp_import`, `fusion_comp_export`, `fusion_comp_delete`, `fusion_comp_load`, `fusion_comp_rename`

### Render (17)

`render_formats_list`, `render_codecs_list`, `render_format_set`, `render_format_get`, `render_settings_set`, `render_job_add`, `render_jobs_list`, `render_job_delete`, `render_jobs_clear`, `render_start`, `render_stop`, `render_status`, `render_quick_presets`, `render_quick_export`, `render_preset_list`, `render_preset_load`, `render_mode_set`

### Titles and generators (6)

`title_insert`, `title_fusion_insert`, `generator_insert`, `generator_fusion_insert`, `fusion_composition_insert`, `generator_ofx_insert`

### Audio (6)

`audio_fairlight_presets`, `audio_fairlight_apply`, `audio_insert_at_playhead`, `audio_voice_isolation_get`, `audio_voice_isolation_set`, `audio_subtitles_from_speech`

### Gallery (12)

`gallery_albums_list`, `gallery_album_create`, `gallery_album_select`, `gallery_album_rename`, `gallery_still_grab`, `gallery_stills_grab_all`, `gallery_stills_list`, `gallery_stills_export`, `gallery_stills_import`, `gallery_still_label`, `gallery_still_delete`, `gallery_frame_export`

### Tracks (6)

`track_list`, `track_add`, `track_delete`, `track_rename`, `track_lock_set`, `track_enable_set`

### Studio features (3)

`studio_smart_reframe`, `studio_stabilize`, `studio_magic_mask`

### Local AI (6)

`ai_runtime_status`, `ai_transcribe`, `ai_transcribe_clip`, `ai_isolate_vocals`, `ai_remove_background`, `ai_extract_audio`

## Limitations

- The scripting API sets static clip values. It does not write keyframe animation.
- `timeline_place_clips` puts a clip at a record frame. The public API does not ripple later clips to make room.
- The public timeline API does not expose the current clip selection. Use `clip_list`.
- Fusion tools can add, import, export, rename, load, and delete compositions. They do not edit text or node controls inside a composition.
- Transitions still have to be added from the Effects Library.
- Gallery still grabs need the Color page. The grab tools switch to that page first.
- Inserting audio at the playhead uses the Fairlight page's selected track.
- Background removal in this project handles still images. It does not process a whole video.
- Voice isolation with Demucs and transcription with faster-whisper run outside Resolve. Import the result yourself, or ask the assistant to import the file it just wrote.
- Some Studio calls also need an Extras download from Resolve's Extras Download Manager.

## Check the install

```bash
jonathan-davinci-mcp doctor
jonathan-davinci-mcp tools
```

A manual checklist for a computer with Resolve open is in [MANUAL_TEST.md](MANUAL_TEST.md).

## License

MIT. Copyright (c) 2026 Jonathan Montoya.

Third-party libraries and model weights have their own licenses. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
