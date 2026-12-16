<div align="center">

<a href="https://github.com/biswakosh/Workshop">
  <img src="./docs/screenshots/workshop-homepage-preview.png" alt="Workshop — A dedicated Python framework for web or mobile apps, SaaS, software and APIs" width="100%" />
</a>

<br />
<br />

<img src="./public/assets/aistudio/workshop_ms_8a71a585.png" alt="Workshop Logo" width="84" />

<h1>Workshop</h1>

<p>
  <strong>Dedicated Open-Source Python Web Framework, cPanel <code>public_html</code> Hosting Engine, App Studio &amp; Multi-Engine SQL Platform</strong>
</p>

<p>
  Build and deploy full-stack SaaS software, custom websites, headless mobile &amp; SPA backends, isolated <code>public_html</code> projects, native Python plugins, and standalone desktop packages — backed by 6 enterprise SQL engines and zero-port-forward HTTPS tunneling inside one unified Python control plane.
</p>

<p>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+" /></a>
  <a href="#-core-framework-capabilities"><img src="https://img.shields.io/badge/Framework-Dedicated_Python_WSGI-0369A1?style=for-the-badge" alt="Dedicated Python Framework" /></a>
  <a href="#-public_html-cpanel-hosting"><img src="https://img.shields.io/badge/Hosting-public__html_cPanel-10B981?style=for-the-badge" alt="public_html cPanel Hosting" /></a>
  <a href="#-app-studio--baas-apis"><img src="https://img.shields.io/badge/Studio-Python_%7C_BaaS_%7C_SPA-F59E0B?style=for-the-badge" alt="App Studio & BaaS" /></a>
  <a href="#-6-engine-database-studio"><img src="https://img.shields.io/badge/SQL_Engines-6_Databases_Supported-6366F1?style=for-the-badge" alt="6 SQL Engines" /></a>
  <a href="./license.txt"><img src="https://img.shields.io/badge/License-GPLv2%2B-0F172A?style=for-the-badge" alt="GPLv2+ License" /></a>
</p>

<p>
  <a href="#-what-you-can-build">What You Can Build</a> &nbsp;&bull;&nbsp;
  <a href="#-interface-showcase">Screenshots</a> &nbsp;&bull;&nbsp;
  <a href="#-core-framework-capabilities">Capabilities</a> &nbsp;&bull;&nbsp;
  <a href="#-quick-start">Quick Start</a> &nbsp;&bull;&nbsp;
  <a href="#-rest--baas-api-reference">REST &amp; BaaS API</a> &nbsp;&bull;&nbsp;
  <a href="#-worldwide-tunneling--desktop-packages">Tunnel &amp; Desktop</a> &nbsp;&bull;&nbsp;
  <a href="#-contributing">Contributing</a>
</p>

</div>

---

## Why Workshop?

Most stacks force you to stitch together a web framework, a hosting control panel, a Backend-as-a-Service (BaaS) database layer, an admin dashboard, and external deployment tunnels separately.

**Workshop** unites all of those inside one self-hosted **Python Framework** that boots in seconds with minimal overhead:

- **100% Python Control Plane:** Built natively on Python `3.11+` (`workshop/`, `ws_includes/`, `ws_compat/`, `ws_admin/`) with custom WSGI request dispatch, hooks/filters, WAF security, and live code editing.
- **`public_html` Project-First Architecture:** Every site or software portal lives cleanly inside `public_html/<project>/` (with the interactive Workshop Python Showcase pre-installed at `/`) instead of rigid legacy theme trees.
- **Instant Full-Stack Delivery:** Create BaaS collections, issue bearer API keys, run Python plugins, switch across 6 database dialects, package native desktop software, or publish straight from local Wi-Fi over HTTPS.

---

## What You Can Build

Use Workshop as your single engineering foundation for every type of software project:

| Solution Category | Capabilities &amp; Built-In Modules |
| :--- | :--- |
| **SaaS Platforms &amp; Business Software** | Build CRM, ERP, inventory, booking, or client billing dashboards using App Studio (`/ws-admin/app-studio`), instant **BaaS CRUD Collections** (`/ws-json/app/v1/<model>`), scoped API keys, and event webhooks. |
| **Company Websites &amp; Custom Portals** | Serve rich Python interactive portals, landing pages, documentation hubs, or editorial publications directly from `public_html/` mapped to your primary domain (`/`). |
| **Multi-Tenant Virtual Hosting** | Host unlimited independent client folders inside `public_html/<project>/`, bind custom domains or subdomains, isolate `.env` secrets, and auto-provision project SQLite databases. |
| **Headless Mobile &amp; SPA Backends** | Power iOS, Android, React, Vue, or Next.js clients with authenticated `/ws-json/ws/v2/` content endpoints, BaaS `/ws-json/app/v1/` models, and PBKDF2-SHA256 sessions. |
| **Polyglot Microservices &amp; Automation** | Execute **Python** (`app.py`, WSGI, Flask), **Node.js**, **TypeScript/Bun**, **PHP**, **Go**, **C/C++** (GCC/G++), **Ruby**, and **Perl** projects alongside Python hook plugins and cron jobs. |
| **Standalone Desktop Software &amp; Edge Nodes** | Export desktop/OS bundles via **Desktop &amp; OS Builder**, ship native `Desktop/` installers (Windows `.exe`, macOS `.dmg`, Linux `.deb`/`.AppImage`), and expose local servers over HTTPS via **Tunnel**. |

---

## Interface Showcase

Explore the unified **Workshop Control Panel** — refreshed with clean modular workspaces across Dashboard, App Studio, Public html Hosting, and Database Management:

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="./docs/screenshots/dashboard-overview.jpg">
        <img src="./docs/screenshots/dashboard-overview.jpg" alt="Workshop Admin Dashboard Overview" width="100%" />
      </a>
      <p align="center">
        <strong>1. Admin Dashboard &amp; Platform Telemetry</strong><br />
        <sub>Real-time KPI metrics, traffic &amp; system telemetry charts, quick draft composer, and direct controls across every Python module.</sub>
      </p>
    </td>
    <td width="50%" valign="top">
      <a href="./docs/screenshots/public-html-cpanel.jpg">
        <img src="./docs/screenshots/public-html-cpanel.jpg" alt="Workshop Public html cPanel & File Manager" width="100%" />
      </a>
      <p align="center">
        <strong>2. <code>public_html</code> cPanel &amp; Polyglot Runtimes</strong><br />
        <sub>Isolated multi-folder hosting with File Manager, inline code editor, ZIP archiving, domain routing, and multi-language runtime supervisor.</sub>
      </p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="./docs/screenshots/studio-runtime.jpg">
        <img src="./docs/screenshots/studio-runtime.jpg" alt="Workshop App Studio, BaaS Models & Desktop Builder" width="100%" />
      </a>
      <p align="center">
        <strong>3. App Studio &amp; BaaS Control Center</strong><br />
        <sub>Launch 1-click Enterprise Blueprints, create JSON/SQL BaaS collections, issue bearer API keys, and package desktop OS targets.</sub>
      </p>
    </td>
    <td width="50%" valign="top">
      <a href="./docs/screenshots/database-studio.jpg">
        <img src="./docs/screenshots/database-studio.jpg" alt="Workshop Multi-Engine Database & SQL Studio" width="100%" />
      </a>
      <p align="center">
        <strong>4. 6-Engine Database Manager &amp; SQL Studio</strong><br />
        <sub>Browse live rows, build tables visually, execute SQL queries, and switch between SQLite, MySQL, MariaDB, PostgreSQL, SQL Server &amp; Oracle.</sub>
      </p>
    </td>
  </tr>
</table>

---

## Core Framework Capabilities

### 1. Dedicated `public_html` Web Hosting & Polyglot Runtime
- **Default Python Showcase at `/`:** Ships with `public_html/workshop-framework/` (`app.py`, `index.html`, `styles.css`) served live at `/` in `project_root` mode so new deployments open straight into an interactive Python framework showcase & live API sandbox.
- **cPanel-Style File Manager (`/ws-admin/public-html`):** Browse folders, create starter files, edit source code directly in the browser, upload or extract `.zip` archives with ZipSlip protection, and configure `chmod` permissions.
- **Serving Modes & Domain Routing:** Switch seamlessly between `project_root`, `hybrid` (`/public_html/<project>/`), and `primary_root`, and map custom hostnames/subdomains directly to any project folder.
- **Universal Runtime Supervisor (`/ws-admin/public-html?tab=runtime`):** Execute **Python (`app.py`/WSGI/Flask)**, **Node.js**, **TypeScript/Bun**, **PHP**, **Go**, **C/C++**, **Ruby**, and **Perl** handlers with isolated `.env` secrets and reverse proxy forwarding.

