"""
Front controller to the Workshop application (`ws_index.py`).

Dispatches fallback content routes through `ws_blog_header` when not handled
by mounted `public_html` projects or App Studio applications.
"""

from typing import Any, Optional
from ws_blog_header import ws_main


def render_index(
    path: str = "/",
    query: dict[str, str] | None = None,
    current_user: Optional[dict[str, Any]] = None,
) -> tuple[int, str, str, dict[str, str]]:
    """Front controller entry dispatching into ws_blog_header.ws_main."""
    return ws_main(path, query or {}, current_user=current_user)
