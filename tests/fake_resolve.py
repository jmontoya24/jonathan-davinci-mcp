"""A small stand-in for the Resolve scripting objects used by the tools."""

from __future__ import annotations

from typing import Any


class FakeGraph:
    def __init__(self) -> None:
        self.luts = {1: ""}
        self.labels = {1: "Node 1"}
        self.reset_called = False

    def GetNumNodes(self) -> int:
        return len(self.luts)

    def SetLUT(self, node_index: int, lut_path: str) -> bool:
        if node_index not in self.luts:
            return False
        self.luts[node_index] = lut_path
        return True

    def GetLUT(self, node_index: int) -> str:
        return self.luts.get(node_index, "")

    def GetNodeLabel(self, node_index: int) -> str:
        return self.labels.get(node_index, "")

    def GetToolsInNode(self, node_index: int) -> list[str]:
        return ["Corrector"] if node_index in self.luts else []

    def ResetAllGrades(self) -> bool:
        self.reset_called = True
        self.luts = {1: ""}
        return True

    def ApplyGradeFromDRX(self, path: str, grade_mode: int) -> bool:
        self.applied_drx = (path, grade_mode)
        return True


class FakeMediaItem:
    def __init__(self, name: str, path: str) -> None:
        self.name = name
        self.path = path
        self.media_id = f"media-{name}"
        self.metadata: dict[str, Any] = {"Description": ""}
        self.markers: dict[float, dict[str, Any]] = {}
        self.flags: list[str] = []

    def GetName(self) -> str:
        return self.name

    def SetName(self, name: str) -> bool:
        self.name = name
        return True

    def GetMediaId(self) -> str:
        return self.media_id

    def GetUniqueId(self) -> str:
        return self.media_id

    def GetMetadata(self, key: str | None = None):
        if key:
            return self.metadata.get(key)
        return dict(self.metadata)

    def SetMetadata(self, metadata: dict) -> bool:
        self.metadata.update(metadata)
        return True

    def GetClipProperty(self, key: str | None = None):
        props = {"File Path": self.path, "Clip Name": self.name, "Type": "Video"}
        if key:
            return props.get(key)
        return props

    def ReplaceClip(self, path: str) -> bool:
        self.path = path
        return True

    def AddMarker(self, frame, color, name, note, duration, custom="") -> bool:
        self.markers[float(frame)] = {
            "color": color,
            "name": name,
            "note": note,
            "duration": duration,
        }
        return True

    def GetMarkers(self) -> dict:
        return dict(self.markers)

    def DeleteMarkerAtFrame(self, frame) -> bool:
        return self.markers.pop(float(frame), None) is not None

    def DeleteMarkersByColor(self, color: str) -> bool:
        if color == "All":
            self.markers.clear()
            return True
        self.markers = {frame: info for frame, info in self.markers.items() if info["color"] != color}
        return True

    def AddFlag(self, color: str) -> bool:
        if color not in self.flags:
            self.flags.append(color)
        return True

    def GetFlagList(self) -> list[str]:
        return list(self.flags)

    def ClearFlags(self, color: str) -> bool:
        if color == "All":
            self.flags.clear()
        elif color in self.flags:
            self.flags.remove(color)
        return True


