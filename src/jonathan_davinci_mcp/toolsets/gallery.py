"""Gallery and still tools. Grabbing stills needs the Color page."""

from __future__ import annotations

from jonathan_davinci_mcp.lookup import current_project, current_timeline, require_ok
from jonathan_davinci_mcp.results import guard, ok
from jonathan_davinci_mcp.session import get_resolve


def _gallery():
    gallery = current_project().GetGallery()
    if gallery is None:
        raise ValueError("Resolve did not return the gallery.")
    return gallery


def _album(name: str | None = None):
    gallery = _gallery()
    if not name:
        album = gallery.GetCurrentStillAlbum()
        if album is None:
            raise ValueError("No gallery album is selected.")
        return gallery, album
    for album in gallery.GetGalleryStillAlbums() or []:
        if gallery.GetAlbumName(album) == name:
            return gallery, album
    raise ValueError(f"No gallery album named {name!r}.")


@guard
def gallery_albums_list() -> dict:
    """List gallery still albums and PowerGrade albums."""
    gallery = _gallery()
    stills = [gallery.GetAlbumName(album) for album in (gallery.GetGalleryStillAlbums() or [])]
    power = [gallery.GetAlbumName(album) for album in (gallery.GetGalleryPowerGradeAlbums() or [])]
    current = gallery.GetCurrentStillAlbum()
    return ok(
        still_albums=stills,
        power_grade_albums=power,
        current=gallery.GetAlbumName(current) if current else None,
    )


@guard
def gallery_album_create(power_grade: bool = False) -> dict:
    """Create a still album, or a PowerGrade album when power_grade is true."""
    gallery = _gallery()
    album = gallery.CreateGalleryPowerGradeAlbum() if power_grade else gallery.CreateGalleryStillAlbum()
    require_ok(album, "create a gallery album")
    return ok(name=gallery.GetAlbumName(album), power_grade=power_grade)


@guard
def gallery_album_select(name: str) -> dict:
    """Select a gallery still album by name."""
    gallery, album = _album(name)
    require_ok(gallery.SetCurrentStillAlbum(album), f"select album {name!r}")
    return ok(name=name)


@guard
def gallery_album_rename(name: str, new_name: str) -> dict:
    """Rename a gallery album."""
    gallery, album = _album(name)
    require_ok(gallery.SetAlbumName(album, new_name), f"rename album to {new_name!r}")
    return ok(name=new_name)


@guard
def gallery_still_grab() -> dict:
    """Grab a still from the current frame. Open the Color page first."""
    get_resolve().OpenPage("color")
    still = current_timeline().GrabStill()
    require_ok(still, "grab a still")
    return ok(grabbed=True)


@guard
def gallery_stills_grab_all(frame_source: str = "first") -> dict:
    """Grab stills from every clip. frame_source is first or middle. Open the Color page first."""
    source = 2 if frame_source.strip().lower() == "middle" else 1
    get_resolve().OpenPage("color")
    stills = current_timeline().GrabAllStills(source)
    require_ok(stills, "grab stills from the timeline")
    return ok(count=len(stills), frame_source=frame_source)


@guard
def gallery_stills_list(album_name: str | None = None) -> dict:
    """List stills in a gallery album, with labels."""
    gallery, album = _album(album_name)
    stills = list(album.GetStills() or [])
    return ok(
        album=gallery.GetAlbumName(album),
        stills=[{"index": index, "label": album.GetLabel(still)} for index, still in enumerate(stills, start=1)],
    )


@guard
def gallery_stills_export(
    folder_path: str,
    file_prefix: str = "still",
    export_format: str = "png",
    album_name: str | None = None,
    still_indexes: list[int] | None = None,
) -> dict:
    """Export gallery stills. Formats include dpx, tif, jpg, png, and drx."""
    gallery, album = _album(album_name)
    stills = list(album.GetStills() or [])
    if still_indexes:
        chosen = []
        for index in still_indexes:
            if index < 1 or index > len(stills):
                raise ValueError(f"Still index {index} is out of range.")
            chosen.append(stills[index - 1])
        stills = chosen
    require_ok(album.ExportStills(stills, folder_path, file_prefix, export_format), "export stills")
    return ok(folder=folder_path, count=len(stills), format=export_format)


@guard
def gallery_stills_import(paths: list[str], album_name: str | None = None) -> dict:
    """Import still files into a gallery album."""
    _, album = _album(album_name)
    require_ok(album.ImportStills(paths), "import stills")
    return ok(imported=paths)


@guard
def gallery_still_label(still_index: int, label: str, album_name: str | None = None) -> dict:
    """Set the label of a still in a gallery album. still_index is 1-based."""
    _, album = _album(album_name)
    stills = list(album.GetStills() or [])
    if still_index < 1 or still_index > len(stills):
        raise ValueError(f"Still index {still_index} is out of range.")
    require_ok(album.SetLabel(stills[still_index - 1], label), "set still label")
    return ok(index=still_index, label=label)


@guard
def gallery_still_delete(still_indexes: list[int], album_name: str | None = None) -> dict:
    """Delete stills from a gallery album."""
    _, album = _album(album_name)
    stills = list(album.GetStills() or [])
    chosen = []
    for index in still_indexes:
        if index < 1 or index > len(stills):
            raise ValueError(f"Still index {index} is out of range.")
        chosen.append(stills[index - 1])
    require_ok(album.DeleteStills(chosen), "delete stills")
    return ok(deleted=still_indexes)


@guard
def gallery_frame_export(file_path: str) -> dict:
    """Export the current frame as a still image. The path must end in a supported image extension."""
    require_ok(current_project().ExportCurrentFrameAsStill(file_path), f"export frame to {file_path}")
    return ok(path=file_path)


TOOLS = [
    gallery_albums_list,
    gallery_album_create,
    gallery_album_select,
    gallery_album_rename,
    gallery_still_grab,
    gallery_stills_grab_all,
    gallery_stills_list,
    gallery_stills_export,
    gallery_stills_import,
    gallery_still_label,
    gallery_still_delete,
    gallery_frame_export,
]
