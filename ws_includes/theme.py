"""
Asset Enqueue & Legacy Theme Stubs (`ws_includes/theme.py`).
"""

from typing import Any
from ws_includes.class_ws_theme import WS_Theme
from ws_includes.hooks import ws_enqueue_script as _ws_enqueue_script, ws_enqueue_style as _ws_enqueue_style

_theme_features: dict[str, Any] = {}


def wp_get_theme(stylesheet: str | None = None) -> WS_Theme:
    return WS_Theme(stylesheet or "")


def wp_get_themes() -> dict[str, WS_Theme]:
    return {}


def get_template_directory() -> str:
    return ""


def get_template_directory_uri() -> str:
    return ""


def get_stylesheet_directory() -> str:
    return ""


def get_stylesheet_directory_uri() -> str:
    return ""


def wp_enqueue_style(handle: str, src: str = "", deps: list[str] | None = None, ver: str | bool = False, media: str = "all") -> None:
    _ws_enqueue_style(handle, src, deps=deps, ver=ver, media=media)


def wp_register_style(handle: str, src: str, deps: list[str] | None = None, ver: str | bool = False, media: str = "all") -> None:
    _ws_enqueue_style(handle, src, deps=deps, ver=ver, media=media)


def wp_enqueue_script(handle: str, src: str = "", deps: list[str] | None = None, ver: str | bool = False, in_footer: bool = False) -> None:
    _ws_enqueue_script(handle, src, deps=deps, ver=ver, in_footer=in_footer)


def wp_register_script(handle: str, src: str, deps: list[str] | None = None, ver: str | bool = False, in_footer: bool = False) -> None:
    _ws_enqueue_script(handle, src, deps=deps, ver=ver, in_footer=in_footer)


def add_theme_support(feature: str, *args: Any) -> None:
    _theme_features[feature] = args[0] if args else True


def current_theme_supports(feature: str, *args: Any) -> bool:
    return feature in _theme_features


def get_theme_mod(name: str, default_val: Any = False) -> Any:
    return default_val


def set_theme_mod(name: str, value: Any) -> None:
    return None


def remove_theme_mod(name: str) -> None:
    return None