class FakeTimelineItem:
    def __init__(self, name: str, media: FakeMediaItem | None, start: int, end: int, track_type: str, track_index: int):
        self.name = name
        self.media = media
        self.start = start
        self.end = end
        self.track_type = track_type
        self.track_index = track_index
        self.enabled = True
        self.color = ""
        self.properties = {
            "Pan": 0.0,
            "Tilt": 0.0,
            "ZoomX": 1.0,
            "ZoomY": 1.0,
            "ZoomGang": True,
            "RotationAngle": 0.0,
            "Opacity": 100.0,
            "CropLeft": 0.0,
            "CropRight": 0.0,
            "CropTop": 0.0,
            "CropBottom": 0.0,
            "FlipX": False,
            "FlipY": False,
            "CompositeMode": 0,
            "Scaling": 0,
        }
        self.markers: dict[float, dict[str, Any]] = {}
        self.flags: list[str] = []
        self.comps = ["Composition 1"]
        self.versions = ["Version 1"]
        self.current_version = {"versionName": "Version 1", "versionType": 0}
        self.graph = FakeGraph()
        self.group = None
        self.cdl = None
        self.voice = {"isEnabled": False, "amount": 0}

    def GetName(self) -> str:
        return self.name

    def SetName(self, name: str) -> bool:
        self.name = name
        return True

    def GetStart(self) -> int:
        return self.start

    def GetEnd(self) -> int:
        return self.end

    def GetDuration(self) -> int:
        return self.end - self.start

    def GetClipEnabled(self) -> bool:
        return self.enabled

    def SetClipEnabled(self, enabled: bool) -> bool:
        self.enabled = enabled
        return True

    def GetTrackTypeAndIndex(self):
        return [self.track_type, self.track_index]

    def GetProperty(self, key: str | None = None):
        if key:
            return self.properties.get(key)
        return dict(self.properties)

    def SetProperty(self, key: str, value) -> bool:
        self.properties[key] = value
        return True

    def SetClipColor(self, color: str) -> bool:
        self.color = color
        return True

    def ClearClipColor(self) -> bool:
        self.color = ""
        return True

    def GetClipColor(self) -> str:
        return self.color

    def AddMarker(self, frame, color, name, note, duration, custom="") -> bool:
        self.markers[float(frame)] = {"color": color, "name": name, "note": note, "duration": duration}
        return True

    def GetMarkers(self) -> dict:
        return dict(self.markers)

    def DeleteMarkerAtFrame(self, frame) -> bool:
        return self.markers.pop(float(frame), None) is not None

    def DeleteMarkersByColor(self, color: str) -> bool:
        self.markers.clear()
        return True

    def AddFlag(self, color: str) -> bool:
        if color not in self.flags:
            self.flags.append(color)
        return True

    def GetFlagList(self) -> list[str]:
        return list(self.flags)

    def ClearFlags(self, color: str) -> bool:
        if color == "All":
            self.flags.clear()
        elif color in self.flags:
            self.flags.remove(color)
        return True

    def GetFusionCompNameList(self) -> list[str]:
        return list(self.comps)

    def GetFusionCompCount(self) -> int:
        return len(self.comps)

    def AddFusionComp(self):
        self.comps.append(f"Composition {len(self.comps) + 1}")
        return self

    def ImportFusionComp(self, path: str):
        self.comps.append(path)
        return self

    def ExportFusionComp(self, path: str, comp_index: int) -> bool:
        return 1 <= comp_index <= len(self.comps)

    def DeleteFusionCompByName(self, name: str) -> bool:
        if name not in self.comps:
            return False
        self.comps.remove(name)
        return True

    def LoadFusionCompByName(self, name: str):
        return self if name in self.comps else None

    def RenameFusionCompByName(self, old: str, new: str) -> bool:
        if old not in self.comps:
            return False
        self.comps[self.comps.index(old)] = new
        return True

    def AddVersion(self, name: str, version_type: int) -> bool:
        self.versions.append(name)
        return True

    def GetVersionNameList(self, version_type: int) -> list[str]:
        return list(self.versions)

    def GetCurrentVersion(self) -> dict:
        return dict(self.current_version)

    def LoadVersionByName(self, name: str, version_type: int) -> bool:
        if name not in self.versions:
            return False
        self.current_version = {"versionName": name, "versionType": version_type}
        return True

    def DeleteVersionByName(self, name: str, version_type: int) -> bool:
        if name not in self.versions or name == "Version 1":
            return False
        self.versions.remove(name)
        return True

    def RenameVersionByName(self, old: str, new: str, version_type: int) -> bool:
        if old not in self.versions:
            return False
        self.versions[self.versions.index(old)] = new
        return True

    def GetNodeGraph(self, layer=None) -> FakeGraph:
        return self.graph

    def SetCDL(self, payload: dict) -> bool:
        self.cdl = payload
        return True

    def CopyGrades(self, targets: list) -> bool:
        for target in targets:
            target.graph.luts = dict(self.graph.luts)
        return True

    def AssignToColorGroup(self, group) -> bool:
        self.group = group
        return True

    def RemoveFromColorGroup(self) -> bool:
        self.group = None
        return True

    def GetColorGroup(self):
        return self.group

    def ExportLUT(self, export_type, path: str) -> bool:
        self.exported_lut = (export_type, path)
        return True

    def GetVoiceIsolationState(self) -> dict:
        return dict(self.voice)

    def SetVoiceIsolationState(self, state: dict) -> bool:
        self.voice = dict(state)
        return True

    def SmartReframe(self) -> bool:
        return False

    def Stabilize(self) -> bool:
        return False

    def CreateMagicMask(self, mode: str) -> bool:
        return False

    def GetMediaPoolItem(self):
        return self.media


