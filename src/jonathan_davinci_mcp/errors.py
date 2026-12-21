"""Errors raised while talking to DaVinci Resolve."""

from __future__ import annotations


class ResolveError(Exception):
    """A Resolve operation failed or the session is not usable."""


class ResolveUnavailable(ResolveError):
    """Resolve is not reachable through direct scripting or an in-app link."""
