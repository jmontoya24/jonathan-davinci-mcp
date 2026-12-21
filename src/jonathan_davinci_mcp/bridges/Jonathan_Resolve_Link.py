# Jonathan Resolve Link
# Copyright (c) 2026 Jonathan Montoya
# SPDX-License-Identifier: MIT
#
# Run this from DaVinci Resolve: Workspace > Scripts > Jonathan_Resolve_Link
# It opens a localhost-only link so Jonathan Montoya's MCP server can reach Resolve.
# Leave the script running while you use the assistant. Create the stop file
# ~/.jonathan-davinci-mcp/stop to shut the link down.
#
# This file uses only the Python standard library and Resolve's scripting API.

from __future__ import annotations

import json
import os
import queue
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "127.0.0.1"
ALLOWED_METHODS = {
    "AddMarker", "AddFlag", "AddColorGroup", "AddFusionComp", "AddItemListToMediaPool",
    "AddRenderJob", "AddSubFolder", "AddTake", "AddTrack", "AddVersion", "AppendToTimeline",
    "ApplyFairlightPresetToCurrentTimeline", "ApplyGradeFromDRX", "ArchiveProject",
    "AssignToColorGroup", "AutoSyncAudio", "ClearClipColor", "ClearFlags", "ClearMarkInOut", "CloseProject",
    "CopyGrades", "CreateEmptyTimeline", "CreateFusionClip", "CreateGalleryPowerGradeAlbum",
    "CreateGalleryStillAlbum", "CreateMagicMask", "CreateProject", "CreateSubtitlesFromAudio",
    "CreateTimelineFromClips", "DeleteAllRenderJobs", "DeleteClips", "DeleteColorGroup",
    "DeleteFolder", "DeleteFolders", "DeleteFusionCompByName", "DeleteMarkerAtFrame",
    "DeleteMarkersByColor", "DeleteProject", "DeleteRenderJob", "DeleteStills",
    "DeleteTakeByIndex", "DeleteTimelines", "DeleteTrack", "DeleteVersionByName",
    "DetectSceneCuts", "DuplicateTimeline", "Export", "ExportCurrentFrameAsStill",
    "ExportFusionComp", "ExportLUT", "ExportMetadata", "ExportProject", "ExportStills",
    "FinalizeTake", "Fusion", "GetAlbumName", "GetClipColor", "GetClipEnabled", "GetClipList",
    "GetClipProperty", "GetColorGroup", "GetColorGroupsList", "GetCurrentClipThumbnailImage",
    "GetCurrentDatabase", "GetCurrentFolder", "GetCurrentPage", "GetCurrentProject",
    "GetCurrentRenderFormatAndCodec", "GetCurrentRenderMode", "GetCurrentStillAlbum",
    "GetCurrentTimecode", "GetCurrentTimeline", "GetCurrentVersion", "GetCurrentVideoItem",
    "GetDatabaseList", "GetDuration", "GetEnd", "GetEndFrame", "GetFairlightPresets", "GetFileList",
    "GetFlagList", "GetFolderListInCurrentFolder", "GetFusionCompByIndex", "GetFusionCompByName",
    "GetFusionCompCount", "GetFusionCompNameList", "GetGallery", "GetGalleryPowerGradeAlbums",
    "GetGalleryStillAlbums", "GetIsTrackEnabled", "GetIsTrackLocked", "GetItemListInTrack",
    "GetLabel", "GetLUT", "GetMarkInOut", "GetMarkerByCustomData", "GetMarkers", "GetMediaId",
    "GetMediaPool", "GetMediaPoolItem", "GetMediaStorage", "GetMetadata", "GetMountedVolumeList", "GetName",
    "GetNodeGraph", "GetNodeLabel", "GetNumNodes", "GetProductName",
    "GetProjectListInCurrentFolder", "GetProjectManager", "GetProperty",
    "GetQuickExportRenderPresets", "GetRenderCodecs", "GetRenderFormats", "GetRenderJobList",
    "GetRenderJobStatus", "GetRenderPresetList", "GetRootFolder", "GetSelectedClips",
    "GetSetting", "GetStart", "GetStartFrame", "GetStartTimecode", "GetStills",
    "GetSubFolderList", "GetTakeByIndex", "GetTakesCount", "GetTimelineByIndex",
    "GetTimelineCount", "GetToolsInNode", "GetTrackCount", "GetTrackName", "GetTrackSubType",
    "GetTrackTypeAndIndex", "GetUniqueId", "GetVersion", "GetVersionNameList",
    "GetVersionString", "GetVoiceIsolationState", "GotoParentFolder", "GotoRootFolder",
    "GrabAllStills", "GrabStill", "ImportFusionComp", "ImportMedia", "ImportProject",
    "ImportStills", "ImportTimelineFromFile", "InsertAudioToCurrentTrackAtPlayhead",
    "InsertFusionCompositionIntoTimeline", "InsertFusionGeneratorIntoTimeline",
    "InsertFusionTitleIntoTimeline", "InsertGeneratorIntoTimeline", "InsertOFXGeneratorIntoTimeline",
    "InsertTitleIntoTimeline", "IsRenderingInProgress", "LoadFusionCompByName", "LoadProject",
    "LoadRenderPreset", "LoadVersionByName", "MoveClips", "MoveFolders", "OpenFolder",
    "OpenPage", "RefreshLUTList", "RelinkClips", "RemoveFromColorGroup", "RenameFusionCompByName",
    "RenameVersionByName", "RenderWithQuickExport", "ReplaceClip", "ResetAllGrades",
    "RestoreProject", "SaveProject", "SelectTakeByIndex", "SetAlbumName", "SetCDL",
    "SetClipColor", "SetClipEnabled", "SetClipProperty", "SetClipsLinked", "SetCurrentDatabase",
    "SetCurrentFolder", "SetCurrentRenderFormatAndCodec", "SetCurrentRenderMode",
    "SetCurrentStillAlbum", "SetCurrentTimecode", "SetCurrentTimeline", "SetLabel", "SetLUT",
    "SetMarkInOut", "SetMetadata", "SetName", "SetNodeEnabled", "SetProperty",
    "SetRenderSettings", "SetSetting", "SetStartTimecode", "SetTrackEnable", "SetTrackLock",
    "SetTrackName", "SetVoiceIsolationState", "SmartReframe", "Stabilize", "StartRendering",
    "StopRendering", "UnlinkClips", "UpdateMarkerCustomData",
}
ALLOWED_CONSTANTS = {
    "EXPORT_AAF", "EXPORT_AAF_EXISTING", "EXPORT_AAF_NEW", "EXPORT_ALE", "EXPORT_ALE_CDL",
    "EXPORT_CDL", "EXPORT_DOLBY_VISION_VER_2_9", "EXPORT_DOLBY_VISION_VER_4_0",
    "EXPORT_DOLBY_VISION_VER_5_1", "EXPORT_DRT", "EXPORT_EDL", "EXPORT_FCPXML_1_10",
    "EXPORT_FCPXML_1_8", "EXPORT_FCPXML_1_9", "EXPORT_FCP_7_XML", "EXPORT_HDR_10_PROFILE_A",
    "EXPORT_HDR_10_PROFILE_B", "EXPORT_LUT_17PTCUBE", "EXPORT_LUT_33PTCUBE",
    "EXPORT_LUT_65PTCUBE", "EXPORT_LUT_PANASONICVLUT", "EXPORT_MISSING_CLIPS",     "EXPORT_NONE",
    "EXPORT_OTIO", "EXPORT_SDL", "EXPORT_TEXT_CSV", "EXPORT_TEXT_TAB",
    "AUDIO_SYNC_MODE", "AUDIO_SYNC_CHANNEL_NUMBER", "AUDIO_SYNC_RETAIN_EMBEDDED_AUDIO",
    "AUDIO_SYNC_RETAIN_VIDEO_METADATA", "AUDIO_SYNC_WAVEFORM", "AUDIO_SYNC_TIMECODE",
    "AUDIO_SYNC_CHANNEL_AUTOMATIC", "AUDIO_SYNC_CHANNEL_MIX",
    "SUBTITLE_LANGUAGE", "SUBTITLE_CAPTION_PRESET", "SUBTITLE_CHARS_PER_LINE",
    "SUBTITLE_LINE_BREAK", "SUBTITLE_GAP", "AUTO_CAPTION_AUTO", "AUTO_CAPTION_ENGLISH",
}