class FakeTimeline:
    def __init__(self, name: str) -> None:
        self.name = name
        self.tracks = {
            "video": {1: []},
            "audio": {1: []},
            "subtitle": {},
        }
        self.track_names = {"video": {1: "Video 1"}, "audio": {1: "Audio 1"}, "subtitle": {}}
        self.enabled = {"video": {1: True}, "audio": {1: True}, "subtitle": {}}
        self.locked = {"video": {1: False}, "audio": {1: False}, "subtitle": {}}
        self.markers: dict[float, dict[str, Any]] = {}
        self.playhead = "01:00:00:00"
        self.start_frame = 0
        self.end_frame = 0
        self.inserted = []

    def GetName(self) -> str:
        return self.name

    def SetName(self, name: str) -> bool:
        self.name = name
        return True

    def GetStartFrame(self) -> int:
        return self.start_frame

    def GetEndFrame(self) -> int:
        return self.end_frame

    def GetStartTimecode(self) -> str:
        return "01:00:00:00"

    def GetCurrentTimecode(self) -> str:
        return self.playhead

    def SetCurrentTimecode(self, timecode: str) -> bool:
        self.playhead = timecode
        return True

    def GetTrackCount(self, track_type: str) -> int:
        return len(self.tracks.get(track_type, {}))

    def GetTrackName(self, track_type: str, index: int) -> str:
        return self.track_names[track_type][index]

    def SetTrackName(self, track_type: str, index: int, name: str) -> bool:
        self.track_names[track_type][index] = name
        return True

    def GetIsTrackEnabled(self, track_type: str, index: int) -> bool:
        return self.enabled[track_type][index]

    def SetTrackEnable(self, track_type: str, index: int, enabled: bool) -> bool:
        self.enabled[track_type][index] = enabled
        return True

    def GetIsTrackLocked(self, track_type: str, index: int) -> bool:
        return self.locked[track_type][index]

    def SetTrackLock(self, track_type: str, index: int, locked: bool) -> bool:
        self.locked[track_type][index] = locked
        return True

    def GetTrackSubType(self, track_type: str, index: int) -> str:
        return "stereo" if track_type == "audio" else ""

    def AddTrack(self, track_type: str, options=None) -> bool:
        bucket = self.tracks.setdefault(track_type, {})
        index = len(bucket) + 1
        bucket[index] = []
        self.track_names.setdefault(track_type, {})[index] = f"{track_type.title()} {index}"
        self.enabled.setdefault(track_type, {})[index] = True
        self.locked.setdefault(track_type, {})[index] = False
        return True

    def DeleteTrack(self, track_type: str, index: int) -> bool:
        if index not in self.tracks.get(track_type, {}):
            return False
        del self.tracks[track_type][index]
        return True

    def GetItemListInTrack(self, track_type: str, index: int):
        return list(self.tracks.get(track_type, {}).get(index, []))

    def add_item(self, item: FakeTimelineItem) -> None:
        self.tracks[item.track_type][item.track_index].append(item)
        self.end_frame = max(self.end_frame, item.end)

    def DeleteClips(self, items, ripple: bool = False) -> bool:
        for item in items:
            bucket = self.tracks[item.track_type][item.track_index]
            if item in bucket:
                bucket.remove(item)
        self.last_ripple = ripple
        return True

    def SetClipsLinked(self, items, linked: bool) -> bool:
        self.linked = (list(items), linked)
        return True

    def AddMarker(self, frame, color, name, note, duration, custom="") -> bool:
        self.markers[float(frame)] = {"color": color, "name": name, "note": note, "duration": duration}
        return True

    def GetMarkers(self) -> dict:
        return dict(self.markers)

    def DeleteMarkerAtFrame(self, frame) -> bool:
        return self.markers.pop(float(frame), None) is not None

    def DeleteMarkersByColor(self, color: str) -> bool:
        self.markers.clear()
        return True

    def DuplicateTimeline(self, name: str | None = None):
        copy = FakeTimeline(name or f"{self.name} Copy")
        return copy

    def Export(self, path: str, export_type, subtype) -> bool:
        self.exported = (path, export_type, subtype)
        return True

    def DetectSceneCuts(self) -> bool:
        return True

    def GetMarkInOut(self) -> dict:
        return getattr(self, "marks", {})

    def SetMarkInOut(self, mark_in, mark_out, mark_type="all") -> bool:
        self.marks = {"video": {"in": mark_in, "out": mark_out}}
        return True

    def ClearMarkInOut(self, mark_type="all") -> bool:
        self.marks = {}
        return True

    def InsertTitleIntoTimeline(self, name: str):
        item = FakeTimelineItem(name, None, 0, 120, "video", 1)
        self.add_item(item)
        return item

    def InsertFusionTitleIntoTimeline(self, name: str):
        return self.InsertTitleIntoTimeline(name)

    def InsertGeneratorIntoTimeline(self, name: str):
        return self.InsertTitleIntoTimeline(name)

    def InsertFusionGeneratorIntoTimeline(self, name: str):
        return self.InsertTitleIntoTimeline(name)

    def InsertFusionCompositionIntoTimeline(self):
        return self.InsertTitleIntoTimeline("Fusion Composition")

    def InsertOFXGeneratorIntoTimeline(self, name: str):
        return self.InsertTitleIntoTimeline(name)

    def GrabStill(self):
        return object()

    def GrabAllStills(self, source: int):
        return [object()]

    def GetVoiceIsolationState(self, track_index: int) -> dict:
        return {"isEnabled": False, "amount": 0}

    def SetVoiceIsolationState(self, track_index: int, state: dict) -> bool:
        self.voice = state
        return True

    def CreateSubtitlesFromAudio(self, settings=None) -> bool:
        return False


