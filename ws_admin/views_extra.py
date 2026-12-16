"""
Extended Workshop Admin Views (`ws_admin/views_extra.py`).
Implements Revisions, Scheduled Cron, and Links Manager.
"""

from typing import Any

import ws_config
from ws_admin.templates import render_admin_shell
from ws_includes.db import get_post_revisions, wsdb
from ws_includes.formatting import esc_attr, esc_html, esc_url, format_date
from ws_includes.hooks import ws_get_scheduled_events
from ws_includes.query import get_post_by_id


def view_revisions(post_id: int, user: dict[str, Any], notice: str, error: str) -> str:
    post = get_post_by_id(post_id)
    revs = get_post_revisions(post_id)
    rows = ""
    for r in revs:
        rows += f"""
        <tr>
          <td class="tabular-nums">#{r['ID']}</td>
          <td><strong>{esc_html(r['post_title'])}</strong></td>
          <td>{esc_html(r.get('author_name') or 'Admin')}</td>
          <td class="tabular-nums">{esc_html(format_date(r['post_date'], '%Y-%m-%d %H:%M'))}</td>
          <td><a href="/ws-admin/revision?post={post_id}&restore_rev={r['ID']}" class="ws-btn ws-btn-sm ws-btn-primary">Restore This Revision</a></td>
        </tr>
        """
    if not rows:
        rows = '<tr><td colspan="5" class="ws-muted" style="text-align:center;padding:24px;">No revisions recorded yet. Updating this item creates a revision snapshot automatically.</td></tr>'

    title = post["post_title"] if post else f"Post #{post_id}"
    menu_key = "pages" if (post and post["post_type"] == "page") else "posts"
    body = f"""
    <div class="ws-page-header">
      <h1 class="ws-page-title">Revisions: {esc_html(title)}</h1>
      <a href="/ws-admin/post?post={post_id}" class="ws-btn">← Back to Editor</a>
    </div>
    <div class="ws-table-wrap">
      <table class="ws-table">
        <thead><tr><th>Rev ID</th><th>Title Snapshot</th><th>Author</th><th>Saved At</th><th>Action</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
    """
    return render_admin_shell("Revisions", menu_key, body, user, notice, error)


def view_cron(user: dict[str, Any], notice: str, error: str) -> str:
    events = ws_get_scheduled_events()
    rows = "".join(
        f'<tr><td class="mono"><strong>{esc_html(e["hook"])}</strong></td>'
        f'<td>{esc_html(e["recurrence"])}</td>'
        f'<td class="tabular-nums">{e.get("last_run", 0)}</td>'
        f'<td><a href="/ws-admin/cron?run={esc_attr(e["hook"])}" class="ws-btn ws-btn-sm">Run Now</a></td></tr>'
        for e in events
    )
    body = f"""
    <div class="ws-page-header">
      <h1 class="ws-page-title">Workshop Cron Events</h1>
      <a href="/ws-admin/cron?run_all=1" class="ws-btn ws-btn-primary">Run Due Jobs</a>
    </div>
    <div class="ws-table-wrap">
      <table class="ws-table">
        <thead><tr><th>Hook Name</th><th>Schedule</th><th>Last Run (Epoch)</th><th>Action</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
    """
    return render_admin_shell("Scheduled Cron", "tools", body, user, notice, error, active_submenu="cron")


def view_links_manager(user: dict[str, Any], notice: str, error: str) -> str:
    p = ws_config.WS_TABLE_PREFIX
    links = wsdb.query(f"SELECT * FROM {p}links ORDER BY link_id DESC")
    rows = "".join(
        f'<tr><td><strong><a href="{esc_url(lk["link_url"])}" target="_blank">{esc_html(lk["link_name"])}</a></strong>'
        f'<div class="ws-row-actions"><a href="/ws-admin/link-manager?delete={lk["link_id"]}" style="color:#dc2626;">Delete</a></div></td>'
        f'<td class="mono">{esc_html(lk["link_url"])}</td><td>{esc_html(lk["link_description"])}</td></tr>'
        for lk in links
    )
    if not rows:
        rows = '<tr><td colspan="3" class="ws-muted" style="text-align:center;padding:20px;">No links added yet.</td></tr>'
    body = f"""
    <div class="ws-page-header"><h1 class="ws-page-title">Links Manager</h1></div>
    <div style="display:grid;grid-template-columns:320px minmax(0,1fr);gap:20px;align-items:start;">
      <div class="ws-card">
        <h3 class="ws-card-title">Add New Link</h3>
        <form method="post" action="/ws-admin/link-manager">
          <div class="ws-field"><label class="ws-label">Name</label><input class="ws-input" type="text" name="link_name" required /></div>
          <div class="ws-field"><label class="ws-label">Web Address (URL)</label><input class="ws-input mono" type="url" name="link_url" placeholder="https://example.org" required /></div>
          <div class="ws-field"><label class="ws-label">Description</label><input class="ws-input" type="text" name="link_description" /></div>
          <button type="submit" class="ws-btn ws-btn-primary">Add Link</button>
        </form>
      </div>
      <div class="ws-table-wrap">
        <table class="ws-table">
          <thead><tr><th>Name</th><th>URL</th><th>Description</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
    </div>
    """
    return render_admin_shell("Links Manager", "tools", body, user, notice, error, active_submenu="links")