### 2. App Studio, BaaS Data Models & Python Plugins
- **Enterprise Blueprints & Runtime (`/ws-admin/app-studio`):** Mount custom web applications under `/apps/<slug>/`, deploy `.zip` bundles, and manage app-specific `.env` variables.
- **Instant BaaS Collections (`/ws-admin/baas-models`):** Define structured collections visually and automatically serve CRUD REST endpoints at `/ws-json/app/v1/<collection>` with scoped API keys and outbound webhooks (`/ws-admin/api-keys`).
- **Native Python Plugin Engine (`ws-content/plugins/`):** Extend Workshop purely in Python using `add_action`, `add_filter`, shortcodes, custom admin screens, and scheduled cron jobs (`ws_cron.py`).
- **Built-In Editorial & Media Repository:** Manage posts, pages, categories, tags, media library uploads (`ws-content/uploads/`), revisions, comments moderation, RSS feeds (`/feed/`), and SEO sitemaps (`/sitemap.xml`).

### 3. 6-Engine Database Studio
- **Multi-Dialect Core (`ws_includes/db_dialects.py`):** Run Workshop on **SQLite** (zero configuration), **MySQL**, **MariaDB**, **PostgreSQL**, **Microsoft SQL Server / Azure SQL**, or **Oracle Database** (`/ws-admin/setup-config`).
- **Interactive SQL Studio (`/ws-admin/database`):** Inspect tables and indexes, edit or insert rows visually, create new tables, run queries in the live SQL console, save connection profiles, and export/import cross-dialect `.sql` files.
- **Auto-Provisioned Project Databases:** Automatically wire isolated per-project `.db` databases and `.env` connection strings for projects inside `public_html` or App Studio.

### 4. Security Shield (WAF), Auth & Privacy
- **Real-Time WAF (`/ws-admin/security`):** Blocks SQL injection, XSS payloads, directory traversal, and unauthorized direct public downloads of sensitive `.db`, `.env`, or internal config files.
- **Hardened Auth & Role Control:** PBKDF2-SHA256 password hashing, scoped REST Application Passwords (`/ws-admin/profile`), multi-role RBAC (Administrator, Editor, Author, Contributor, Subscriber), and GDPR export/erasure tools.

---

## Quick Start

Run Workshop locally on Windows, macOS, or Linux using **Python 3.11+**:

```bash
# 1. Clone the repository
git clone https://github.com/biswakosh/Workshop.git
cd Workshop

# 2. Initialize & migrate the SQLite database (auto-seeds default admin & public_html showcase)
python3 manage.py migrate

# 3. Verify system configuration and runtime readiness
python3 manage.py check

# 4. Start the Workshop Python server on port 3000
python3 manage.py runserver 0.0.0.0:3000
```

Once running, open your browser:

| Interface | URL |
| :--- | :--- |
| **Public Framework Showcase (`public_html`)** | `http://127.0.0.1:3000/` |
| **Admin Control Panel** | `http://127.0.0.1:3000/ws-admin/` |
| **Public html Hosting & File Manager** | `http://127.0.0.1:3000/ws-admin/public-html` |
| **App Studio & BaaS Models** | `http://127.0.0.1:3000/ws-admin/app-studio` |
| **Database Manager & SQL Console** | `http://127.0.0.1:3000/ws-admin/database` |
| **6-Engine Database Setup** | `http://127.0.0.1:3000/ws-admin/setup-config` |
| **Security Shield (WAF)** | `http://127.0.0.1:3000/ws-admin/security` |
| **About & Full Docs Manual** | `http://127.0.0.1:3000/ws-admin/docs` |
| **REST API Root** | `http://127.0.0.1:3000/ws-json/ws/v2/` |

> **Security Tip:** Before exposing a production instance publicly, rotate cryptographic keys in `ws_config.py`, update your administrator password under **Users -> Profile**, verify WAF protection under **Settings -> Security**, and connect your production SQL database under **Settings -> Database & Setup**.

---

## Architecture Overview