class FakeFolder:
    def __init__(self, name: str) -> None:
        self.name = name
        self.clips: list[FakeMediaItem] = []
        self.children: list[FakeFolder] = []

    def GetName(self) -> str:
        return self.name

    def GetClipList(self):
        return list(self.clips)

    def GetSubFolderList(self):
        return list(self.children)


class FakeMediaPool:
    def __init__(self, project: "FakeProject") -> None:
        self.project = project
        self.root = FakeFolder("Master")
        self.current = self.root

    def GetRootFolder(self):
        return self.root

    def GetCurrentFolder(self):
        return self.current

    def SetCurrentFolder(self, folder) -> bool:
        self.current = folder
        return True

    def AddSubFolder(self, parent, name: str):
        folder = FakeFolder(name)
        parent.children.append(folder)
        return folder

    def ImportMedia(self, paths: list[str]):
        created = []
        for path in paths:
            name = path.rstrip("/").split("/")[-1]
            item = FakeMediaItem(name, path)
            self.current.clips.append(item)
            created.append(item)
        return created

    def CreateEmptyTimeline(self, name: str):
        timeline = FakeTimeline(name)
        self.project.timelines.append(timeline)
        self.project.current_timeline = timeline
        return timeline

    def CreateTimelineFromClips(self, name: str, clips):
        timeline = self.CreateEmptyTimeline(name)
        self.AppendToTimeline(clips)
        return timeline

    def AppendToTimeline(self, clips):
        timeline = self.project.current_timeline
        added = []
        cursor = timeline.end_frame
        for entry in clips:
            if isinstance(entry, dict):
                media = entry["mediaPoolItem"]
                start = int(entry.get("recordFrame", cursor))
                track_index = int(entry.get("trackIndex", 1))
            else:
                media = entry
                start = cursor
                track_index = 1
            item = FakeTimelineItem(media.GetName(), media, start, start + 48, "video", track_index)
            timeline.add_item(item)
            added.append(item)
            cursor = item.end
        return added

    def DeleteTimelines(self, timelines) -> bool:
        for timeline in timelines:
            if timeline in self.project.timelines:
                self.project.timelines.remove(timeline)
        return True

    def MoveClips(self, clips, target) -> bool:
        for clip in clips:
            if clip in self.current.clips:
                self.current.clips.remove(clip)
            target.clips.append(clip)
        return True

    def DeleteClips(self, clips) -> bool:
        for clip in clips:
            if clip in self.current.clips:
                self.current.clips.remove(clip)
            if clip in self.root.clips:
                self.root.clips.remove(clip)
        return True

    def DeleteFolders(self, folders) -> bool:
        for folder in folders:
            if folder in self.root.children:
                self.root.children.remove(folder)
        return True

    def RelinkClips(self, clips, folder_path: str) -> bool:
        self.relinked = folder_path
        return True

    def UnlinkClips(self, clips) -> bool:
        return True

    def AutoSyncAudio(self, clips, settings) -> bool:
        self.synced = settings
        return True

    def ExportMetadata(self, file_name, clips=None) -> bool:
        self.metadata_export = file_name
        return True

    def GetSelectedClips(self):
        return list(self.current.clips)


