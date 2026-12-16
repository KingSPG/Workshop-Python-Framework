"""
Default Public Web Root Application for Workshop (`public_html/workshop-framework/app.py`).
Served dynamically at `/` via `project_root` mode in `public_html`.
Renders the Python Framework showcase directly from Python using live Workshop
telemetry, 6-engine SQL dialect metadata, polyglot runtimes, plugins, and apps,
and serves `/api/framework-status` and `/api/framework-demo`.
"""

from __future__ import annotations

import hashlib
import html
import json
import platform
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import ws_config
from ws_compat.framework_bridge import list_app_api_keys, list_collections, list_mounted_apps, list_webhooks
from ws_compat.plugin_engine import list_plugins
from ws_compat.public_html_runtime import list_managed_services
from ws_includes.db import get_option, wsdb
from ws_includes.db_dialects import SUPPORTED_DATABASES, is_driver_available
from ws_includes.db_manager import get_database_stats
from ws_includes.hooks import registry


def _esc(val: Any) -> str:
    return html.escape(str(val or ""), quote=True)


def _collect_live_status() -> dict[str, Any]:
    p = ws_config.WS_TABLE_PREFIX
    try:
        db_stats = get_database_stats()
    except Exception:
        db_stats = {
            "engine": ws_config.WS_DB_ENGINE,
            "server_version": ws_config.WS_DB_ENGINE,
            "storage_size": "-",
            "table_count": 0,
            "total_rows": 0,
        }

    try:
        plugins = list_plugins()
    except Exception:
        plugins = []

    try:
        mounted_apps = list_mounted_apps()
    except Exception:
        mounted_apps = []

    try:
        collections = list_collections()
    except Exception:
        collections = []

    try:
        api_keys = list_app_api_keys()
    except Exception:
        api_keys = []

    try:
        webhooks = list_webhooks()
    except Exception:
        webhooks = []

    try:
        from ws_admin.views_public_html import get_public_html_settings, list_public_html_projects

        pub_cfg = get_public_html_settings()
        pub_projects = list_public_html_projects()
    except Exception:
        pub_cfg = {"serving_mode": "project_root", "default_project": "workshop-framework", "domain_bindings": []}
        pub_projects = []

    try:
        managed_services = list_managed_services()
    except Exception:
        managed_services = []

    try:
        posts_count = int(wsdb.get_var(f"SELECT COUNT(*) FROM {p}posts WHERE post_type='post' AND post_status='publish'") or 0)
        pages_count = int(wsdb.get_var(f"SELECT COUNT(*) FROM {p}posts WHERE post_type='page' AND post_status='publish'") or 0)
        users_count = int(wsdb.get_var(f"SELECT COUNT(*) FROM {p}users") or 0)
    except Exception:
        posts_count = pages_count = users_count = 0

    active_engine_key = str(ws_config.WS_DB_ENGINE or "sqlite").strip().lower()
    all_drivers = [
        {
            "key": k,
            "label": m["label"],
            "driver": m["driver"],
            "default_port": int(m.get("default_port", 0) or 0),
            "needs_network": bool(m.get("needs_network", True)),
            "badge": str(m.get("badge") or ""),
            "description": str(m.get("description") or ""),
            "ready": is_driver_available(k),
            "is_active": k == active_engine_key,
        }
        for k, m in SUPPORTED_DATABASES.items()
    ]
    ready_drivers = [d for d in all_drivers if d["ready"]]

    detected_runtimes = [
        lbl
        for lbl, cmd in (
            ("Python 3", "python3"),
            ("Node.js", "node"),
            ("Bun / TypeScript", "bun"),
            ("PHP", "php"),
            ("C / C++ (GCC)", "gcc"),
            ("Go", "go"),
            ("Rust", "rustc"),
            ("Ruby", "ruby"),
        )
        if shutil.which(cmd)
    ]

    sec_cfg = get_option("ws_security_settings", {})
    if not isinstance(sec_cfg, dict):
        sec_cfg = {}

    return {
        "ok": True,
        "framework": "Workshop",
        "version": ws_config.WS_VERSION,
        "python_version": platform.python_version(),
        "os": f"{platform.system()} {platform.machine()}",
        "site_title": str(get_option("blogname", "Workshop") or "Workshop"),
        "serving_mode": str(pub_cfg.get("serving_mode") or "project_root"),
        "default_project": str(pub_cfg.get("default_project") or "workshop-framework"),
        "database": {
            "active_key": active_engine_key,
            "engine": str(db_stats.get("engine", ws_config.WS_DB_ENGINE)).upper(),
            "server_version": db_stats.get("server_version", "-"),
            "storage_size": db_stats.get("storage_size", "-"),
            "table_count": int(db_stats.get("table_count", 0) or 0),
            "total_rows": int(db_stats.get("total_rows", 0) or 0),
            "ready_drivers": len(ready_drivers),
            "total_drivers": len(SUPPORTED_DATABASES),
            "drivers": ready_drivers,
            "all_engines": all_drivers,
        },
        "metrics": {
            "public_html_projects": len(pub_projects),
            "domain_bindings": len(pub_cfg.get("domain_bindings") or []),
            "studio_apps": len(mounted_apps),
            "baas_collections": len(collections),
            "api_keys": len(api_keys),
            "webhooks": len(webhooks),
            "active_plugins": sum(1 for pl in plugins if pl.get("active")),
            "total_plugins": len(plugins),
            "registered_actions": len(registry.actions),
            "registered_filters": len(registry.filters),
            "shortcodes": len(registry.shortcodes),
            "published_posts": posts_count,
            "published_pages": pages_count,
            "users": users_count,
            "managed_services": len(managed_services),
        },
        "projects_preview": [
            {
                "name": pr.get("name"),
                "url": pr.get("url"),
                "size_kb": pr.get("size_kb"),
                "is_dir": bool(pr.get("is_dir", True)),
            }
            for pr in pub_projects[:6]
        ],
        "apps_preview": [
            {
                "slug": ap.get("slug"),
                "name": ap.get("name"),
                "stack": ap.get("stack", "python"),
                "route": f"/apps/{ap.get('slug')}/",
            }
            for ap in mounted_apps[:5]
        ],
        "plugins_preview": [
            {"name": pl.get("name"), "active": bool(pl.get("active"))}
            for pl in plugins[:5]
        ],
        "runtimes": detected_runtimes,
        "security": {
            "waf_enabled": bool(sec_cfg.get("waf_enabled", True)),
            "firewall_mode": str(sec_cfg.get("firewall_mode") or "paranoid"),
        },
        "server_time_utc": datetime.now(timezone.utc).isoformat(),
    }


