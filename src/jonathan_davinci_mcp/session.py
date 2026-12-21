"""Choose a live Resolve session: Studio direct scripting, then an in-app link."""

from __future__ import annotations

from typing import Any

from jonathan_davinci_mcp.direct import DirectSession, connect_direct
from jonathan_davinci_mcp.errors import ResolveUnavailable
from jonathan_davinci_mcp.remote import connect_link

_SESSION: Any = None


def set_session(session: Any) -> None:
    global _SESSION
    _SESSION = session


def clear_session() -> None:
    global _SESSION
    _SESSION = None


def connect() -> Any:
    errors: list[str] = []
    try:
        return DirectSession(connect_direct())
    except ResolveUnavailable as exc:
        errors.append(str(exc))
    try:
        return connect_link()
    except ResolveUnavailable as exc:
        errors.append(str(exc))
    raise ResolveUnavailable(" ".join(errors))


def get_session() -> Any:
    global _SESSION
    if _SESSION is None:
        _SESSION = connect()
    return _SESSION


def get_resolve() -> Any:
    return get_session().resolve