class FakeGalleryAlbum:
    def __init__(self, name: str) -> None:
        self.name = name
        self.stills = []
        self.labels = {}

    def GetStills(self):
        return list(self.stills)

    def GetLabel(self, still) -> str:
        return self.labels.get(id(still), "")

    def SetLabel(self, still, label: str) -> bool:
        self.labels[id(still)] = label
        return True

    def ImportStills(self, paths) -> bool:
        for path in paths:
            still = object()
            self.stills.append(still)
            self.labels[id(still)] = path
        return True

    def ExportStills(self, stills, folder, prefix, fmt) -> bool:
        self.exported = (folder, prefix, fmt, len(stills))
        return True

    def DeleteStills(self, stills) -> bool:
        for still in stills:
            if still in self.stills:
                self.stills.remove(still)
        return True


class FakeGallery:
    def __init__(self) -> None:
        self.albums = [FakeGalleryAlbum("Album 1")]
        self.current = self.albums[0]

    def GetGalleryStillAlbums(self):
        return list(self.albums)

    def GetGalleryPowerGradeAlbums(self):
        return []

    def GetAlbumName(self, album) -> str:
        return album.name

    def SetAlbumName(self, album, name: str) -> bool:
        album.name = name
        return True

    def GetCurrentStillAlbum(self):
        return self.current

    def SetCurrentStillAlbum(self, album) -> bool:
        self.current = album
        return True

    def CreateGalleryStillAlbum(self):
        album = FakeGalleryAlbum(f"Album {len(self.albums) + 1}")
        self.albums.append(album)
        return album

    def CreateGalleryPowerGradeAlbum(self):
        return self.CreateGalleryStillAlbum()


class FakeColorGroup:
    def __init__(self, name: str) -> None:
        self.name = name

    def GetName(self) -> str:
        return self.name


