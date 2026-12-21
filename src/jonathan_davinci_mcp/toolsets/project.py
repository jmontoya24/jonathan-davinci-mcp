"""Project and database tools."""

from __future__ import annotations

from jonathan_davinci_mcp.lookup import current_project, project_manager, require_ok
from jonathan_davinci_mcp.results import guard, ok


@guard
def project_list() -> dict:
    """List projects and folders in the current project-library folder."""
    manager = project_manager()
    return ok(
        folder=manager.GetCurrentFolder(),
        projects=list(manager.GetProjectListInCurrentFolder() or []),
        folders=list(manager.GetFolderListInCurrentFolder() or []),
        current=current_project().GetName() if manager.GetCurrentProject() else None,
    )


@guard
def project_create(name: str, media_location: str | None = None) -> dict:
    """Create a project. Optionally set the media location path."""
    manager = project_manager()
    project = manager.CreateProject(name, media_location) if media_location else manager.CreateProject(name)
    require_ok(project, f"create project {name!r}")
    return ok(name=project.GetName())


@guard
def project_load(name: str) -> dict:
    """Open a project by name from the current folder."""
    project = project_manager().LoadProject(name)
    require_ok(project, f"load project {name!r}")
    return ok(name=project.GetName())


@guard
def project_save() -> dict:
    """Save the open project."""
    require_ok(project_manager().SaveProject(), "save the project")
    return ok(saved=True)


@guard
def project_close() -> dict:
    """Close the open project without saving."""
    project = current_project()
    name = project.GetName()
    require_ok(project_manager().CloseProject(project), f"close project {name!r}")
    return ok(closed=name)


@guard
def project_delete(name: str) -> dict:
    """Delete a project in the current folder. The project must not be open."""
    require_ok(project_manager().DeleteProject(name), f"delete project {name!r}")
    return ok(deleted=name)


@guard
def project_rename(name: str) -> dict:
    """Rename the open project."""
    require_ok(current_project().SetName(name), f"rename the project to {name!r}")
    return ok(name=name)


@guard
def project_export(name: str, file_path: str, with_stills_and_luts: bool = True) -> dict:
    """Export a project to a .drp file."""
    require_ok(
        project_manager().ExportProject(name, file_path, with_stills_and_luts),
        f"export project {name!r}",
    )
    return ok(path=file_path)


@guard
def project_import(file_path: str, name: str | None = None) -> dict:
    """Import a project from a .drp file."""
    manager = project_manager()
    result = manager.ImportProject(file_path, name) if name else manager.ImportProject(file_path)
    require_ok(result, f"import project from {file_path}")
    return ok(path=file_path, name=name)


@guard
def project_archive(
    name: str,
    file_path: str,
    archive_source_media: bool = True,
    archive_render_cache: bool = False,
    archive_proxy_media: bool = False,
) -> dict:
    """Archive a project to a .dra path."""
    require_ok(
        project_manager().ArchiveProject(
            name,
            file_path,
            archive_source_media,
            archive_render_cache,
            archive_proxy_media,
        ),
        f"archive project {name!r}",
    )
    return ok(path=file_path)


@guard
def project_restore(file_path: str, name: str | None = None) -> dict:
    """Restore a project from an archive path."""
    manager = project_manager()
    result = manager.RestoreProject(file_path, name) if name else manager.RestoreProject(file_path)
    require_ok(result, f"restore project from {file_path}")
    return ok(path=file_path, name=name)


@guard
def project_settings_get(setting: str | None = None) -> dict:
    """Read one project setting, or every setting when no name is given."""
    project = current_project()
    if setting:
        return ok(setting=setting, value=project.GetSetting(setting))
    return ok(settings=project.GetSetting())


@guard
def project_setting_set(setting: str, value: str) -> dict:
    """Set a project setting. Values are strings, matching the Resolve settings dialog."""
    require_ok(current_project().SetSetting(setting, value), f"set {setting}")
    return ok(setting=setting, value=value)


@guard
def project_database_list() -> dict:
    """List project libraries Resolve knows about, and show the current one."""
    manager = project_manager()
    return ok(current=manager.GetCurrentDatabase(), databases=manager.GetDatabaseList())


@guard
def project_database_switch(db_type: str, db_name: str, ip_address: str | None = None) -> dict:
    """Switch the project library. db_type is Disk or PostgreSQL. This closes the open project."""
    info = {"DbType": db_type, "DbName": db_name}
    if ip_address:
        info["IpAddress"] = ip_address
    require_ok(project_manager().SetCurrentDatabase(info), f"switch to database {db_name!r}")
    return ok(database=info)


@guard
def project_folder_open(name: str | None = None, parent: bool = False, root: bool = False) -> dict:
    """Open a project-library folder, the parent folder, or the root folder."""
    manager = project_manager()
    if root:
        require_ok(manager.GotoRootFolder(), "open the root folder")
    elif parent:
        require_ok(manager.GotoParentFolder(), "open the parent folder")
    elif name:
        require_ok(manager.OpenFolder(name), f"open folder {name!r}")
    else:
        raise ValueError("Pass a folder name, parent=true, or root=true.")
    return ok(folder=manager.GetCurrentFolder())


TOOLS = [
    project_list,
    project_create,
    project_load,
    project_save,
    project_close,
    project_delete,
    project_rename,
    project_export,
    project_import,
    project_archive,
    project_restore,
    project_settings_get,
    project_setting_set,
    project_database_list,
    project_database_switch,
    project_folder_open,
]
