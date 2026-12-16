"""
Workshop Settings & Bootstrapper (`ws_settings.py`).

Used to initialize core subsystems, database, and native Python plugins
(`ws_includes`, `ws_compat`).
"""

from pathlib import Path
import ws_config

WS_INC = "ws_includes"
WS_ADMIN_DIR = "ws_admin"
WS_COMPAT_DIR = "ws_compat"
ABSPATH = Path(__file__).resolve().parent

_bootstrapped = False


def bootstrap_workshop(force: bool = False) -> None:
    """Initialize Workshop core subsystems, database, and native Python plugins."""
    global _bootstrapped
    if _bootstrapped and not force:
        return

    from ws_includes.db import init_schema
    from ws_includes.hooks import do_action
    from ws_compat.plugin_engine import load_active_plugins

    # Ensure core content folders exist
    ws_config.WS_CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    ws_config.WS_PLUGINS_DIR.mkdir(parents=True, exist_ok=True)
    ws_config.WS_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

    # Initialize relational database tables if DB is already configured
    try:
        init_schema()
    except Exception:
        pass

    # Load active Workshop native Python plugins
    load_active_plugins()
    do_action("plugins_loaded")

    # Core initialized hook
    do_action("ws_loaded")
    _bootstrapped = True