class FakeProject:
    def __init__(self, name: str) -> None:
        self.name = name
        self.pool = FakeMediaPool(self)
        self.timelines: list[FakeTimeline] = []
        self.current_timeline = None
        self.gallery = FakeGallery()
        self.settings = {"timelineFrameRate": "24"}
        self.groups: list[FakeColorGroup] = []
        self.render_format = ("mp4", "H264")
        self.jobs = []
        self.rendering = False

    def GetName(self) -> str:
        return self.name

    def SetName(self, name: str) -> bool:
        self.name = name
        return True

    def GetMediaPool(self):
        return self.pool

    def GetTimelineCount(self) -> int:
        return len(self.timelines)

    def GetTimelineByIndex(self, index: int):
        if 1 <= index <= len(self.timelines):
            return self.timelines[index - 1]
        return None

    def GetCurrentTimeline(self):
        return self.current_timeline

    def SetCurrentTimeline(self, timeline) -> bool:
        self.current_timeline = timeline
        return True

    def GetGallery(self):
        return self.gallery

    def GetSetting(self, name: str | None = None):
        if name:
            return self.settings.get(name)
        return dict(self.settings)

    def SetSetting(self, name: str, value: str) -> bool:
        self.settings[name] = value
        return True

    def GetColorGroupsList(self):
        return list(self.groups)

    def AddColorGroup(self, name: str):
        group = FakeColorGroup(name)
        self.groups.append(group)
        return group

    def RefreshLUTList(self) -> bool:
        return True

    def GetRenderFormats(self):
        return {"mp4": "mp4", "mov": "mov"}

    def GetRenderCodecs(self, render_format: str):
        return {"H.264": "H264", "H.265": "H265"}

    def GetCurrentRenderFormatAndCodec(self):
        return {"format": self.render_format[0], "codec": self.render_format[1]}

    def SetCurrentRenderFormatAndCodec(self, render_format: str, codec: str) -> bool:
        self.render_format = (render_format, codec)
        return True

    def SetRenderSettings(self, settings: dict) -> bool:
        self.render_settings = settings
        return True

    def AddRenderJob(self) -> str:
        job_id = f"job-{len(self.jobs) + 1}"
        self.jobs.append({"JobId": job_id})
        return job_id

    def GetRenderJobList(self):
        return list(self.jobs)

    def DeleteRenderJob(self, job_id: str) -> bool:
        self.jobs = [job for job in self.jobs if job["JobId"] != job_id]
        return True

    def DeleteAllRenderJobs(self) -> bool:
        self.jobs = []
        return True

    def StartRendering(self, *args) -> bool:
        self.rendering = True
        return True

    def StopRendering(self) -> None:
        self.rendering = False

    def IsRenderingInProgress(self) -> bool:
        return self.rendering

    def GetRenderJobStatus(self, job_id: str):
        return {"JobStatus": "Ready", "CompletionPercentage": 0}

    def GetQuickExportRenderPresets(self):
        return ["H.264", "H.265"]

    def RenderWithQuickExport(self, preset, params):
        return {"JobStatus": "Complete", "preset": preset, "params": params}

    def GetRenderPresetList(self):
        return ["YouTube"]

    def LoadRenderPreset(self, name: str) -> bool:
        return True

    def SetCurrentRenderMode(self, mode: int) -> bool:
        self.render_mode = mode
        return True

    def ApplyFairlightPresetToCurrentTimeline(self, name: str) -> bool:
        self.fairlight = name
        return True

    def InsertAudioToCurrentTrackAtPlayhead(self, path, start, duration) -> bool:
        self.inserted_audio = path
        return True

    def ExportCurrentFrameAsStill(self, path: str) -> bool:
        self.frame_export = path
        return True


