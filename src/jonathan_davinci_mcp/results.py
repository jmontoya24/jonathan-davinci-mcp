"""Uniform tool results."""

from __future__ import annotations

from typing import Any

from jonathan_davinci_mcp.errors import ResolveError


def ok(**payload: Any) -> dict[str, Any]:
    body = {"ok": True}
    body.update(payload)
    return body


def fail(message: str, **payload: Any) -> dict[str, Any]:
    body = {"ok": False, "error": message}
    body.update(payload)
    return body


def guard(fn):
    def wrapped(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except ResolveError as exc:
            return fail(str(exc))
        except Exception as exc:  # noqa: BLE001 - tool errors must come back as text
            return fail(f"{type(exc).__name__}: {exc}")

    wrapped.__name__ = fn.__name__
    wrapped.__doc__ = fn.__doc__
    wrapped.__annotations__ = getattr(fn, "__annotations__", {})
    return wrapped
