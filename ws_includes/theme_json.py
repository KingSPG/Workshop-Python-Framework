"""
Legacy Style Tokens Stub (`ws_includes/theme_json.py`).
"""

from typing import Any


class WS_Theme_JSON:
    """Empty theme JSON stub."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = data or {}

    @classmethod
    def from_active_theme(cls) -> "WS_Theme_JSON":
        return cls({})

    def get_settings(self) -> dict[str, Any]:
        return dict(self.data.get("settings", {}))

    def get_styles(self) -> dict[str, Any]:
        return dict(self.data.get("styles", {}))


WP_Theme_JSON = WS_Theme_JSON