def state_dir() -> Path:
    override = os.environ.get("JDM_HOME")
    root = Path(override).expanduser() if override else Path.home()
    path = root / ".jonathan-davinci-mcp"
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_token() -> str:
    path = state_dir() / "link.token"
    if not path.exists():
        raise RuntimeError("Missing link token. Run jonathan-davinci-mcp install-bridge first.")
    token = path.read_text(encoding="utf-8").strip()
    if not token:
        raise RuntimeError("The link token file is empty.")
    return token


def obtain_resolve():
    injected = globals().get("resolve")
    if injected is not None:
        return injected
    try:
        import DaVinciResolveScript as dvr  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("This script must be run from inside DaVinci Resolve.") from exc
    found = dvr.scriptapp("Resolve")
    if found is None:
        raise RuntimeError("Resolve did not return a scripting object.")
    return found


class HandleTable:
    def __init__(self, resolve):
        self.objects = {"resolve": resolve}
        self.next_id = 1

    def store(self, obj):
        handle = "h%d" % self.next_id
        self.next_id += 1
        self.objects[handle] = obj
        return handle

    def get(self, handle):
        if handle not in self.objects:
            raise KeyError("Unknown Resolve handle: %s" % handle)
        return self.objects[handle]

    def encode(self, value):
        if value is None or isinstance(value, (str, int, float, bool)):
            return value
        if isinstance(value, (list, tuple)):
            return [self.encode(item) for item in value]
        if isinstance(value, dict):
            return {str(key): self.encode(item) for key, item in value.items()}
        return {"$handle": self.store(value), "$kind": type(value).__name__}

    def decode(self, value):
        if isinstance(value, dict) and "$handle" in value:
            return self.get(value["$handle"])
        if isinstance(value, list):
            return [self.decode(item) for item in value]
        if isinstance(value, dict):
            return {key: self.decode(item) for key, item in value.items()}
        return value


