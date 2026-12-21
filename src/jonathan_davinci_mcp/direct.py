"""Connect to DaVinci Resolve Studio through external scripting."""

from __future__ import annotations

import os
import sys
from typing import Any

from jonathan_davinci_mcp.errors import ResolveUnavailable


SCRIPT_LIB = {
    "darwin": "/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so",
    "win32": r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll",
    "linux": "/opt/resolve/libs/Fusion/fusionscript.so",
}

SCRIPT_API = {
    "darwin": "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting",
    "win32": os.path.expandvars(r"%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting"),
    "linux": "/opt/resolve/Developer/Scripting",
}


def _platform_key() -> str:
    if sys.platform.startswith("linux"):
        return "linux"
    if sys.platform == "darwin":
        return "darwin"
    if sys.platform == "win32":
        return "win32"
    return sys.platform


def prepare_scripting_environment() -> None:
    """Point Python at Blackmagic's scripting module when the variables are unset."""
    key = _platform_key()
    api = os.environ.get("RESOLVE_SCRIPT_API") or SCRIPT_API.get(key)
    lib = os.environ.get("RESOLVE_SCRIPT_LIB") or SCRIPT_LIB.get(key)
    if api:
        os.environ.setdefault("RESOLVE_SCRIPT_API", api)
        modules = os.path.join(api, "Modules")
        current = os.environ.get("PYTHONPATH", "")
        if modules not in current.split(os.pathsep):
            os.environ["PYTHONPATH"] = modules if not current else current + os.pathsep + modules
        if modules not in sys.path:
            sys.path.append(modules)
    if lib:
        os.environ.setdefault("RESOLVE_SCRIPT_LIB", lib)


def connect_direct() -> Any:
    """Return a live Resolve object, or raise ResolveUnavailable.

    External scripting is a Studio feature. Free editions reject this path.
    """
    prepare_scripting_environment()
    try:
        import DaVinciResolveScript as dvr  # type: ignore
    except Exception as exc:  # noqa: BLE001 - import failure means Studio scripting is unavailable
        raise ResolveUnavailable(
            "Direct scripting is not available. On Studio, enable Preferences > System > General > "
            "External scripting > Local, and keep Resolve open. On the Free edition, start the "
            "in-app link from Workspace > Scripts instead."
        ) from exc

    resolve = dvr.scriptapp("Resolve")
    if resolve is None:
        raise ResolveUnavailable(
            "DaVinci Resolve did not accept a direct scripting connection. Open Resolve Studio, "
            "set external scripting to Local, or start the in-app link."
        )
    return resolve


class DirectSession:
    """Talks to Resolve objects in this process."""

    mode = "direct"

    def __init__(self, resolve: Any) -> None:
        self.resolve = resolve

    def invoke(self, handle: str, method: str, args: list[Any]) -> Any:
        target = self.resolve if handle == "resolve" else handle
        fn = getattr(target, method)
        return fn(*args)

    def read_attr(self, handle: str, name: str) -> Any:
        target = self.resolve if handle == "resolve" else handle
        return getattr(target, name)

    def close(self) -> None:
        return None
