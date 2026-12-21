"""Media pool and media storage tools."""

from __future__ import annotations

from jonathan_davinci_mcp.lookup import find_folder, find_media_clip, find_media_clips, media_pool, require_ok
from jonathan_davinci_mcp.results import guard, ok
from jonathan_davinci_mcp.session import get_resolve


def _clip_row(clip) -> dict:
    return {
        "name": clip.GetName(),
        "media_id": clip.GetMediaId(),
        "unique_id": clip.GetUniqueId(),
    }


@guard
def media_import(paths: list[str], folder_path: str | None = None) -> dict:
    """Import files or folders into the media pool. Opens folder_path first when given."""
    pool = media_pool()
    if folder_path:
        require_ok(pool.SetCurrentFolder(find_folder(folder_path)), f"open folder {folder_path}")
    imported = pool.ImportMedia(paths)
    require_ok(imported, "import media")
    return ok(imported=[_clip_row(clip) for clip in imported])


@guard
def media_folder_list(folder_path: str | None = None) -> dict:
    """List clips and subfolders in a media pool folder. The root folder is used when folder_path is omitted."""
    folder = find_folder(folder_path)
    return ok(
        folder=folder.GetName(),
        clips=[_clip_row(clip) for clip in (folder.GetClipList() or [])],
        subfolders=[child.GetName() for child in (folder.GetSubFolderList() or [])],
    )


@guard
def media_folder_create(name: str, parent_path: str | None = None) -> dict:
    """Create a media pool folder."""
    parent = find_folder(parent_path)
    folder = media_pool().AddSubFolder(parent, name)
    require_ok(folder, f"create folder {name!r}")
    return ok(name=folder.GetName())


@guard
def media_folder_open(folder_path: str) -> dict:
    """Make a media pool folder the current folder."""
    folder = find_folder(folder_path)
    require_ok(media_pool().SetCurrentFolder(folder), f"open folder {folder_path}")
    return ok(folder=folder.GetName())


@guard
def media_clips_move(clip_names: list[str], target_folder: str, folder_path: str | None = None) -> dict:
    """Move media pool clips into another folder."""
    clips = find_media_clips(clip_names, folder_path)
    target = find_folder(target_folder)
    require_ok(media_pool().MoveClips(clips, target), "move media clips")
    return ok(moved=clip_names, target=target.GetName())


@guard
def media_clips_delete(clip_names: list[str], folder_path: str | None = None) -> dict:
    """Delete clips from the media pool. This does not delete the files on disk."""
    clips = find_media_clips(clip_names, folder_path)
    require_ok(media_pool().DeleteClips(clips), "delete media clips")
    return ok(deleted=clip_names)


@guard
def media_folder_delete(folder_path: str) -> dict:
    """Delete a media pool folder."""
    folder = find_folder(folder_path)
    require_ok(media_pool().DeleteFolders([folder]), f"delete folder {folder_path}")
    return ok(deleted=folder_path)


@guard
def media_relink(clip_names: list[str], folder_path_on_disk: str, media_folder: str | None = None) -> dict:
    """Relink media pool clips to files in a folder on disk."""
    clips = find_media_clips(clip_names, media_folder)
    require_ok(media_pool().RelinkClips(clips, folder_path_on_disk), "relink clips")
    return ok(relinked=clip_names, folder=folder_path_on_disk)


@guard
def media_unlink(clip_names: list[str], folder_path: str | None = None) -> dict:
    """Unlink media pool clips from their files."""
    clips = find_media_clips(clip_names, folder_path)
    require_ok(media_pool().UnlinkClips(clips), "unlink clips")
    return ok(unlinked=clip_names)