def dispatch(table: HandleTable, payload: dict):
    kind = payload.get("kind")
    if kind == "ping":
        resolve = table.get("resolve")
        info = {"ok": True, "mode": "http"}
        try:
            info["product"] = resolve.GetProductName()
            info["version"] = resolve.GetVersionString()
        except Exception:  # noqa: BLE001
            pass
        return info
    handle = payload.get("handle") or "resolve"
    target = table.get(handle)
    if kind == "attr":
        name = payload.get("name")
        if name not in ALLOWED_CONSTANTS:
            raise PermissionError("Constant is not allowed: %s" % name)
        return table.encode(getattr(target, name))
    if kind == "call":
        method = payload.get("method")
        if method not in ALLOWED_METHODS:
            raise PermissionError("Method is not allowed: %s" % method)
        args = table.decode(payload.get("args") or [])
        result = getattr(target, method)(*args)
        return table.encode(result)
    raise ValueError("Unknown request kind.")


def write_session(port: int) -> None:
    record = {
        "mode": "http",
        "port": port,
        "updated": time.time(),
        "pid": os.getpid(),
    }
    path = state_dir() / "session.json"
    tmp = state_dir() / "session.json.tmp"
    tmp.write_text(json.dumps(record), encoding="utf-8")
    tmp.replace(path)


def clear_session() -> None:
    path = state_dir() / "session.json"
    if path.exists():
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            record = {}
        if record.get("mode") == "http":
            path.unlink()


class LinkHandler(BaseHTTPRequestHandler):
    token = ""
    jobs: queue.Queue = queue.Queue()

    def log_message(self, format, *args):  # noqa: A003
        return

    def _send(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):  # noqa: N802
        if self.path != "/rpc":
            self._send(404, {"ok": False, "error": "Not found"})
            return
        auth = self.headers.get("Authorization", "")
        if auth != "Bearer " + self.token:
            self._send(401, {"ok": False, "error": "Bad link token"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:  # noqa: BLE001
            self._send(400, {"ok": False, "error": "Invalid JSON"})
            return
        done = threading.Event()
        box = {}
        self.jobs.put((payload, done, box))
        if not done.wait(60):
            self._send(504, {"ok": False, "error": "Resolve did not finish the request in time"})
            return
        self._send(200, box["response"])


def serve(resolve=None, port: int = 0, token: str | None = None, stop_when=None) -> None:
    resolve = resolve or obtain_resolve()
    token = token or read_token()
    table = HandleTable(resolve)
    jobs: queue.Queue = queue.Queue()
    LinkHandler.token = token
    LinkHandler.jobs = jobs
    server = ThreadingHTTPServer((HOST, port), LinkHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    bound_port = server.server_address[1]
    print("Jonathan Resolve Link is running on 127.0.0.1:%s" % bound_port)
    print("Leave this script running. Create %s to stop it." % (state_dir() / "stop"))
    try:
        while True:
            if stop_when and stop_when():
                break
            stop_file = state_dir() / "stop"
            if stop_file.exists():
                try:
                    stop_file.unlink()
                except OSError:
                    pass
                break
            write_session(bound_port)
            try:
                payload, done, box = jobs.get(timeout=0.25)
            except queue.Empty:
                continue
            try:
                result = dispatch(table, payload)
                if payload.get("kind") == "ping":
                    box["response"] = {"ok": True, "result": result}
                else:
                    box["response"] = {"ok": True, "result": result}
            except Exception as exc:  # noqa: BLE001
                box["response"] = {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}
            done.set()
    finally:
        server.shutdown()
        clear_session()


if __name__ == "__main__":
    try:
        serve()
    except Exception as exc:  # noqa: BLE001
        print("Jonathan Resolve Link could not start: %s" % exc)
        sys.exit(1)
