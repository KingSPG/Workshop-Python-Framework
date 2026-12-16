"""
Legacy Theme Object Stub (`ws_includes/class_ws_theme.py`).
Theme support has been removed in favor of `public_html` projects and App Studio.
"""

from pathlib import Path
import ws_config


class WS_Theme:
    """No-op stub retained only for safe import resolution."""

    def __init__(self, stylesheet: str = "", theme_root: Path | None = None) -> None:
        self.stylesheet = stylesheet
        self.theme_root = theme_root or ws_config.WS_CONTENT_DIR
        self.dir = self.theme_root
        self.headers: dict[str, str] = {}

    def get(self, header: str) -> str:
        return self.headers.get(header.lower().replace(" ", "_"), "")

    def get_stylesheet(self) -> str:
        return self.stylesheet

    def get_template(self) -> str:
        return self.stylesheet

    def get_stylesheet_directory(self) -> str:
        return str(self.dir)

    def get_stylesheet_directory_uri(self) -> str:
        return "/public_html"

    def get_template_directory(self) -> str:
        return str(self.dir)

    def get_template_directory_uri(self) -> str:
        return "/public_html"

    def is_block_theme(self) -> bool:
        return False

    def exists(self) -> bool:
        return False

    @property
    def name(self) -> str:
        return "Disabled"

    @property
    def version(self) -> str:
        return "0.0.0"

    @property
    def author(self) -> str:
        return ""

    @property
    def description(self) -> str:
        return ""


WP_Theme = WS_Theme