@guard
def media_audio_sync(
    clip_names: list[str],
    mode: str = "timecode",
    folder_path: str | None = None,
    channel: int = -1,
    retain_embedded_audio: bool = False,
) -> dict:
    """Sync audio for media pool clips. mode is timecode or waveform. Needs at least one video clip and one audio clip."""
    clips = find_media_clips(clip_names, folder_path)
    if len(clips) < 2:
        raise ValueError("Audio sync needs at least two clips.")
    mode_key = mode.strip().lower()
    if mode_key not in {"timecode", "waveform"}:
        raise ValueError("mode must be timecode or waveform.")
    resolve = get_resolve()
    settings = {
        resolve.AUDIO_SYNC_MODE: (
            resolve.AUDIO_SYNC_WAVEFORM if mode_key == "waveform" else resolve.AUDIO_SYNC_TIMECODE
        ),
        resolve.AUDIO_SYNC_CHANNEL_NUMBER: channel,
        resolve.AUDIO_SYNC_RETAIN_EMBEDDED_AUDIO: retain_embedded_audio,
    }
    require_ok(media_pool().AutoSyncAudio(clips, settings), "sync audio")
    return ok(synced=clip_names, mode=mode_key)


@guard
def media_metadata_export(file_path: str, clip_names: list[str] | None = None, folder_path: str | None = None) -> dict:
    """Export media pool metadata to a CSV file. Exports the whole pool when clip_names is omitted."""
    pool = media_pool()
    if clip_names:
        require_ok(pool.ExportMetadata(file_path, find_media_clips(clip_names, folder_path)), "export metadata")
    else:
        require_ok(pool.ExportMetadata(file_path), "export metadata")
    return ok(path=file_path)


@guard
def media_metadata_get(clip_name: str, key: str | None = None, folder_path: str | None = None) -> dict:
    """Read metadata for a media pool clip."""
    clip = find_media_clip(name=clip_name, folder_path=folder_path)
    if key:
        return ok(clip=clip.GetName(), key=key, value=clip.GetMetadata(key))
    return ok(clip=clip.GetName(), metadata=clip.GetMetadata())


@guard
def media_metadata_set(clip_name: str, metadata: dict, folder_path: str | None = None) -> dict:
    """Set metadata fields on a media pool clip."""
    clip = find_media_clip(name=clip_name, folder_path=folder_path)
    require_ok(clip.SetMetadata(metadata), "set metadata")
    return ok(clip=clip.GetName(), metadata=metadata)


@guard
def media_clip_properties_get(clip_name: str, property_name: str | None = None, folder_path: str | None = None) -> dict:
    """Read clip properties such as file path, duration, and resolution."""
    clip = find_media_clip(name=clip_name, folder_path=folder_path)
    if property_name:
        return ok(clip=clip.GetName(), property=property_name, value=clip.GetClipProperty(property_name))
    return ok(clip=clip.GetName(), properties=clip.GetClipProperty())


@guard
def media_storage_list(folder_path: str | None = None) -> dict:
    """List mounted volumes, or the folders and files inside one media storage path."""
    storage = get_resolve().GetMediaStorage()
    if not folder_path:
        return ok(volumes=list(storage.GetMountedVolumeList() or []))
    return ok(
        path=folder_path,
        folders=list(storage.GetSubFolderList(folder_path) or []),
        files=list(storage.GetFileList(folder_path) or []),
    )


@guard
def media_clip_rename(clip_name: str, new_name: str, folder_path: str | None = None) -> dict:
    """Rename a media pool clip."""
    clip = find_media_clip(name=clip_name, folder_path=folder_path)
    require_ok(clip.SetName(new_name), f"rename clip to {new_name!r}")
    return ok(name=new_name)


@guard
def media_replace(clip_name: str, file_path: str, folder_path: str | None = None) -> dict:
    """Replace the file behind a media pool clip."""
    clip = find_media_clip(name=clip_name, folder_path=folder_path)
    require_ok(clip.ReplaceClip(file_path), f"replace clip with {file_path}")
    return ok(clip=clip.GetName(), path=file_path)


@guard
def media_selected_list() -> dict:
    """List clips currently selected in the media pool."""
    selected = media_pool().GetSelectedClips() or []
    return ok(clips=[_clip_row(clip) for clip in selected])


TOOLS = [
    media_import,
    media_folder_list,
    media_folder_create,
    media_folder_open,
    media_clips_move,
    media_clips_delete,
    media_folder_delete,
    media_relink,
    media_unlink,
    media_audio_sync,
    media_metadata_export,
    media_metadata_get,
    media_metadata_set,
    media_clip_properties_get,
    media_storage_list,
    media_clip_rename,
    media_replace,
    media_selected_list,
]