```text
Workshop/
├── manage.py                         # CLI entrypoint (runserver, migrate, check)
├── passenger_wsgi.py                 # Standard WSGI adapter for production deployment
├── ws_config.py                      # Active DB engine, table prefix & security config
├── ws_index.py                       # Main public HTTP request dispatcher
├── ws_login.py                       # Authentication, session cookies & registration
├── workshop/                         # Core HTTP server, URL routing & static handlers
├── ws_includes/                      # Database abstraction, 6 SQL dialects, Hooks, REST, Cron
├── ws_compat/                        # App Studio BaaS runtime, Python plugin engine & public_html runner
├── ws_admin/                         # Clean Admin UI (Dashboard, Public html, Studio, SQL, Security, Docs)
├── public_html/workshop-framework/   # Default Python showcase & interactive sandbox served at /
├── ws-content/                       # SQLite DB, native Python plugins & uploaded media assets
├── Desktop/                          # Cross-platform Windows (.exe), macOS (.dmg) & Linux installers
├── Tunnel/                           # Cloudflare, ngrok & SSH instant HTTPS worldwide tunnel scripts
└── docs/screenshots/                 # High-resolution documentation & showcase visuals
```

---

## REST & BaaS API Reference

Workshop exposes unified JSON endpoints for Python frontends, mobile clients, SPAs, and external automation:

```text
GET    /ws-json/ws/v2/                   # Service discovery index
GET    /ws-json/ws/v2/posts              # Query published editorial posts
GET    /ws-json/ws/v2/pages              # Query published pages
GET    /ws-json/ws/v2/categories         # Taxonomy categories & tags
GET    /ws-json/ws/v2/users              # Public user profiles
GET    /ws-json/app/v1/<collection>      # Read records from custom Studio BaaS collections
POST   /ws-json/app/v1/<collection>      # Insert records using scoped Bearer API keys
PATCH  /ws-json/app/v1/<collection>/<id> # Update existing BaaS records
DELETE /ws-json/app/v1/<collection>/<id> # Delete BaaS records
```

You can also expose custom Python JSON endpoints per project inside `public_html/<project>/app.py` (for example `/api/framework-status` and `/api/framework-demo` in the default showcase).

---

## Worldwide Tunneling & Desktop Packages

- **Zero-Port-Forward Worldwide HTTPS Tunnel:** Expose a locally running Workshop server straight from home or office Wi-Fi without touching router settings:
  ```bash
  python3 Tunnel/tunnel_manager.py --provider cloudflare --port 3000
  ```
- **Standalone Desktop Distributions:** Build or run native self-contained installers (`Desktop/windows/`, `Desktop/macos/`, `Desktop/linux/`) with pre-bundled database drivers:
  ```bash
  python3 Desktop/build_all.py
  ```

---

## Roadmap

- [x] Dedicated Python HTTP/WSGI Framework & Modular Control Panel
- [x] Interactive `public_html/workshop-framework/` Python Showcase & API Sandbox at `/`
- [x] `public_html` cPanel File Manager, Domain Routing & Multi-Language Runtimes
- [x] App Studio (`/apps/*`), BaaS CRUD APIs (`/ws-json/app/v1/*`), API Keys & Webhooks
- [x] 6-Engine SQL Compatibility (SQLite, MySQL, MariaDB, PostgreSQL, SQL Server, Oracle)
- [x] Real-Time WAF Security Shield, PBKDF2 Auth & Application Passwords
- [x] Native Desktop Installers & Cloudflare HTTPS Worldwide Tunneling
- [ ] One-Click Container & Docker Compose Deployment Export
- [ ] Live WebSocket Event Channels for Collaborative SaaS Apps

---

## Contributing

Contributions are welcome across the Python core, `public_html` starter apps, database drivers, plugins, desktop packaging, and documentation:

1. **Fork** the repository (`https://github.com/biswakosh/Workshop`)
2. **Create** a feature branch (`git checkout -b feature/your-feature`)
3. **Verify** runtime checks (`python3 manage.py check`)
4. **Commit** your changes and open a **Pull Request**

Found an issue or want to suggest a framework enhancement? [**Open an Issue on GitHub &rarr;**](https://github.com/biswakosh/Workshop/issues)

---

## License

Workshop is free, open-source software licensed under the **GNU General Public License v2.0 or later (GPLv2+)**. See [`license.txt`](./license.txt) for details.

<div align="center">
  <strong>Built for Python developers, SaaS founders, and self-hosters everywhere.</strong><br />
  <sub>If Workshop accelerates your builds, consider starring the repository on GitHub.</sub>
</div>
