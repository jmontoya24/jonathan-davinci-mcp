"""Filesystem locations used by the MCP server and the in-Resolve links."""

from __future__ import annotations

import os
from pathlib import Path


def home_dir() -> Path:
    override = os.environ.get("JDM_HOME")
    if override:
        return Path(override).expanduser()
    return Path.home()


def state_dir() -> Path:
    path = home_dir() / ".jonathan-davinci-mcp"
    path.mkdir(parents=True, exist_ok=True)
    return path


def token_path() -> Path:
    return state_dir() / "link.token"


def session_path() -> Path:
    return state_dir() / "session.json"


def mailbox_dir() -> Path:
    path = state_dir() / "mailbox"
    path.mkdir(parents=True, exist_ok=True)
    return path


def stop_path() -> Path:
    return state_dir() / "stop"


def ensure_token() -> str:
    path = token_path()
    if path.exists():
        token = path.read_text(encoding="utf-8").strip()
        if token:
            return token
    token = os.urandom(24).hex()
    path.write_text(token + "\n", encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return token


def read_token() -> str | None:
    path = token_path()
    if not path.exists():
        return None
    token = path.read_text(encoding="utf-8").strip()
    return token or None