def _run_interactive_demo(ctx: dict[str, Any]) -> dict[str, Any]:
    t0 = time.perf_counter()
    form = ctx.get("form") or {}
    op = str(form.get("operation") or form.get("op") or "context").strip().lower()
    payload = str(form.get("payload") or "Workshop Python Web Request").strip()[:400]
    p = ws_config.WS_TABLE_PREFIX

    result: dict[str, Any] = {
        "ok": True,
        "operation": op,
        "handler": "public_html/workshop-framework/app.py::handle_request",
        "python_version": platform.python_version(),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }

    if op == "database":
        try:
            stats = get_database_stats()
            recent = wsdb.query(f"SELECT ID, post_title, post_type, post_status FROM {p}posts ORDER BY ID DESC LIMIT 4")
            result["data"] = {
                "active_engine": str(stats.get("engine", ws_config.WS_DB_ENGINE)).upper(),
                "server_version": stats.get("server_version", "-"),
                "table_count": stats.get("table_count", 0),
                "total_rows": stats.get("total_rows", 0),
                "storage_size": stats.get("storage_size", "-"),
                "supported_engines": [
                    {
                        "key": k,
                        "label": m["label"],
                        "driver": m["driver"],
                        "default_port": m.get("default_port", 0),
                        "driver_ready": is_driver_available(k),
                    }
                    for k, m in SUPPORTED_DATABASES.items()
                ],
                "recent_entities": [
                    {
                        "id": r.get("ID"),
                        "title": r.get("post_title"),
                        "type": r.get("post_type"),
                        "status": r.get("post_status"),
                    }
                    for r in (recent or [])
                ],
            }
        except Exception as exc:
            result["data"] = {"error": str(exc)}
    elif op == "hooks":
        try:
            plugins = [
                {"name": pl.get("name"), "file": pl.get("file"), "active": bool(pl.get("active"))}
                for pl in list_plugins()
            ]
        except Exception:
            plugins = []
        result["data"] = {
            "registered_actions": sorted(list(registry.actions.keys()))[:12],
            "registered_filters": sorted(list(registry.filters.keys()))[:12],
            "registered_shortcodes": sorted(list(registry.shortcodes.keys())),
            "plugins": plugins,
        }
    elif op == "architecture":
        ready = [
            f"{m['label']} ({m['driver']})"
            for k, m in SUPPORTED_DATABASES.items()
            if is_driver_available(k)
        ]
        all_supported = [f"{m['label']} ({m['driver']})" for m in SUPPORTED_DATABASES.values()]
        result["data"] = {
            "framework": "Workshop Dedicated Python Web & Application Framework",
            "entry_points": [
                "manage.py (CLI runserver / migrate / check)",
                "workshop/urls.py (HTTP/WSGI Request Dispatcher)",
                "public_html/<project>/app.py (Project Handler)",
            ],
            "all_6_supported_databases": all_supported,
            "ready_database_drivers": ready,
            "api_surfaces": [
                "/ws-json/ws/v2/ (Content & Site REST API)",
                "/ws-json/app/v1/<collection> (BaaS Data Models CRUD)",
                "/apps/<slug>/ (App Studio MVC & Blueprints)",
            ],
            "packaging_and_edge": [
                "Desktop/windows, Desktop/macos, Desktop/linux",
                "Tunnel/tunnel_manager.py (Cloudflare / ngrok / SSH HTTPS)",
            ],
        }
    else:
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        result["data"] = {
            "echo": payload,
            "sha256": digest,
            "byte_length": len(payload.encode("utf-8")),
            "request_method": ctx.get("method", "POST"),
            "subpath": ctx.get("subpath", "/api/framework-demo"),
            "active_routes": [
                "/",
                "/api/framework-status",
                "/api/framework-demo",
                "/ws-admin/",
                "/ws-json/ws/v2/",
                "/ws-json/app/v1/<collection>",
                "/apps/<slug>/",
            ],
        }

    result["elapsed_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)
    return result


def _load_showcase_css() -> str:
    try:
        return Path(__file__).with_name("styles.css").read_text(encoding="utf-8")
    except Exception:
        return ""


def _render_showcase_html(base_prefix: str = "") -> str:
    status = _collect_live_status()
    db = status["database"]
    m = status["metrics"]
    sec = status["security"]
    runtimes = status["runtimes"]
    all_engines = db["all_engines"]
    css_text = _load_showcase_css()
    waf_label = f"WAF Active ({sec['firewall_mode']})" if sec["waf_enabled"] else "WAF Paused"

    # 6 real Workshop database cards (interactive dialect switcher)
    engine_cards_html = "".join(
        f"""
        <button type="button" class="db-engine-card {'is-active-db is-selected-db' if eng['is_active'] else ''}" data-engine="{_esc(eng['key'])}">
          <div>
            <div class="db-engine-top">
              <div class="db-engine-title">{_esc(eng['label'])}</div>
              <span class="{'state-ready' if eng['is_active'] else ('state-ready' if eng['ready'] else 'state-avail')}">
                {'Active Now' if eng['is_active'] else ('Driver Ready' if eng['ready'] else 'Selectable')}
              </span>
            </div>
            <div class="db-engine-meta">
              <span class="mono">Driver: {_esc(eng['driver'])}</span>
              <span aria-hidden="true">&middot;</span>
              <span class="tabular">{'Port ' + str(eng['default_port']) if eng['default_port'] > 0 else 'Local File DB'}</span>
              <span aria-hidden="true">&middot;</span>
              <span>{_esc(eng['badge'])}</span>
            </div>
          </div>
          <p class="db-engine-desc">{_esc(eng['description'])}</p>
        </button>
        """
        for eng in all_engines
    )

    # 8 subsystems (matching the clean 2-col x 4-row grid in the target design)
    subsystems = [
        ("01", "sq-blue", "public_html Portal & Hosting", "Folder-isolated projects, cPanel file manager, inline editor & domain bindings.", "/ws-admin/public-html", "Open Portal", '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z" stroke="currentColor" stroke-width="1.9" fill="none"/>'),
        ("02", "sq-indigo", "Polyglot Engine & Supervisor", "Run Python WSGI, Node.js, Bun/TS, PHP, Go, C/C++, Rust & Ruby processes.", "/ws-admin/public-html?tab=runtime", "Manage Engine", '<polyline points="8 8 4 12 8 16" stroke="currentColor" stroke-width="2" fill="none"/><polyline points="16 8 20 12 16 16" stroke="currentColor" stroke-width="2" fill="none"/>'),
        ("03", "sq-cyan", "App Studio & 1-Click Blueprints", "Mount multi-tenant SaaS templates & MVC apps cleanly at /apps/<slug>/.", "/ws-admin/app-studio", "Open App Studio", '<rect x="4" y="4" width="16" height="16" rx="3" stroke="currentColor" stroke-width="1.9" fill="none"/><path d="M9 9l3 3-3 3M13 15h3" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>'),
        ("04", "sq-amber", "Dynamic BaaS Models & Keys", "Auto-generate /ws-json/app/v1/* CRUD APIs, Bearer keys & event webhooks.", "/ws-admin/baas-models", "Manage Keys", '<circle cx="8" cy="15" r="4" stroke="currentColor" stroke-width="1.9" fill="none"/><path d="m11 12 8.5-8.5M16 7l2.5 2.5" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>'),
        ("05", "sq-emerald", "6-Engine Database & SQL Studio", "Switch cleanly across SQLite, MySQL, MariaDB, PostgreSQL, MSSQL & Oracle.", "/ws-admin/database", "Open SQL Studio", '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8" stroke="currentColor" stroke-width="1.9" fill="none"/><path d="M4.5 5.5v13c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-13" stroke="currentColor" stroke-width="1.9" fill="none"/>'),
        ("06", "sq-blue", "Native Python Plugin & Hook System", "Extend core actions, filters & shortcodes cleanly in Python via ws_includes.hooks.", "/ws-admin/plugins", "Manage Plugins", '<path d="M9 3v4M15 3v4M6 7h12v4a6 6 0 0 1-12 0zM12 17v4" stroke="currentColor" stroke-width="1.9" fill="none" stroke-linecap="round"/>'),
        ("07", "sq-rose", "Enterprise Security Shield (WAF)", "Blocks SQLi, XSS, path traversal & .env leaks with PBKDF2-SHA256 & RBAC.", "/ws-admin/security", "Security Center", '<path d="M12 3 4 6.5v5.2c0 5.1 3.4 9.1 8 10.3 4.6-1.2 8-5.2 8-10.3V6.5z" stroke="currentColor" stroke-width="1.9" fill="none"/>'),
        ("08", "sq-indigo", "Desktop OS Packager & HTTPS Tunnel", "Build Windows .exe, macOS .dmg, Linux .AppImage & Cloudflare HTTPS tunnels.", "/ws-admin/app-builder", "Package Tools", '<rect x="5" y="2.5" width="14" height="19" rx="2.5" stroke="currentColor" stroke-width="1.9" fill="none"/><path d="M10 18h4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>'),
    ]

    subsystems_html = "".join(
        f"""
        <a href="{_esc(href)}" class="subsystem-item">
          <div class="subsystem-left">
            <span class="subsystem-num tabular">{num}</span>
            <span class="squircle-icon {cls}">
              <svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true">{svg_inner}</svg>
            </span>
            <div style="min-width:0;">
              <div class="subsystem-title">{_esc(title)}</div>
              <div class="subsystem-desc">{_esc(desc)}</div>
            </div>
          </div>
          <span class="subsystem-cta">{_esc(cta)} &rarr;</span>
        </a>
        """
        for num, cls, title, desc, href, cta, svg_inner in subsystems
    )

    runtime_pills_html = "".join(
        f"""
        <div class="runtime-item">
          <span>{_esc(lbl)}</span>
          <span class="runtime-state {'state-ready' if lbl in runtimes else 'state-avail'}">
            {'(' + ('Detected' if lbl in runtimes else 'Supported') + ')'}
          </span>
        </div>
        """
        for lbl in (
            "Python 3",
            "Node.js",
            "Bun / TypeScript",
            "PHP",
            "C / C++ (GCC)",
            "Go",
            "Rust",
            "Ruby",
        )
    )

    # Pre-rendered real JSON payload for live Workspace preview JS
    workspace_payload = json.dumps(
        {
            "version": status["version"],
            "python_version": status["python_version"],
            "os": status["os"],
            "db": {
                "engine": db["engine"],
                "server_version": db["server_version"],
                "table_count": db["table_count"],
                "total_rows": db["total_rows"],
                "storage_size": db["storage_size"],
                "all_engines": [
                    {
                        "key": e["key"],
                        "label": e["label"],
                        "driver": e["driver"],
                        "port": e["default_port"],
                        "badge": e["badge"],
                        "is_active": e["is_active"],
                        "ready": e["ready"],
                    }
                    for e in all_engines
                ],
            },
            "metrics": m,
            "projects": status["projects_preview"],
            "apps": status["apps_preview"],
            "plugins": status["plugins_preview"],
            "runtimes": runtimes,
            "security": sec,
        }
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Workshop — Dedicated Python Web &amp; Application Framework</title>
  <meta name="description" content="Workshop is a dedicated Python framework for dynamic web apps, SaaS platforms, isolated public_html hosting, BaaS REST APIs, and 6-engine SQL databases (SQLite, MySQL, MariaDB, PostgreSQL, MSSQL, Oracle)." />
  <link rel="icon" type="image/png" href="/public/assets/aistudio/workshop_ms_8a71a585.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,700&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet" />
  <style>{css_text}</style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <a href="/" class="brand-mark">
        <img src="/public/assets/aistudio/workshop_ms_8a71a585.png" alt="Workshop" width="28" height="28" referrerpolicy="no-referrer" />
        <span>Workshop</span>
      </a>
      <nav class="nav-links" aria-label="Primary Navigation">
        <a href="#solutions">Solutions</a>
        <a href="#subsystems">Facilities</a>
        <a href="#databases">Databases</a>
        <a href="#workspace">Workspace</a>
        <a href="#live-runtime">Live Sandbox</a>
      </nav>
      <a href="/ws-admin/" class="btn btn-topbar">Admin Console &rarr;</a>
    </div>
  </header>

  <main>
    <div class="hero-backdrop">
      <section class="hero">
        <div class="container hero-grid">
          <div class="hero-animate">
            <p class="hero-kicker tabular">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>
              <span>Workshop {_esc(status['version'])} &middot; Python {_esc(status['python_version'])} &middot; 6-Engine SQL</span>
            </p>
            <h1 class="hero-title">
              A dedicated <span class="hero-highlight">Python</span> framework for web or mobile apps, SaaS, software and APIs.
            </h1>
            <p class="hero-lead">
              One cohesive Python control plane for building dynamic websites, multi-tenant SaaS software, headless REST APIs, isolated <code>public_html</code> virtual hosts, desktop installers, and portable 6-engine SQL databases.
            </p>
            <div class="hero-actions">
              <a href="/ws-admin/" class="btn btn-primary">Open Admin Console &rarr;</a>
              <a href="#live-runtime" class="btn btn-secondary">View Live Python Sandbox</a>
            </div>
            <div class="hero-meta-row">
              <p class="hero-meta-line tabular" id="hero-meta-line">
                Active root: public_html/{_esc(status['default_project'])} &middot; Active DB: {_esc(db['server_version'])} ({db['table_count']} tables) &middot; Founder: Delowar Hossen
              </p>
              <button type="button" class="sync-live-btn tabular" id="sync-telemetry-btn" title="Fetch live state from /api/framework-status">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>
                <span id="sync-telemetry-lbl">Sync Live Telemetry</span>
              </button>
            </div>
          </div>

          <div class="code-window hero-animate" style="animation-delay:80ms;" aria-label="Interactive Workshop Python Code">
            <div class="code-chrome">
              <div class="chrome-dots" aria-hidden="true"><span></span><span></span><span></span></div>
              <div class="code-tabs" role="tablist">
                <button type="button" class="tab-btn is-active" data-tab="handler">app.py</button>
                <button type="button" class="tab-btn" data-tab="database">db_dialects.py</button>
                <button type="button" class="tab-btn" data-tab="baas">baas_api.py</button>
                <button type="button" class="tab-btn" data-tab="hooks">hooks.py</button>
              </div>
              <span style="font-size:11.5px;color:#34d399;font-weight:600;white-space:nowrap;">Python {_esc(status['python_version'])}</span>
            </div>
            <div class="code-body-wrap">
              <div class="code-body mono" id="code-display"></div>
            </div>
            <div class="code-footer">
              <span id="code-caption">Native public_html request handler</span>
              <div style="display:flex;align-items:center;gap:8px;flex-shrink:0;">
                <code class="mono" id="code-path" style="color:#7dd3fc;">public_html/workshop-framework/app.py</code>
                <button type="button" class="copy-btn" id="run-code-btn">Run</button>
                <button type="button" class="copy-btn" id="copy-code-btn">Copy</button>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="quick-strip-wrap" aria-label="Live Runtime Summary">
        <div class="container quick-strip">
          <a href="#live-runtime" class="quick-card">
            <span class="squircle-icon sq-blue">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>
            </span>
            <div>
              <div class="quick-title tabular">Python {_esc(status['python_version'])}</div>
              <div class="quick-sub" id="kpi-runtimes-sub">{_esc(status['os'])} &middot; {len(runtimes)} Runtimes</div>
            </div>
          </a>
          <a href="#databases" class="quick-card">
            <span class="squircle-icon sq-indigo">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v13c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-13"/></svg>
            </span>
            <div>
              <div class="quick-title tabular" id="kpi-db-title">6 SQL Engines &middot; {_esc(db['engine'])}</div>
              <div class="quick-sub">SQLite, MySQL, MariaDB, Postgres, MSSQL, Oracle</div>
            </div>
          </a>
          <a href="#workspace" class="quick-card">
            <span class="squircle-icon sq-emerald">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="8" rx="2"/><rect x="3" y="13" width="8" height="8" rx="2"/><rect x="13" y="13" width="8" height="8" rx="2"/></svg>
            </span>
            <div>
              <div class="quick-title tabular" id="kpi-sites-title">{m['public_html_projects']} Sites &middot; {m['studio_apps']} Apps</div>
              <div class="quick-sub" id="kpi-sites-sub">{m['baas_collections']} BaaS Model &middot; {db['table_count']} Tables</div>
            </div>
          </a>
          <a href="#subsystems" class="quick-card">
            <span class="squircle-icon sq-amber">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3 4 6.5v5.2c0 5.1 3.4 9.1 8 10.3 4.6-1.2 8-5.2 8-10.3V6.5z"/></svg>
            </span>
            <div>
              <div class="quick-title tabular" id="kpi-plugins-title">{m['active_plugins']} Active Plugins</div>
              <div class="quick-sub" id="kpi-plugins-sub">{m['registered_actions']} Actions &middot; {_esc(waf_label)}</div>
            </div>
          </a>
        </div>
      </section>
    </div>

    <section id="solutions" class="band">
      <div class="container">
        <div class="band-head">
          <div>
            <div class="band-accent-line"></div>
            <h2 class="band-title">From dynamic Python portals to multi-tenant client hosting and headless backends.</h2>
          </div>
          <p class="band-sub">
            Every core capability runs natively inside Workshop without stitching external frameworks together.
          </p>
        </div>

        <div class="filter-bar" role="group" aria-label="Filter Platform Solutions">
          <button type="button" class="filter-tab is-active" data-filter="all">All Capabilities</button>
          <button type="button" class="filter-tab" data-filter="saas">Web &amp; SaaS</button>
          <button type="button" class="filter-tab" data-filter="api">APIs &amp; BaaS</button>
          <button type="button" class="filter-tab" data-filter="hosting">Hosting &amp; Virtual Hosts</button>
          <button type="button" class="filter-tab" data-filter="desktop">Desktop &amp; Tunnels</button>
        </div>

        <div class="cap-grid-4 reveal-ready">
          <a href="/ws-admin/app-studio" class="cap-card" data-group="saas">
            <div>
              <span class="squircle-icon sq-blue">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M9 10v10"/></svg>
              </span>
              <h3>Full-Stack Python Portals &amp; SaaS</h3>
              <p>Deploy App Studio blueprints at <code>/apps/&lt;slug&gt;/</code> with RBAC, PBKDF2-SHA256 auth &amp; multi-tenant isolation.</p>
            </div>
            <div class="cap-card-foot">
              <span class="mono">/ws-admin/app-studio</span>
              <span class="cap-arrow" aria-hidden="true">&rarr;</span>
            </div>
          </a>

          <a href="/ws-admin/baas-models" class="cap-card" data-group="api">
            <div>
              <span class="squircle-icon sq-indigo">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
              </span>
              <h3>Instant Collection &amp; REST APIs</h3>
              <p>Auto-publish <code>/ws-json/ws/v2/</code> and BaaS <code>/ws-json/app/v1/*</code> CRUD APIs with Bearer keys &amp; webhooks.</p>
            </div>
            <div class="cap-card-foot">
              <span class="mono">/ws-json/app/v1/*</span>
              <span class="cap-arrow" aria-hidden="true">&rarr;</span>
            </div>
          </a>

          <a href="/ws-admin/public-html" class="cap-card" data-group="hosting">
            <div>
              <span class="squircle-icon sq-emerald">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M3.6 9h16.8M3.6 15h16.8M12 3a13 13 0 0 1 0 18"/></svg>
              </span>
              <h3>Custom Domain Virtual Hosts</h3>
              <p>Host isolated folders inside <code>public_html</code> with cPanel File Manager, ZIP tools, and domain routing.</p>
            </div>
            <div class="cap-card-foot">
              <span class="mono">/ws-admin/public-html</span>
              <span class="cap-arrow" aria-hidden="true">&rarr;</span>
            </div>
          </a>

          <a href="/ws-admin/app-builder" class="cap-card" data-group="desktop">
            <div>
              <span class="squircle-icon sq-amber">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg>
              </span>
              <h3>Desktop Installers &amp; Edge Tunnel</h3>
              <p>Package standalone Windows <code>.exe</code>, macOS <code>.dmg</code>, and Linux <code>.AppImage</code> or share over Cloudflare HTTPS.</p>
            </div>
            <div class="cap-card-foot">
              <span class="mono">/ws-admin/app-builder</span>
              <span class="cap-arrow" aria-hidden="true">&rarr;</span>
            </div>
          </a>
        </div>
      </div>
    </section>

    <section id="subsystems" class="band band-tinted">
      <div class="container">
        <div class="band-head">
          <div>
            <div class="band-accent-line"></div>
            <h2 class="band-title">Eight integrated subsystems built into the Workshop control plane.</h2>
          </div>
          <p class="band-sub">
            Every subsystem runs cleanly out of a single Python server with zero external orchestration required.
          </p>
        </div>

        <div class="subsystems-grid reveal-ready">
          {subsystems_html}
        </div>
      </div>
    </section>

    <section id="databases" class="band">
      <div class="container">
        <div class="band-head">
          <div>
            <div class="band-accent-line"></div>
            <h2 class="band-title">Six portable SQL database engines &amp; polyglot runtime matrix.</h2>
          </div>
          <p class="band-sub tabular">
            Currently active: <strong>{_esc(db['server_version'])}</strong> &middot; {db['table_count']} schema tables &middot; {db['total_rows']} rows ({_esc(db['storage_size'])}).
          </p>
        </div>

        <div class="db-grid-6 reveal-ready">
          {engine_cards_html}
        </div>

        <div class="db-inspector" id="db-inspector" aria-live="polite">
          <div>
            <div class="db-inspector-lbl" id="db-insp-name">Selected Engine &middot; DSN String</div>
            <div class="db-inspector-code mono" id="db-insp-dsn">sqlite:///ws-content/workshop.sqlite</div>
          </div>
          <div>
            <div class="db-inspector-lbl">Generated Dialect Syntax</div>
            <div class="db-inspector-code mono" id="db-insp-sql">INSERT ... ON CONFLICT(option_name) DO UPDATE SET option_value = excluded.option_value</div>
          </div>
          <button type="button" class="btn btn-primary" style="padding:8px 14px;font-size:12.5px;" id="test-db-playground-btn">
            Query in Playground &rarr;
          </button>
        </div>

        <div class="runtime-strip reveal-ready">
          <div style="font-size:13.5px;font-weight:700;color:var(--ink);white-space:nowrap;">
            Polyglot <code>public_html</code> Runtimes:
          </div>
          <div class="runtime-list">
            {runtime_pills_html}
          </div>
          <a href="/ws-admin/database" class="subsystem-cta">Open 6-Engine SQL Studio &rarr;</a>
        </div>
      </div>
    </section>

    <section id="workspace" class="band band-tinted">
      <div class="container">
        <div class="band-head">
          <div>
            <div class="band-accent-line"></div>
            <h2 class="band-title">Inspect every administrative workspace built in Python.</h2>
          </div>
          <p class="band-sub">
            Live workspace previews rendered directly from Workshop's current database, apps, and hosting configuration.
          </p>
        </div>

        <div class="tour-grid reveal-ready">
          <div class="tour-list" role="tablist" aria-label="Workspace Screens">
            <button type="button" class="tour-btn is-active" data-view="overview">
              <div class="tour-btn-left">
                <span class="squircle-icon sq-blue" style="width:36px;height:36px;">
                  <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="8" height="10" rx="2"/><rect x="13" y="3" width="8" height="6" rx="2"/><rect x="13" y="11" width="8" height="10" rx="2"/><rect x="3" y="15" width="8" height="6" rx="2"/></svg>
                </span>
                <div>
                  <strong>Control Plane Overview</strong>
                  <span>Real KPIs, routes &amp; system status</span>
                </div>
              </div>
              <span aria-hidden="true">&rsaquo;</span>
            </button>

            <button type="button" class="tour-btn" data-view="pub">
              <div class="tour-btn-left">
                <span class="squircle-icon sq-emerald" style="width:36px;height:36px;">
                  <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M3.6 9h16.8M3.6 15h16.8"/></svg>
                </span>
                <div>
                  <strong>public_html File Manager</strong>
                  <span>Isolated projects &amp; domains</span>
                </div>
              </div>
              <span aria-hidden="true">&rsaquo;</span>
            </button>

            <button type="button" class="tour-btn" data-view="studio">
              <div class="tour-btn-left">
                <span class="squircle-icon sq-indigo" style="width:36px;height:36px;">
                  <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>
                </span>
                <div>
                  <strong>App Studio &amp; Runtime</strong>
                  <span>Mounted apps, BaaS &amp; plugins</span>
                </div>
              </div>
              <span aria-hidden="true">&rsaquo;</span>
            </button>

            <button type="button" class="tour-btn" data-view="db">
              <div class="tour-btn-left">
                <span class="squircle-icon sq-amber" style="width:36px;height:36px;">
                  <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v13c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-13"/></svg>
                </span>
                <div>
                  <strong>6-Engine SQL Studio</strong>
                  <span>SQLite, MySQL, MariaDB, PG, MSSQL, Oracle</span>
                </div>
              </div>
              <span aria-hidden="true">&rsaquo;</span>
            </button>
          </div>

          <div class="ws-preview-shell" id="ws-preview-shell">
            <aside class="ws-prev-sidebar">
              <div class="ws-prev-brand">
                <img src="/public/assets/aistudio/workshop_ms_8a71a585.png" alt="Workshop" width="22" height="22" referrerpolicy="no-referrer" />
                <span>Workshop</span>
              </div>
              <button type="button" class="ws-prev-nav-item is-on" data-side="overview">Dashboard</button>
              <button type="button" class="ws-prev-nav-item" data-side="pub">Public html</button>
              <button type="button" class="ws-prev-nav-item" data-side="studio">App Studio</button>
              <button type="button" class="ws-prev-nav-item" data-side="db">Database</button>
              <button type="button" class="ws-prev-nav-item" data-side="plugins">Plugins ({m['active_plugins']})</button>
              <button type="button" class="ws-prev-nav-item" data-side="security">Security Shield</button>
              <button type="button" class="ws-prev-nav-item" data-side="desktop">Desktop &amp; Tunnel</button>
            </aside>
            <div class="ws-prev-main">
              <div class="ws-prev-topbar">
                <strong style="color:var(--ink);" id="prev-screen-title">Control Plane Overview</strong>
                <a href="/ws-admin/" class="mono" style="font-size:11.5px;color:var(--primary);text-decoration:none;font-weight:600;" id="prev-screen-url">/ws-admin/ &rarr;</a>
              </div>
              <div class="ws-prev-content" id="prev-screen-body"></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="live-runtime" class="band">
      <div class="container">
        <div class="band-head">
          <div>
            <div class="band-accent-line"></div>
            <h2 class="band-title">Live Python API Playground.</h2>
          </div>
          <p class="band-sub">
            Execute real POST requests against <code>public_html/workshop-framework/app.py</code> and inspect live JSON telemetry.
          </p>
        </div>

        <div class="sandbox-grid reveal-ready">
          <form id="sandbox-form" class="sandbox-panel">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <div class="sandbox-top-row">
                <span class="sandbox-method">POST</span>
                <div class="sandbox-endpoint mono">/api/framework-demo</div>
                <button type="submit" class="btn btn-primary" style="padding:9px 16px;" id="sandbox-send-btn">Send</button>
              </div>
              <div class="preset-row" role="group" aria-label="Operation Presets">
                <button type="button" class="preset-btn is-active" data-op="context">Request &amp; SHA-256</button>
                <button type="button" class="preset-btn" data-op="database">6-Engine Database Query</button>
                <button type="button" class="preset-btn" data-op="architecture">Architecture &amp; Drivers</button>
                <button type="button" class="preset-btn" data-op="hooks">Hooks &amp; Plugins</button>
              </div>
              <input type="hidden" id="op-select" name="operation" value="context" />
              <div>
                <label for="payload-input" style="display:block;font-size:12.2px;font-weight:600;color:var(--ink-muted);margin-bottom:5px;">Request Payload</label>
                <textarea id="payload-input" name="payload" class="sandbox-payload-box mono" rows="3">Hello from Workshop Python Framework</textarea>
              </div>
            </div>
            <button type="submit" class="btn btn-dark" style="width:100%;" id="sandbox-submit">Execute Python Handler &rarr;</button>
          </form>

          <div class="sandbox-output">
            <div class="sandbox-meta">
              <span class="mono tabular" id="sandbox-latency" style="color:#34d399;font-weight:600;">200 OK &middot; Ready</span>
              <button type="button" class="copy-btn" id="copy-sandbox-btn">Copy</button>
            </div>
            <pre class="mono" id="sandbox-result"></pre>
          </div>
        </div>
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="container footer-inner">
      <div class="footer-brand">
        <img src="/public/assets/aistudio/workshop_ms_8a71a585.png" alt="Workshop" width="28" height="28" referrerpolicy="no-referrer" />
        <div>
          <strong style="color:#ffffff;">Workshop</strong>
          <span style="margin-left:10px;font-size:13px;color:#94a3b8;">Build. Deploy. Scale. With Python. &middot; Founder: Delowar Hossen</span>
        </div>
      </div>
      <div class="footer-links">
        <a href="/ws-admin/">Admin Console</a>
        <a href="/ws-admin/public-html">public_html</a>
        <a href="/ws-admin/app-studio">App Studio</a>
        <a href="/ws-admin/database">SQL Studio</a>
        <a href="/ws-admin/docs">Docs</a>
        <a href="/ws-json/ws/v2/">REST API v2</a>
      </div>
    </div>
  </footer>

  <script>
    (function () {{
      var BASE = window.location.pathname.indexOf('/public_html/workshop-framework') === 0
        ? '/public_html/workshop-framework'
        : '';
      var LIVE = {workspace_payload};

      // Syntax-highlighted Hero IDE Code Switcher (using 100% real Workshop APIs)
      function esc(s) {{
        return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
      }}

      function highlightPy(lines) {{
        return lines.map(function (ln, idx) {{
          var s = esc(ln);
          s = s.replace(/(#.*)$/, '<span class="tok-cm">$1</span>');
          s = s.replace(/(&quot;[^&]*?&quot;|"[^"]*?"|'[^']*?')/g, '<span class="tok-str">$1</span>');
          s = s.replace(/\\b(from|import|def|return|if|else|for|in|and|True|False)\\b/g, '<span class="tok-kw">$1</span>');
          s = s.replace(/\\b(handle_request|query|get_var|get_database_stats|is_driver_available|add_action|add_shortcode|render_view)\\b/g, '<span class="tok-fn">$1</span>');
          s = s.replace(/\\b(200|3000|3306|5432|1433|1521|5)\\b/g, '<span class="tok-num">$1</span>');
          return '<div class="code-line"><span class="code-ln">' + (idx + 1) + '</span><span class="code-src">' + (s || ' ') + '</span></div>';
        }}).join('');
      }}

      var SNIPPETS = {{
        handler: {{
          caption: 'Native public_html request handler',
          path: 'public_html/workshop-framework/app.py',
          lines: [
            'def handle_request(ctx):',
            '    subpath = ctx.get("subpath", "/")',
            '    method = ctx.get("method", "GET")',
            '',
            '    if subpath == "/api/framework-status":',
            '        return 200, "application/json", {{',
            '            "framework": "Workshop",',
            '            "python": "' + LIVE.python_version + '",',
            '            "method": method',
            '        }}, {{}}'
          ]
        }},
        database: {{
          caption: '6-Engine SQL abstraction across SQLite, MySQL, MariaDB, PostgreSQL, MSSQL & Oracle',
          path: 'ws_includes/db_dialects.py',
          lines: [
            'from ws_includes.db_dialects import SUPPORTED_DATABASES',
            'from ws_includes.db import wsdb, get_option',
            '',
            '# Active: ' + LIVE.db.server_version + ' (' + LIVE.db.table_count + ' tables)',
            'rows = wsdb.query(',
            '    "SELECT ID, post_title FROM ws_posts WHERE post_status = ? LIMIT 5",',
            '    ("publish",)',
            ')',
            'engines = list(SUPPORTED_DATABASES.keys())'
          ]
        }},
        baas: {{
          caption: 'Instant BaaS Collection CRUD API with scoped Bearer authentication',
          path: '/ws-json/app/v1/<collection>',
          lines: [
            'from ws_compat.framework_bridge import list_collections, list_mounted_apps',
            '',
            '# Live Collections: ' + LIVE.metrics.baas_collections + ', Mounted Apps: ' + LIVE.metrics.studio_apps,
            'collections = list_collections()',
            'apps = list_mounted_apps()',
            '# Auto-routed REST: /ws-json/app/v1/<collection>',
            '# Core REST v2:     /ws-json/ws/v2/'
          ]
        }},
        hooks: {{
          caption: 'Native Python plugin actions, filters & shortcodes',
          path: 'ws-content/plugins/ & ws_includes/hooks.py',
          lines: [
            'from ws_includes.hooks import add_action, add_filter, add_shortcode',
            '',
            'def on_admin_banner():',
            '    return "Workshop Control Plane Active"',
            '',
            'add_action("admin_notices", on_admin_banner)',
            'add_shortcode("ws_badge", lambda a, text="": f"<span>{{text}}</span>")'
          ]
        }}
      }};

      var codeDisplay = document.getElementById('code-display');
      var codeCaption = document.getElementById('code-caption');
      var codePath = document.getElementById('code-path');
      var copyBtn = document.getElementById('copy-code-btn');
      var runCodeBtn = document.getElementById('run-code-btn');
      var tabBtns = document.querySelectorAll('.tab-btn');
      var activeCodeTab = 'handler';
      var currentRawCode = '';

      function setSnippet(key) {{
        activeCodeTab = key || 'handler';
        var s = SNIPPETS[activeCodeTab] || SNIPPETS.handler;
        currentRawCode = s.lines.join('\\n');
        codeDisplay.style.opacity = '0.6';
        codeDisplay.innerHTML = highlightPy(s.lines);
        codeCaption.textContent = s.caption;
        codePath.textContent = s.path;
        requestAnimationFrame(function () {{ codeDisplay.style.opacity = '1'; }});
      }}
      setSnippet('handler');

      tabBtns.forEach(function (btn) {{
        btn.addEventListener('click', function () {{
          tabBtns.forEach(function (b) {{ b.classList.remove('is-active'); }});
          btn.classList.add('is-active');
          setSnippet(btn.getAttribute('data-tab'));
        }});
      }});

      copyBtn.addEventListener('click', function () {{
        if (navigator.clipboard && navigator.clipboard.writeText) {{
          navigator.clipboard.writeText(currentRawCode).then(function () {{
            copyBtn.textContent = 'Copied';
            setTimeout(function () {{ copyBtn.textContent = 'Copy'; }}, 1500);
          }}).catch(function () {{}});
        }}
      }});

      if (runCodeBtn) {{
        runCodeBtn.addEventListener('click', function () {{
          var mapOp = {{ handler: 'context', database: 'database', baas: 'architecture', hooks: 'hooks' }};
          var op = mapOp[activeCodeTab] || 'context';
          var secEl = document.getElementById('live-runtime');
          if (secEl) secEl.scrollIntoView({{ behavior: 'smooth' }});
          triggerSandboxPreset(op);
        }});
      }}

      // Interactive Solutions Filter Tabs
      var filterTabs = document.querySelectorAll('.filter-tab');
      var capCards = document.querySelectorAll('.cap-card[data-group]');
      filterTabs.forEach(function (tab) {{
        tab.addEventListener('click', function () {{
          var f = tab.getAttribute('data-filter') || 'all';
          filterTabs.forEach(function (t) {{ t.classList.remove('is-active'); }});
          tab.classList.add('is-active');
          capCards.forEach(function (c) {{
            var grp = c.getAttribute('data-group');
            c.classList.toggle('is-dimmed', f !== 'all' && grp !== f);
          }});
        }});
      }});

      // Interactive 6-Engine Database Inspector
      var dbSpecs = {{
        sqlite: {{
          name: 'SQLite 3 · Local File DB (sqlite3)',
          dsn: 'sqlite:///ws-content/workshop.sqlite',
          sql: 'INSERT INTO ws_options ... ON CONFLICT(option_name) DO UPDATE SET option_value = excluded.option_value'
        }},
        mysql: {{
          name: 'MySQL 5.7 / 8.0+ · Port 3306 (pymysql)',
          dsn: 'mysql+pymysql://user:pass@127.0.0.1:3306/workshop?charset=utf8mb4',
          sql: 'INSERT INTO ws_options ... ON DUPLICATE KEY UPDATE option_value = VALUES(option_value)'
        }},
        mariadb: {{
          name: 'MariaDB 10 / 11+ · Port 3306 (pymysql)',
          dsn: 'mariadb+pymysql://user:pass@127.0.0.1:3306/workshop?charset=utf8mb4',
          sql: 'INSERT INTO ws_options ... ON DUPLICATE KEY UPDATE option_value = VALUES(option_value)'
        }},
        postgresql: {{
          name: 'PostgreSQL / Neon · Port 5432 (psycopg2)',
          dsn: 'postgresql+psycopg2://user:pass@127.0.0.1:5432/workshop',
          sql: 'INSERT INTO ws_options ... ON CONFLICT (option_name) DO UPDATE SET option_value = EXCLUDED.option_value'
        }},
        mssql: {{
          name: 'Microsoft SQL Server · Port 1433 (pymssql)',
          dsn: 'mssql+pymssql://sa:pass@127.0.0.1:1433/workshop',
          sql: 'MERGE INTO ws_options AS t USING (...) WHEN MATCHED THEN UPDATE ...'
        }},
        oracle: {{
          name: 'Oracle Database 19c+ · Port 1521 (oracledb)',
          dsn: 'oracle+oracledb://system:pass@127.0.0.1:1521/?service_name=FREEPDB1',
          sql: 'MERGE INTO ws_options t USING (SELECT :1 k FROM dual) s ON (t.option_name = s.k) ...'
        }}
      }};
      var dbCards = document.querySelectorAll('.db-engine-card[data-engine]');
      var dbInspName = document.getElementById('db-insp-name');
      var dbInspDsn = document.getElementById('db-insp-dsn');
      var dbInspSql = document.getElementById('db-insp-sql');
      var testDbBtn = document.getElementById('test-db-playground-btn');

      function selectDbEngine(key) {{
        var spec = dbSpecs[key] || dbSpecs.sqlite;
        dbCards.forEach(function (c) {{
          c.classList.toggle('is-selected-db', c.getAttribute('data-engine') === key);
        }});
        if (dbInspName) dbInspName.textContent = spec.name;
        if (dbInspDsn) dbInspDsn.textContent = spec.dsn;
        if (dbInspSql) dbInspSql.textContent = spec.sql;
      }}
      dbCards.forEach(function (c) {{
        c.addEventListener('click', function () {{
          selectDbEngine(c.getAttribute('data-engine') || 'sqlite');
        }});
      }});
      selectDbEngine('{_esc(db["active_key"])}');

      if (testDbBtn) {{
        testDbBtn.addEventListener('click', function () {{
          var secEl = document.getElementById('live-runtime');
          if (secEl) secEl.scrollIntoView({{ behavior: 'smooth' }});
          triggerSandboxPreset('database');
        }});
      }}

      // Live Telemetry Polling (/api/framework-status)
      var syncBtn = document.getElementById('sync-telemetry-btn');
      var syncLbl = document.getElementById('sync-telemetry-lbl');
      var heroMetaLine = document.getElementById('hero-meta-line');
      if (syncBtn) {{
        syncBtn.addEventListener('click', function () {{
          var t0 = performance.now();
          syncBtn.classList.add('is-syncing');
          if (syncLbl) syncLbl.textContent = 'Syncing...';
          fetch(BASE + '/api/framework-status')
            .then(function (r) {{ return r.json(); }})
            .then(function (d) {{
              var ms = Math.max(1, Math.round(performance.now() - t0));
              if (d && d.ok) {{
                LIVE.db = d.database;
                LIVE.metrics = d.metrics;
                LIVE.runtimes = d.runtimes;
                if (heroMetaLine) {{
                  heroMetaLine.textContent = 'Active root: public_html/' + d.default_project + ' · Active DB: ' + d.database.server_version + ' (' + d.database.table_count + ' tables) · Founder: Delowar Hossen';
                }}
                var kDb = document.getElementById('kpi-db-title');
                var kSites = document.getElementById('kpi-sites-title');
                var kSitesSub = document.getElementById('kpi-sites-sub');
                var kPl = document.getElementById('kpi-plugins-title');
                var kRtSub = document.getElementById('kpi-runtimes-sub');
                if (kDb) kDb.textContent = '6 SQL Engines · ' + d.database.engine;
                if (kSites) kSites.textContent = d.metrics.public_html_projects + ' Sites · ' + d.metrics.studio_apps + ' Apps';
                if (kSitesSub) kSitesSub.textContent = d.metrics.baas_collections + ' BaaS Model · ' + d.database.table_count + ' Tables';
                if (kPl) kPl.textContent = d.metrics.active_plugins + ' Active Plugins';
                if (kRtSub) kRtSub.textContent = d.os + ' · ' + d.runtimes.length + ' Runtimes';
                if (syncLbl) syncLbl.textContent = 'Synced · ' + ms + ' ms';
                renderWorkspaceView(currentWorkspaceView);
              }}
            }})
            .catch(function () {{
              if (syncLbl) syncLbl.textContent = 'Retry Sync';
            }})
            .finally(function () {{
              syncBtn.classList.remove('is-syncing');
            }});
        }});
      }}

      // Real Workshop Workspace Preview Switcher (100% Real Data, Zero Mock Screenshots)
      var prevTitle = document.getElementById('prev-screen-title');
      var prevUrl = document.getElementById('prev-screen-url');
      var prevBody = document.getElementById('prev-screen-body');
      var tourBtns = document.querySelectorAll('.tour-btn');
      var sideItems = document.querySelectorAll('.ws-prev-nav-item[data-side]');

      function kpiCard(cls, svgPath, lbl, val, sub, valSmall) {{
        return ''
          + '<div class="ws-prev-kpi">'
          + '  <span class="ws-prev-kpi-ico ' + cls + '"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">' + svgPath + '</svg></span>'
          + '  <div style="min-width:0;">'
          + '    <div class="ws-prev-kpi-lbl">' + esc(lbl) + '</div>'
          + '    <div class="ws-prev-kpi-val tabular"' + (valSmall ? ' style="font-size:14px;"' : '') + '>' + esc(val) + '</div>'
          + '    <div class="ws-prev-kpi-sub">' + esc(sub) + '</div>'
          + '  </div>'
          + '</div>';
      }}

      var ICO_GLOBE = '<circle cx="12" cy="12" r="9"/><path d="M3.6 9h16.8M3.6 15h16.8"/>';
      var ICO_APP = '<rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="8" rx="2"/><rect x="3" y="13" width="8" height="8" rx="2"/><rect x="13" y="13" width="8" height="8" rx="2"/>';
      var ICO_DB = '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v13c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-13"/>';
      var ICO_SHIELD = '<path d="M12 3 4 6.5v5.2c0 5.1 3.4 9.1 8 10.3 4.6-1.2 8-5.2 8-10.3V6.5z"/>';

      var currentWorkspaceView = 'overview';

      function setPrevUrl(path) {{
        if (!prevUrl) return;
        prevUrl.href = path;
        prevUrl.textContent = path + ' →';
      }}

      function renderWorkspaceView(viewKey) {{
        currentWorkspaceView = viewKey || 'overview';
        sideItems.forEach(function (el) {{
          el.classList.toggle('is-on', el.getAttribute('data-side') === currentWorkspaceView);
        }});
        tourBtns.forEach(function (b) {{
          b.classList.toggle('is-active', b.getAttribute('data-view') === currentWorkspaceView);
        }});

        if (viewKey === 'pub') {{
          prevTitle.textContent = 'public_html Hosting & File Manager';
          setPrevUrl('/ws-admin/public-html');
          var projRows = (LIVE.projects || []).map(function (p) {{
            return '<div class="ws-prev-row"><strong class="mono">' + esc(p.name) + '</strong><span>' + esc(p.url) + ' &middot; ' + esc(p.size_kb) + ' KB</span></div>';
          }}).join('') || '<div class="ws-prev-row"><span>workshop-framework</span><span>/</span></div>';
          prevBody.innerHTML = ''
            + '<div class="ws-prev-kpis">'
            + kpiCard('sq-blue', ICO_GLOBE, 'Hosted Folders', LIVE.metrics.public_html_projects, 'public_html/', false)
            + kpiCard('sq-emerald', ICO_APP, 'Serving Mode', 'project_root', 'Active Root', true)
            + kpiCard('sq-indigo', ICO_DB, 'Domains', LIVE.metrics.domain_bindings, 'Virtual Hosts', false)
            + kpiCard('sq-amber', ICO_SHIELD, 'Runtimes', LIVE.runtimes.length, 'Polyglot Ready', false)
            + '</div>'
            + '<div class="ws-prev-body-grid">'
            + '  <div class="ws-prev-panel"><h4>public_html Projects</h4><div>' + projRows + '</div></div>'
            + '  <div class="ws-prev-panel"><h4>Detected Runtimes</h4><div>'
            +      LIVE.runtimes.slice(0, 4).map(function (r) {{ return '<div class="ws-prev-row"><strong>' + esc(r) + '</strong><span style="color:#059669;">Active</span></div>'; }}).join('')
            + '  </div></div>'
            + '</div>';
          return;
        }}

        if (viewKey === 'studio') {{
          prevTitle.textContent = 'App Studio, BaaS & Plugins';
          setPrevUrl('/ws-admin/app-studio');
          var appRows = (LIVE.apps || []).map(function (a) {{
            return '<div class="ws-prev-row"><strong>' + esc(a.name || a.slug) + '</strong><span class="mono">' + esc(a.route) + '</span></div>';
          }}).join('') || '<div class="ws-prev-row"><span>Create your first Blueprint in App Studio</span><span>/apps/*</span></div>';
          var plRows = (LIVE.plugins || []).map(function (pl) {{
            return '<div class="ws-prev-row"><strong>' + esc(pl.name) + '</strong><span style="color:' + (pl.active ? '#059669' : '#64748b') + ';">' + (pl.active ? 'Active' : 'Inactive') + '</span></div>';
          }}).join('');
          prevBody.innerHTML = ''
            + '<div class="ws-prev-kpis">'
            + kpiCard('sq-blue', ICO_APP, 'Studio Apps', LIVE.metrics.studio_apps, '/apps/<slug>/', false)
            + kpiCard('sq-indigo', ICO_DB, 'BaaS Models', LIVE.metrics.baas_collections, '/ws-json/app/v1/', false)
            + kpiCard('sq-emerald', ICO_SHIELD, 'Active Plugins', LIVE.metrics.active_plugins, 'Python Hooks', false)
            + kpiCard('sq-amber', ICO_GLOBE, 'Actions / Filters', LIVE.metrics.registered_actions + '/' + LIVE.metrics.registered_filters, 'Registered', false)
            + '</div>'
            + '<div class="ws-prev-body-grid">'
            + '  <div class="ws-prev-panel"><h4>Mounted Studio Applications</h4><div>' + appRows + '</div></div>'
            + '  <div class="ws-prev-panel"><h4>Loaded Python Plugins</h4><div>' + plRows + '</div></div>'
            + '</div>';
          return;
        }}

        if (viewKey === 'db') {{
          prevTitle.textContent = '6-Engine Database & SQL Studio';
          setPrevUrl('/ws-admin/database');
          var dbRows = (LIVE.db.all_engines || []).map(function (d) {{
            var st = d.is_active ? 'Active' : (d.ready ? 'Ready' : 'Selectable');
            var col = d.is_active ? '#059669' : '#2563eb';
            return '<div class="ws-prev-row"><strong>' + esc(d.label) + '</strong><span class="mono">' + esc(d.driver) + (d.port ? ' :' + d.port : '') + ' &middot; <span style="color:' + col + ';font-weight:700;">' + st + '</span></span></div>';
          }}).join('');
          prevBody.innerHTML = ''
            + '<div class="ws-prev-kpis">'
            + kpiCard('sq-blue', ICO_DB, 'Active Engine', LIVE.db.engine, LIVE.db.server_version, true)
            + kpiCard('sq-emerald', ICO_APP, 'SQL Engines', '6', 'SQLite to Oracle', false)
            + kpiCard('sq-indigo', ICO_GLOBE, 'Schema Tables', LIVE.db.table_count, LIVE.db.total_rows + ' Total Rows', false)
            + kpiCard('sq-amber', ICO_SHIELD, 'DB Storage', LIVE.db.storage_size, 'Live Storage', false)
            + '</div>'
            + '<div class="ws-prev-panel"><h4>All 6 Supported SQL Database Engines</h4><div>' + dbRows + '</div></div>';
          return;
        }}

        if (viewKey === 'plugins') {{
          prevTitle.textContent = 'Native Python Plugin & Hook Engine';
          setPrevUrl('/ws-admin/plugins');
          var pluginRows = (LIVE.plugins || []).map(function (pl) {{
            return '<div class="ws-prev-row"><strong>' + esc(pl.name) + '</strong><span style="color:' + (pl.active ? '#059669' : '#64748b') + ';font-weight:700;">' + (pl.active ? 'Active' : 'Inactive') + '</span></div>';
          }}).join('') || '<div class="ws-prev-row"><span>ws-content/plugins/</span><span>Python Modules</span></div>';
          prevBody.innerHTML = ''
            + '<div class="ws-prev-kpis">'
            + kpiCard('sq-blue', ICO_APP, 'Active Plugins', LIVE.metrics.active_plugins, LIVE.metrics.total_plugins + ' Installed', false)
            + kpiCard('sq-emerald', ICO_GLOBE, 'Hook Actions', LIVE.metrics.registered_actions, 'ws_includes.hooks', false)
            + kpiCard('sq-indigo', ICO_DB, 'Filters', LIVE.metrics.registered_filters, 'Pipeline Transforms', false)
            + kpiCard('sq-amber', ICO_SHIELD, 'Shortcodes', LIVE.metrics.shortcodes, 'Template Tags', false)
            + '</div>'
            + '<div class="ws-prev-panel"><h4>Installed Python Plugins</h4><div>' + pluginRows + '</div></div>';
          return;
        }}

        if (viewKey === 'security') {{
          prevTitle.textContent = 'Enterprise Security Shield (WAF & RBAC)';
          setPrevUrl('/ws-admin/security');
          prevBody.innerHTML = ''
            + '<div class="ws-prev-kpis">'
            + kpiCard('sq-emerald', ICO_SHIELD, 'WAF Shield', LIVE.security.waf_enabled ? 'Enabled' : 'Paused', LIVE.security.firewall_mode, true)
            + kpiCard('sq-blue', ICO_APP, 'Auth Hash', 'PBKDF2', 'SHA-256 Salted', true)
            + kpiCard('sq-indigo', ICO_GLOBE, 'Admin Users', LIVE.metrics.users, 'RBAC Enforced', false)
            + kpiCard('sq-amber', ICO_DB, 'BaaS Keys', LIVE.metrics.api_keys, 'Scoped Bearer', false)
            + '</div>'
            + '<div class="ws-prev-panel"><h4>Active Protection Rules</h4><div>'
            + '<div class="ws-prev-row"><strong>SQL Injection &amp; XSS Filter</strong><span style="color:#059669;font-weight:700;">Blocking</span></div>'
            + '<div class="ws-prev-row"><strong>Path Traversal &amp; .env Leak Guard</strong><span style="color:#059669;font-weight:700;">Enforced</span></div>'
            + '<div class="ws-prev-row"><strong>Nonce &amp; Session SameSite Cookies</strong><span style="color:#059669;font-weight:700;">Verified</span></div>'
            + '</div></div>';
          return;
        }}

        if (viewKey === 'desktop') {{
          prevTitle.textContent = 'Desktop Packager & Edge HTTPS Tunnels';
          setPrevUrl('/ws-admin/app-builder');
          prevBody.innerHTML = ''
            + '<div class="ws-prev-kpis">'
            + kpiCard('sq-blue', ICO_APP, 'Windows', '.exe / MSI', 'Standalone Binary', true)
            + kpiCard('sq-indigo', ICO_GLOBE, 'macOS', '.dmg / .app', 'Universal Build', true)
            + kpiCard('sq-emerald', ICO_DB, 'Linux', '.AppImage', 'Portable Package', true)
            + kpiCard('sq-amber', ICO_SHIELD, 'HTTPS Edge', 'Cloudflare', 'Zero-Config Tunnel', true)
            + '</div>'
            + '<div class="ws-prev-panel"><h4>Desktop &amp; Tunnel Targets</h4><div>'
            + '<div class="ws-prev-row"><strong>Native Packager (Desktop/)</strong><span class="mono">ws_admin.includes.class_ws_app_builder</span></div>'
            + '<div class="ws-prev-row"><strong>Tunnel Manager (Tunnel/)</strong><span class="mono">Cloudflare / ngrok / SSH</span></div>'
            + '</div></div>';
          return;
        }}

        // Default: Control Plane Overview
        prevTitle.textContent = 'Control Plane Overview';
        setPrevUrl('/ws-admin/');
        prevBody.innerHTML = ''
          + '<div class="ws-prev-kpis">'
          + kpiCard('sq-blue', ICO_GLOBE, 'public_html Sites', LIVE.metrics.public_html_projects, 'Folder Isolated', false)
          + kpiCard('sq-emerald', ICO_APP, 'Studio Apps', LIVE.metrics.studio_apps, LIVE.metrics.baas_collections + ' BaaS Model', false)
          + kpiCard('sq-indigo', ICO_DB, 'SQL Tables', LIVE.db.table_count, LIVE.db.engine + ' Active', false)
          + kpiCard('sq-amber', ICO_SHIELD, 'Active Plugins', LIVE.metrics.active_plugins, 'WAF ' + LIVE.security.firewall_mode, false)
          + '</div>'
          + '<div class="ws-prev-body-grid">'
          + '  <div class="ws-prev-panel">'
          + '    <h4>Framework Execution Pipeline</h4>'
          + '    <svg viewBox="0 0 320 96" style="width:100%;height:96px;display:block;" aria-hidden="true">'
          + '      <defs><linearGradient id="wsSpark" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#2563eb" stop-opacity="0.22"/><stop offset="100%" stop-color="#2563eb" stop-opacity="0"/></linearGradient></defs>'
          + '      <path d="M0,76 C40,68 65,44 105,48 C145,52 175,24 215,32 C255,40 285,18 320,14 L320,96 L0,96 Z" fill="url(#wsSpark)"/>'
          + '      <path d="M0,76 C40,68 65,44 105,48 C145,52 175,24 215,32 C255,40 285,18 320,14" fill="none" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round"/>'
          + '    </svg>'
          + '    <div style="font-size:11.5px;color:#64748b;">Python ' + esc(LIVE.python_version) + ' WSGI &middot; ' + LIVE.metrics.registered_actions + ' Actions &middot; ' + LIVE.metrics.registered_filters + ' Filters</div>'
          + '  </div>'
          + '  <div class="ws-prev-panel"><h4>Active Subsystems</h4><div>'
          + '    <div class="ws-prev-row"><strong>Database Engine</strong><span style="color:#059669;font-weight:700;">' + esc(LIVE.db.engine) + ' (1/6)</span></div>'
          + '    <div class="ws-prev-row"><strong>WAF Shield</strong><span style="color:#059669;font-weight:700;">' + (LIVE.security.waf_enabled ? 'Enabled' : 'Paused') + '</span></div>'
          + '    <div class="ws-prev-row"><strong>Posts / Pages</strong><span class="tabular">' + LIVE.metrics.published_posts + ' / ' + LIVE.metrics.published_pages + '</span></div>'
          + '    <div class="ws-prev-row"><strong>Users</strong><span class="tabular">' + LIVE.metrics.users + ' Admin</span></div>'
          + '  </div></div>'
          + '</div>';
      }}

      renderWorkspaceView('overview');

      tourBtns.forEach(function (btn) {{
        btn.addEventListener('click', function () {{
          renderWorkspaceView(btn.getAttribute('data-view') || 'overview');
        }});
      }});
      sideItems.forEach(function (el) {{
        el.addEventListener('click', function () {{
          renderWorkspaceView(el.getAttribute('data-side') || 'overview');
        }});
      }});

      // Live Python Sandbox
      var sandboxForm = document.getElementById('sandbox-form');
      var opInput = document.getElementById('op-select');
      var presetBtns = document.querySelectorAll('.preset-btn');
      var sandboxResult = document.getElementById('sandbox-result');
      var sandboxLatency = document.getElementById('sandbox-latency');
      var copySandboxBtn = document.getElementById('copy-sandbox-btn');

      function highlightJson(obj) {{
        var raw = JSON.stringify(obj, null, 2);
        var s = esc(raw);
        return s.replace(/("(?:\\\\u[a-fA-F0-9]{{4}}|\\\\[^u]|[^\\\\"])*"(\\s*:)?|\\b(?:true|false|null)\\b|-?\\d+(?:\\.\\d*)?(?:[eE][+-]?\\d+)?)/g, function (match) {{
          var cls = 'json-num';
          if (match.charAt(0) === '"') {{
            cls = /:$/.test(match) ? 'json-key' : 'json-str';
          }} else if (/true|false/.test(match)) {{
            cls = 'json-bool';
          }} else if (/null/.test(match)) {{
            cls = 'json-null';
          }}
          return '<span class="' + cls + '">' + match + '</span>';
        }});
      }}

      function runSandbox() {{
        if (!sandboxForm) return;
        sandboxLatency.textContent = 'Running...';
        var fd = new FormData(sandboxForm);
        fetch(BASE + '/api/framework-demo', {{
          method: 'POST',
          body: new URLSearchParams(fd)
        }})
        .then(function (r) {{ return r.json(); }})
        .then(function (d) {{
          sandboxLatency.textContent = '200 OK · ' + (d.elapsed_ms || 0) + ' ms';
          sandboxResult.innerHTML = highlightJson(d);
        }})
        .catch(function (err) {{
          sandboxLatency.textContent = 'Error';
          sandboxResult.textContent = String(err);
        }});
      }}

      function triggerSandboxPreset(op) {{
        presetBtns.forEach(function (b) {{
          b.classList.toggle('is-active', (b.getAttribute('data-op') || 'context') === op);
        }});
        if (opInput) opInput.value = op;
        runSandbox();
      }}

      presetBtns.forEach(function (btn) {{
        btn.addEventListener('click', function () {{
          triggerSandboxPreset(btn.getAttribute('data-op') || 'context');
        }});
      }});

      if (sandboxForm) {{
        sandboxForm.addEventListener('submit', function (ev) {{
          ev.preventDefault();
          runSandbox();
        }});
      }}

      if (copySandboxBtn) {{
        copySandboxBtn.addEventListener('click', function () {{
          if (navigator.clipboard && navigator.clipboard.writeText) {{
            navigator.clipboard.writeText(sandboxResult.textContent).then(function () {{
              copySandboxBtn.textContent = 'Copied';
              setTimeout(function () {{ copySandboxBtn.textContent = 'Copy'; }}, 1500);
            }}).catch(function () {{}});
          }}
        }});
      }}

      // Populate initial live JSON response cleanly
      runSandbox();

      // GPU Scroll Reveal
      var reveals = document.querySelectorAll('.reveal-ready');
      if ('IntersectionObserver' in window) {{
        var obs = new IntersectionObserver(function (entries) {{
          entries.forEach(function (en) {{
            if (en.isIntersecting) {{
              en.target.classList.add('is-visible');
              obs.unobserve(en.target);
            }}
          }});
        }}, {{ threshold: 0.08 }});
        reveals.forEach(function (el) {{ obs.observe(el); }});
      }} else {{
        reveals.forEach(function (el) {{ el.classList.add('is-visible'); }});
      }}
    }})();
  </script>
</body>
</html>
"""


def handle_request(ctx: dict[str, Any]) -> tuple[int, str, Any, dict[str, str]]:
    subpath = str(ctx.get("subpath") or "/").rstrip("/") or "/"
    method = str(ctx.get("method") or "GET").upper()
    raw_path = str(ctx.get("raw_path") or "")

    if subpath == "/api/framework-status":
        return 200, "application/json; charset=utf-8", _collect_live_status(), {"Cache-Control": "no-store"}

    if subpath == "/api/framework-demo" and method == "POST":
        return 200, "application/json; charset=utf-8", _run_interactive_demo(ctx), {"Cache-Control": "no-store"}

    if subpath in ("/", "/index.html"):
        base_prefix = "/public_html/workshop-framework" if raw_path.startswith("/public_html/workshop-framework") else ""
        return 200, "text/html; charset=utf-8", _render_showcase_html(base_prefix=base_prefix), {"Cache-Control": "no-cache"}

    return 404, "application/json; charset=utf-8", {"ok": False, "error": f"Unknown route: {subpath}"}, {}
