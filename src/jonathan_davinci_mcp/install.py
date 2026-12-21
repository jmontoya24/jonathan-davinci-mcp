"""Install the in-app Resolve links and print a short doctor report."""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

from jonathan_davinci_mcp.paths import ensure_token, mailbox_dir, session_path, state_dir
from jonathan_davinci_mcp.registry import grouped_names

BRIDGE_FILES = ("Jonathan_Resolve_Link.py", "Jonathan_Resolve_Link.lua")


def package_bridge_dir() -> Path:
    return Path(__file__).resolve().parent / "bridges"


def resolve_script_dirs() -> list[Path]:
    home = Path.home()
    if sys.platform == "win32":
        appdata = Path(os.environ.get("APPDATA", home / "AppData" / "Roaming"))
        return [
            appdata / "Blackmagic Design" / "DaVinci Resolve" / "Support" / "Fusion" / "Scripts" / "Utility"
        ]
    if sys.platform == "darwin":
        return [
            home
            / "Library"
            / "Application Support"
            / "Blackmagic Design"
            / "DaVinci Resolve"
            / "Fusion"
            / "Scripts"
            / "Utility"
        ]
    return [home / ".local" / "share" / "DaVinciResolve" / "Fusion" / "Scripts" / "Utility"]


def install_bridge() -> dict:
    token = ensure_token()
    mailbox_dir()
    copied = []
    source_dir = package_bridge_dir()
    for folder in resolve_script_dirs():
        folder.mkdir(parents=True, exist_ok=True)
        for name in BRIDGE_FILES:
            source = source_dir / name
            target = folder / name
            shutil.copy2(source, target)
            copied.append(str(target))
    return {
        "ok": True,
        "token_file": str(state_dir() / "link.token"),
        "token_created": bool(token),
        "copied": copied,
        "next": "Restart Resolve if it was open, then run Workspace > Scripts > Jonathan_Resolve_Link.",
    }


def doctor() -> dict:
    session = None
    path = session_path()
    if path.exists():
        try:
            session = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            session = {"error": "session.json is not valid JSON"}
    groups = grouped_names()
    return {
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "state_dir": str(state_dir()),
        "token_present": (state_dir() / "link.token").exists(),
        "session": session,
        "script_dirs": [str(path) for path in resolve_script_dirs()],
        "tool_count": sum(len(names) for names in groups.values()),
        "groups": {name: len(names) for name, names in groups.items()},
    }
