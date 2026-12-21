"""Object proxy that forwards Resolve scripting calls through a session."""

from __future__ import annotations

from typing import Any

from jonathan_davinci_mcp.allowlist import constant_allowed


class RemoteObject:
    """Stands in for a live Resolve object owned by a link process."""

    def __init__(self, session: Any, handle: str, kind: str | None = None) -> None:
        object.__setattr__(self, "_session", session)
        object.__setattr__(self, "_handle", handle)
        object.__setattr__(self, "_kind", kind)

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        if constant_allowed(name) or (name.isupper() and "_" in name):
            return self._session.read_attr(self._handle, name)

        def caller(*args: Any) -> Any:
            return self._session.invoke(self._handle, name, list(args))

        caller.__name__ = name
        return caller

    def __repr__(self) -> str:
        kind = self._kind or "ResolveObject"
        return f"<{kind} {self._handle}>"