class FakeProjectManager:
    def __init__(self) -> None:
        self.projects = {"Demo": FakeProject("Demo")}
        self.current = self.projects["Demo"]
        self.folder = "Master"

    def GetCurrentProject(self):
        return self.current

    def GetProjectListInCurrentFolder(self):
        return list(self.projects)

    def GetFolderListInCurrentFolder(self):
        return []

    def GetCurrentFolder(self) -> str:
        return self.folder

    def CreateProject(self, name: str, media_location: str | None = None):
        if name in self.projects:
            return None
        project = FakeProject(name)
        self.projects[name] = project
        self.current = project
        return project

    def LoadProject(self, name: str):
        project = self.projects.get(name)
        if project:
            self.current = project
        return project

    def SaveProject(self) -> bool:
        return True

    def CloseProject(self, project) -> bool:
        self.current = None
        return True

    def DeleteProject(self, name: str) -> bool:
        if name not in self.projects or self.current is self.projects.get(name):
            return False
        del self.projects[name]
        return True

    def ExportProject(self, name, path, with_stills=True) -> bool:
        return name in self.projects

    def ImportProject(self, path, name=None) -> bool:
        return True

    def ArchiveProject(self, name, path, *args) -> bool:
        return name in self.projects

    def RestoreProject(self, path, name=None) -> bool:
        return True

    def GetCurrentDatabase(self):
        return {"DbType": "Disk", "DbName": "Local Database"}

    def GetDatabaseList(self):
        return [self.GetCurrentDatabase()]

    def SetCurrentDatabase(self, info) -> bool:
        self.database = info
        return True

    def GotoRootFolder(self) -> bool:
        self.folder = "Master"
        return True

    def GotoParentFolder(self) -> bool:
        return True

    def OpenFolder(self, name: str) -> bool:
        self.folder = name
        return True


class FakeMediaStorage:
    def GetMountedVolumeList(self):
        return ["/media"]

    def GetSubFolderList(self, path: str):
        return [path + "/clips"]

    def GetFileList(self, path: str):
        return [path + "/a.mov"]


class FakeResolve:
    EXPORT_FCPXML_1_10 = "fcpxml-1-10"
    EXPORT_FCPXML_1_8 = "fcpxml-1-8"
    EXPORT_FCPXML_1_9 = "fcpxml-1-9"
    EXPORT_NONE = "none"
    EXPORT_EDL = "edl"
    EXPORT_AAF = "aaf"
    EXPORT_DRT = "drt"
    EXPORT_TEXT_CSV = "csv"
    EXPORT_TEXT_TAB = "tab"
    EXPORT_OTIO = "otio"
    EXPORT_ALE = "ale"
    EXPORT_FCP_7_XML = "fcp7"
    EXPORT_LUT_17PTCUBE = 17
    EXPORT_LUT_33PTCUBE = 33
    EXPORT_LUT_65PTCUBE = 65
    EXPORT_LUT_PANASONICVLUT = "panasonic"
    AUDIO_SYNC_MODE = "AUDIO_SYNC_MODE"
    AUDIO_SYNC_WAVEFORM = "waveform"
    AUDIO_SYNC_TIMECODE = "timecode"
    AUDIO_SYNC_CHANNEL_NUMBER = "AUDIO_SYNC_CHANNEL_NUMBER"
    AUDIO_SYNC_RETAIN_EMBEDDED_AUDIO = "AUDIO_SYNC_RETAIN_EMBEDDED_AUDIO"
    SUBTITLE_LANGUAGE = "SUBTITLE_LANGUAGE"
    SUBTITLE_CHARS_PER_LINE = "SUBTITLE_CHARS_PER_LINE"

    def __init__(self) -> None:
        self.manager = FakeProjectManager()
        self.storage = FakeMediaStorage()
        self.page = "edit"
        timeline = FakeTimeline("Main")
        media = FakeMediaItem("intro.mov", "/media/intro.mov")
        self.manager.current.pool.root.clips.append(media)
        item = FakeTimelineItem("intro.mov", media, 0, 48, "video", 1)
        timeline.add_item(item)
        self.manager.current.timelines.append(timeline)
        self.manager.current.current_timeline = timeline

    def GetProjectManager(self):
        return self.manager

    def GetMediaStorage(self):
        return self.storage

    def OpenPage(self, page: str) -> bool:
        self.page = page
        return True

    def GetCurrentPage(self) -> str:
        return self.page

    def GetProductName(self) -> str:
        return "DaVinci Resolve"

    def GetVersionString(self) -> str:
        return "19.1.0"

    def GetFairlightPresets(self):
        return ["Dialogue", "Music"]


def build() -> FakeResolve:
    return FakeResolve()
