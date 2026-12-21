"""Encode Resolve objects as handles for the local links, and decode them again."""

from __future__ import annotations

from typing import Any


PRIMITIVES = (str, int, float, bool, type(None))


def is_primitive(value: Any) -> bool:
    return isinstance(value, PRIMITIVES)


def looks_like_handle(value: Any) -> bool:
    return isinstance(value, dict) and set(value) <= {"$handle", "$kind"} and "$handle" in value


class HandleTable:
    """Keeps live Resolve objects alive for the length of a link session."""

    def __init__(self) -> None:
        self._objects: dict[str, Any] = {"resolve": None}
        self._next = 1

    def bind_root(self, resolve: Any) -> None:
        self._objects["resolve"] = resolve

    def store(self, obj: Any) -> str:
        handle = f"h{self._next}"
        self._next += 1
        self._objects[handle] = obj
        return handle

    def get(self, handle: str) -> Any:
        if handle not in self._objects or self._objects[handle] is None and handle != "resolve":
            raise KeyError(f"Unknown Resolve handle: {handle}")
        return self._objects[handle]

    def encode(self, value: Any) -> Any:
        if is_primitive(value):
            return value
        if isinstance(value, list):
            return [self.encode(item) for item in value]
        if isinstance(value, tuple):
            return [self.encode(item) for item in value]
        if isinstance(value, dict):
            if looks_like_handle(value):
                return value
            return {str(key): self.encode(item) for key, item in value.items()}
        handle = self.store(value)
        return {"$handle": handle, "$kind": type(value).__name__}

    def decode(self, value: Any) -> Any:
        if looks_like_handle(value):
            return self.get(value["$handle"])
        if isinstance(value, list):
            return [self.decode(item) for item in value]
        if isinstance(value, dict):
            return {key: self.decode(item) for key, item in value.items()}
        return value
