# Manual test checklist

Run this on the computer that has DaVinci Resolve. The automated tests in this repository mock the Resolve API. They cannot prove that a live Resolve session accepts each call.

## Setup

1. Install the package and run `jonathan-davinci-mcp install-bridge`.
2. Restart Resolve and open a project with at least one video clip in the media pool.
3. Connect the MCP client, or call tools from a short Python session.
4. If you are on the Free edition, start **Workspace > Scripts > Jonathan_Resolve_Link** and leave it running.
5. If you are on Studio, either enable Local external scripting or start the same link.

## Connection

- [ ] `resolve_status` returns the product name, version, project, and timeline.
- [ ] On Free, `resolve_status` reports the link mode (`http` on Free 18 through 21.0, `mailbox` on Free 21.1 or later).
- [ ] On Studio with Local external scripting, `resolve_status` reports `direct`.
- [ ] Quitting the link makes later edit tools fail with a clear message.

## Edit

- [ ] Create a timeline, rename it, duplicate it, and switch back to the original.
- [ ] Append a media pool clip, then place another clip at a later frame.
- [ ] Remove one clip and leave a gap. Ripple-delete another clip and confirm the gap closes.
- [ ] Set opacity, zoom, pan, crop, and flip on the first video clip. Confirm the Inspector matches.
- [ ] Disable the clip, then enable it again.
- [ ] Add a timeline marker and a clip flag. Delete both.
- [ ] Add a video track, rename it, lock it, and unlock it.

## Media, color, Fusion, audio

- [ ] Import a file, create a folder, move the clip, and read its file path.
- [ ] Relink a clip after moving the source file.
- [ ] Apply a LUT Resolve already knows about, then reset the grade.
- [ ] Add a Fusion composition to a clip and list compositions.
- [ ] Insert a Text+ title at the playhead.
- [ ] List Fairlight presets.

## Render and gallery

- [ ] List render formats, set MP4 and H.264, add a job, and confirm it appears in the queue.
- [ ] Start the render, check status, then stop it if you do not want the file.
- [ ] Export the timeline as FCPXML and open the file.
- [ ] On the Color page, grab a still and export it.

## Studio-only and local AI

- [ ] On Free, `audio_voice_isolation_set` and `audio_subtitles_from_speech` report that Studio is required.
- [ ] On Free, `studio_smart_reframe` and `studio_magic_mask` report that Studio is required.
- [ ] After `pip install "jonathan-davinci-mcp[ai]"`, `ai_runtime_status` shows the libraries.
- [ ] `ai_transcribe` writes a JSON file and an SRT file for a short WAV.
- [ ] `ai_remove_background` writes a PNG with transparency for a still image.
- [ ] `ai_isolate_vocals` writes `vocals.wav`. Read the Demucs weight license before using that stem in a published video.

## Stop

- [ ] Create `~/.jonathan-davinci-mcp/stop` and confirm the link exits.
- [ ] Start the link again and confirm `resolve_status` works.
