"""
Workshop Network Admin Controller (`ws_admin/network/admin.py`).
"""

from typing import Any
import ws_config
from ws_admin.templates import render_admin_shell
from ws_compat.plugin_engine import list_plugins
from ws_includes.db import get_option, wsdb
from ws_includes.formatting import esc_html


def handle_network_request(subpath: str, current_user: dict[str, Any]) -> tuple[int, str, str, dict[str, str]]:
    clean = subpath.strip("/").replace(".php", "") or "index"
    p = ws_config.WS_TABLE_PREFIX
    users_cnt = wsdb.get_var(f"SELECT COUNT(*) FROM {p}users") or 0
    posts_cnt = wsdb.get_var(f"SELECT COUNT(*) FROM {p}posts") or 0
    site_name = str(get_option("blogname", "Workshop"))
    site_url = str(get_option("siteurl", "http://localhost:3000"))

    body = f"""
    <div class="ws-page-header">
      <h1 class="ws-page-title">Workshop Network Admin ({esc_html(clean)})</h1>
      <a href="/ws-admin/" class="ws-btn">← Single Site Dashboard</a>
    </div>
    <div class="ws-tabs" style="flex-wrap:wrap;">
      <a href="/ws-admin/network/" class="ws-tab {'is-active' if clean == 'index' else ''}">Network Dashboard</a>
      <a href="/ws-admin/network/sites" class="ws-tab {'is-active' if clean == 'sites' else ''}">Sites</a>
      <a href="/ws-admin/network/users" class="ws-tab {'is-active' if clean == 'users' else ''}">Users ({users_cnt})</a>
      <a href="/ws-admin/network/plugins" class="ws-tab {'is-active' if clean == 'plugins' else ''}">Plugins ({len(list_plugins())})</a>
      <a href="/ws-admin/network/settings" class="ws-tab {'is-active' if clean == 'settings' else ''}">Settings</a>
    </div>
    <div class="ws-card">
      <h3 class="ws-card-title">Primary Network Site</h3>
      <p><strong>{esc_html(site_name)}</strong> · <span class="mono">{esc_html(site_url)}</span> · {posts_cnt} total database entries.</p>
      <p class="ws-muted">Workshop Multi-Site Workspace Administration active.</p>
    </div>
    """
    return 200, "text/html; charset=utf-8", render_admin_shell("Network Admin", "dashboard", body, current_user), {}
