"""Resolve application status and page tools."""

from __future__ import annotations

from jonathan_davinci_mcp.lookup import current_project, require_ok
from jonathan_davinci_mcp.results import guard, ok
from jonathan_davinci_mcp.session import get_resolve, get_session

PAGES = ("media", "photo", "cut", "edit", "fusion", "color", "fairlight", "deliver")


@guard
def resolve_status() -> dict:
    """Report whether Resolve is reachable, which link is in use, and the open project."""
    session = get_session()
    resolve = get_resolve()
    project = None
    timeline = None
    try:
        project_obj = current_project()
        project = project_obj.GetName()
        current = project_obj.GetCurrentTimeline()
        timeline = current.GetName() if current else None
    except Exception:  # noqa: BLE001 - status should still report the connection
        pass
    version = None
    product = None
    try:
        product = resolve.GetProductName()
        version = resolve.GetVersionString()
    except Exception:  # noqa: BLE001
        pass
    return ok(
        mode=session.mode,
        product=product,
        version=version,
        page=resolve.GetCurrentPage(),
        project=project,
        timeline=timeline,
        studio_direct=session.mode == "direct",
    )


@guard
def resolve_open_page(page: str) -> dict:
    """Switch the Resolve window to a page: media, photo, cut, edit, fusion, color, fairlight, or deliver."""
    page = page.strip().lower()
    if page not in PAGES:
        raise ValueError(f"Unknown page {page!r}. Use one of: {', '.join(PAGES)}.")
    require_ok(get_resolve().OpenPage(page), f"open the {page} page")
    return ok(page=page)


@guard
def resolve_current_page() -> dict:
    """Return the page currently shown in DaVinci Resolve."""
    return ok(page=get_resolve().GetCurrentPage())


TOOLS = [resolve_status, resolve_open_page, resolve_current_page]
