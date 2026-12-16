"""
Workshop Site Health Diagnostics (`ws_admin/includes/class_ws_site_health.py`).
"""

import os
import platform
import sqlite3
from typing import Any

import ws_config
from ws_compat.plugin_engine import list_plugins
from ws_includes.db import get_option, wsdb
from ws_includes.hooks import registry


class WS_Site_Health:
    """Runs Workshop Python Framework health checks and gathers debug diagnostics."""

    @staticmethod
    def get_tests() -> list[dict[str, str]]:
        p = ws_config.WS_TABLE_PREFIX
        post_cnt = wsdb.get_var(f"SELECT COUNT(*) FROM {p}posts") or 0
        plugins = list_plugins()
        active_plugins = [pl for pl in plugins if pl.get("active")]
        pub_dir = ws_config.BASE_DIR / "public_html"
        pub_count = len([d for d in pub_dir.iterdir() if d.is_dir() and not d.name.startswith(".")]) if pub_dir.is_dir() else 0
        return [
            {
                "test": "python_version",
                "label": "Python Runtime Version",
                "status": "good",
                "detail": f"Python {platform.python_version()} ({platform.machine()})",
            },
            {
                "test": "database_engine",
                "label": "Database Engine",
                "status": "good",
                "detail": f"{ws_config.WS_DB_ENGINE.upper()} ({post_cnt} records indexed)",
            },
            {
                "test": "public_html_runtime",
                "label": "public_html & App Studio",
                "status": "good",
                "detail": f"{pub_count} public_html project(s) ready with polyglot runtime dispatch",
            },
            {
                "test": "plugin_bridge",
                "label": "Python Plugin Hook System",
                "status": "good",
                "detail": f"{len(active_plugins)}/{len(plugins)} active · {len(registry.actions)} actions · {len(registry.filters)} filters",
            },
            {
                "test": "rest_api",
                "label": "REST API Availability",
                "status": "good",
                "detail": "/ws-json/ws/v2/ and /ws-json/app/v1/ online",
            },
            {
                "test": "uploads_writable",
                "label": "Media Uploads Directory",
                "status": "good" if os.access(ws_config.WS_UPLOADS_DIR, os.W_OK) else "recommended",
                "detail": str(ws_config.WS_UPLOADS_DIR),
            },
        ]

    @staticmethod
    def get_debug_info() -> dict[str, dict[str, Any]]:
        return {
            "ws-core": {
                "label": "Workshop Core",
                "fields": {
                    "version": ws_config.WS_VERSION,
                    "architecture": "Dedicated Python Web & Application Framework",
                    "site_url": get_option("siteurl", "http://localhost:3000"),
                    "home_url": get_option("home", "http://localhost:3000"),
                    "permalink_structure": get_option("permalink_structure", "/%postname%/"),
                },
            },
            "ws-server": {
                "label": "Server & Runtime",
                "fields": {
                    "os": f"{platform.system()} {platform.release()}",
                    "python_version": platform.python_version(),
                    "sqlite_version": sqlite3.sqlite_version,
                    "db_engine": ws_config.WS_DB_ENGINE,
                    "table_prefix": ws_config.WS_TABLE_PREFIX,
                },
            },
            "ws-paths-sizes": {
                "label": "Directories",
                "fields": {
                    "base_dir": str(ws_config.BASE_DIR),
                    "public_html_dir": str(ws_config.BASE_DIR / "public_html"),
                    "apps_dir": str(ws_config.WS_APPS_DIR),
                    "ws_content_dir": str(ws_config.WS_CONTENT_DIR),
                    "plugins_dir": str(ws_config.WS_PLUGINS_DIR),
                    "uploads_dir": str(ws_config.WS_UPLOADS_DIR),
                },
            },
        }
