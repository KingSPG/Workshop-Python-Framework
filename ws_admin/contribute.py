"""
Workshop Contribute Screen (`ws_admin/contribute.py`).
"""

from typing import Any
from ws_admin.templates import render_admin_shell


def handle_contribute(current_user: dict[str, Any]) -> tuple[int, str, str, dict[str, str]]:
    body = """
    <div class="ws-page-header"><h1 class="ws-page-title">Get Involved with Workshop</h1></div>
    <div class="ws-tabs">
      <a href="/ws-admin/about" class="ws-tab">About</a>
      <a href="/ws-admin/credits" class="ws-tab">Credits</a>
      <a href="/ws-admin/freedoms" class="ws-tab">Freedoms</a>
      <a href="/ws-admin/privacy" class="ws-tab">Privacy</a>
      <a href="/ws-admin/contribute" class="ws-tab is-active">Contribute</a>
    </div>
    <div class="ws-card" style="max-width:780px;">
      <h3 class="ws-card-title">Build Python Plugins, public_html Projects &amp; Core Modules</h3>
      <p>Workshop welcomes Python engineers, backend architects, and full-stack builders. Drop web projects into <code>public_html/</code> and Python plugins into <code>ws-content/plugins/</code>.</p>
    </div>
    """
    return 200, "text/html; charset=utf-8", render_admin_shell("Contribute", "dashboard", body, current_user, active_submenu="about"), {}
