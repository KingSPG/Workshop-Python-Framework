"""
Workshop Initial Data Seeding (`ws_includes/seed.py`).
Seeds default admin user, options, navigation menu, media attachments, starter posts/pages, and comments.
"""

import json

import ws_config
from ws_includes.auth import hash_password
from ws_includes.db import get_option, update_option, update_post_meta, wsdb
from ws_includes.formatting import now_iso
from ws_includes.query import create_or_get_term, set_post_terms


def seed_initial_data() -> None:
    p = ws_config.WS_TABLE_PREFIX
    user_count = wsdb.get_var(f"SELECT COUNT(*) FROM {p}users")
    if user_count and int(user_count) > 0:
        return

    now = now_iso()

    # 1. Default Administrator & Editor
    admin_id = wsdb.execute(
        f"""
        INSERT INTO {p}users (
            user_login, user_pass, user_nicename, user_email, user_url,
            user_registered, display_name, user_role, avatar_url
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "admin",
            hash_password("workshop2026"),
            "admin",
            "admin@workshop-cms.org",
            "http://localhost:3000",
            now,
            "Workshop Admin",
            "administrator",
            "/ws-content/uploads/workshop-logo.jpg",
        ),
    )

    wsdb.execute(
        f"""
        INSERT INTO {p}users (
            user_login, user_pass, user_nicename, user_email, user_url,
            user_registered, display_name, user_role, avatar_url
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "editor",
            hash_password("editor2026"),
            "editor",
            "editor@workshop-cms.org",
            "http://localhost:3000",
            now,
            "Editorial Lead",
            "editor",
            "",
        ),
    )

    # 2. Core Site Options
    defaults = {
        "siteurl": "http://localhost:3000",
        "home": "http://localhost:3000",
        "blogname": ws_config.WS_DEFAULT_SITE_TITLE,
        "blogdescription": ws_config.WS_DEFAULT_TAGLINE,
        "admin_email": "admin@workshop-cms.org",
        "users_can_register": "0",
        "default_role": "subscriber",
        "posts_per_page": "6",
        "show_on_front": "posts",
        "page_on_front": "0",
        "default_comment_status": "open",
        "comment_moderation": "0",
        "permalink_structure": "/%postname%/",
        "ws_custom_accent": "#b45309",
        "ws_site_logo": "/ws-content/uploads/workshop-logo.jpg",
        "active_plugins": json.dumps(["hello-workshop.py", "workshop-seo.py"]),
        "ws_nav_menu": json.dumps(
            [
                {"label": "Home", "url": "/"},
                {"label": "About", "url": "/about/"},
                {"label": "Documentation", "url": "/documentation/"},
                {"label": "Sample Page", "url": "/sample-page/"},
            ]
        ),
    }
    for k, v in defaults.items():
        if get_option(k) is None:
            update_option(k, v)

    # 3. Media Attachments
    media_items = [
        ("Workshop CMS Banner", "workshop-banner", "/ws-content/uploads/workshop-banner.jpg", "image/jpeg"),
        ("Workshop Brand Emblem", "workshop-logo", "/ws-content/uploads/workshop-logo.jpg", "image/jpeg"),
        ("Botanical Editorial Study", "botany-flowers", "/ws-content/uploads/botany-flowers.webp", "image/webp"),
        ("Classic Typewriter Desk", "typewriter", "/ws-content/uploads/typewriter.webp", "image/webp"),
        ("Open Editorial Book", "book-image", "/ws-content/uploads/book-image.webp", "image/webp"),
    ]
    media_ids = []
    for title, slug, guid, mime in media_items:
        mid = wsdb.execute(
            f"""
            INSERT INTO {p}posts (
                post_author, post_date, post_date_gmt, post_content, post_title,
                post_excerpt, post_status, post_name, post_modified, post_modified_gmt,
                guid, post_type, post_mime_type
            ) VALUES (?, ?, ?, '', ?, '', 'inherit', ?, ?, ?, ?, 'attachment', ?)
            """,
            (admin_id, now, now, title, slug, now, now, guid, mime),
        )
        media_ids.append(mid)

    # 4. Taxonomies
    cat_general = create_or_get_term("Announcements", "category", "Official Workshop Python Framework releases and architecture notes")
    cat_hosting = create_or_get_term("public_html & Apps", "category", "Python public_html projects and App Studio engineering guides")
    cat_plugins = create_or_get_term("Plugins & Hooks", "category", "Native Python plugins, actions, filters, and REST APIs")

    tag_python = create_or_get_term("Python", "post_tag")
    tag_framework = create_or_get_term("Open Source", "post_tag")
    tag_runtime = create_or_get_term("Polyglot Runtime", "post_tag")

    # 5. Initial Posts
    post1_content = """<!-- wp:paragraph -->
<p>Welcome to <strong>Workshop</strong> — a dedicated, open-source Python Web &amp; Application Framework uniting content publishing, <code>public_html</code> web hosting, App Studio runtimes, BaaS collections, and 6-engine SQL database tooling in a single Python server.</p>
<!-- /wp:paragraph -->

<!-- wp:heading {"level":2} -->
<h2>Built in Python for Web Apps, Portals &amp; APIs</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Every subsystem in Workshop is engineered cleanly in Python: deploy full projects inside <code>public_html</code>, build App Studio MVC/SPA portals, expose dynamic BaaS REST endpoints, manage 6 SQL database engines, and extend the framework with Python hooks (<code>add_action</code>, <code>add_filter</code>, <code>add_shortcode</code>).</p>
<!-- /wp:paragraph -->

<!-- wp:quote -->
<blockquote class="wp-block-quote"><p>Write your web projects and APIs in Python, deploy cleanly via public_html and App Studio, and scale from SQLite to PostgreSQL, MySQL, or Oracle.</p></blockquote>
<!-- /wp:quote -->

<!-- wp:paragraph -->
<p>Visit the <a href="/ws-admin/">Workshop Admin Dashboard</a> to manage your <code>public_html</code> projects, launch App Studio blueprints, inspect databases, or publish headless APIs.</p>
<!-- /wp:paragraph -->"""

    p1 = wsdb.execute(
        f"""
        INSERT INTO {p}posts (
            post_author, post_date, post_date_gmt, post_content, post_title,
            post_excerpt, post_status, post_name, post_modified, post_modified_gmt, post_type, comment_count
        ) VALUES (?, ?, ?, ?, ?, ?, 'publish', ?, ?, ?, 'post', 1)
        """,
        (
            admin_id,
            now,
            now,
            post1_content,
            "Hello Workshop! Dedicated Python Web & Application Framework",
            "Introducing Workshop: a dedicated Python web framework uniting public_html hosting, App Studio, BaaS APIs, and 6-engine SQL.",
            "hello-workshop",
            now,
            now,
        ),
    )
    update_post_meta(p1, "_thumbnail_id", media_ids[0])
    set_post_terms(p1, [cat_general], "category")
    set_post_terms(p1, [tag_python, tag_framework, tag_runtime], "post_tag")

    post2_content = """<!-- wp:paragraph -->
<p>Workshop serves frontend websites and web applications directly from <code>public_html</code> and <strong>App Studio</strong>. Drop Python handlers (<code>app.py</code>), HTML/CSS/JS bundles, Node/Bun apps, or compiled services into project folders and bind custom domains with isolated environment configs.</p>
<!-- /wp:paragraph -->

<!-- wp:heading {"level":2} -->
<h2>Dedicated Public Root &amp; App Studio Runtime</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Open <strong>Public html → File Manager</strong> in Workshop Admin to edit the default framework portal or launch new client projects—or visit <strong>Studio → App Runtime</strong> to scaffold full-stack applications at <code>/apps/&lt;slug&gt;/</code>.</p>
<!-- /wp:paragraph -->"""

    p2 = wsdb.execute(
        f"""
        INSERT INTO {p}posts (
            post_author, post_date, post_date_gmt, post_content, post_title,
            post_excerpt, post_status, post_name, post_modified, post_modified_gmt, post_type
        ) VALUES (?, ?, ?, ?, ?, ?, 'publish', ?, ?, ?, 'post')
        """,
        (
            admin_id,
            "2026-11-27 10:15:00",
            "2026-11-27 10:15:00",
            post2_content,
            "Building Python & Polyglot Projects with public_html & App Studio",
            "How Workshop dispatches project folders in public_html, App Studio blueprints, and BaaS APIs directly from Python.",
            "building-with-public-html-and-app-studio",
            now,
            now,
        ),
    )
    update_post_meta(p2, "_thumbnail_id", media_ids[2])
    set_post_terms(p2, [cat_hosting], "category")
    set_post_terms(p2, [tag_runtime, tag_python], "post_tag")

    post3_content = """<!-- wp:paragraph -->
<p>Extend Workshop natively in Python using plugin modules inside <code>ws-content/plugins/</code>. Register action hooks, filter pipelines, admin pages, and REST endpoints cleanly with zero PHP runtime overhead.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>Try adding the shortcode <code>[workshop_badge text="Powered by Python"]</code> inside any post or page to see the shortcode hook pipeline in action:</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>[workshop_badge text="Open Source Workshop Python Framework"]</p>
<!-- /wp:paragraph -->"""

    p3 = wsdb.execute(
        f"""
        INSERT INTO {p}posts (
            post_author, post_date, post_date_gmt, post_content, post_title,
            post_excerpt, post_status, post_name, post_modified, post_modified_gmt, post_type
        ) VALUES (?, ?, ?, ?, ?, ?, 'publish', ?, ?, ?, 'post')
        """,
        (
            admin_id,
            "2026-11-24 08:30:00",
            "2026-11-24 08:30:00",
            post3_content,
            "Extending Workshop with Python Plugins, Hooks & Shortcodes",
            "Build custom Python extensions inside ws-content/plugins/ with full support for actions, filters, admin routes, and shortcodes.",
            "extending-workshop-with-plugins",
            now,
            now,
        ),
    )
    update_post_meta(p3, "_thumbnail_id", media_ids[3])
    set_post_terms(p3, [cat_plugins], "category")
    set_post_terms(p3, [tag_python, tag_framework], "post_tag")

    # 6. Initial Pages
    pages = [
        (
            "About",
            "about",
            """<!-- wp:paragraph -->
<p><strong>Workshop</strong> is a free, open-source Python Web &amp; Application Framework engineered with a clean modular architecture. It combines <code>public_html</code> hosting, App Studio, dynamic BaaS APIs, 6-engine SQL tools, editorial publishing, and WAF security in one runtime.</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":2} -->
<h2>Core Architecture</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Workshop organizes core state across <code>ws_posts</code>, <code>ws_options</code>, <code>ws_users</code>, and dynamic <code>ws_app_*</code> collections, paired with <code>public_html</code> project folders and an extensible REST API at <code>/ws-json/ws/v2/</code> and <code>/ws-json/app/v1/</code>.</p>
<!-- /wp:paragraph -->""",
        ),
        (
            "Documentation",
            "documentation",
            """<!-- wp:paragraph -->
<p>Welcome to the Workshop Python Framework Developer &amp; Platform Documentation.</p>
<!-- /wp:paragraph -->
<!-- wp:heading {"level":2} -->
<h2>Quick Reference</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><strong>Admin Panel:</strong> <code>/ws-admin/</code> &nbsp;·&nbsp; <strong>REST API:</strong> <code>/ws-json/ws/v2/posts</code> &nbsp;·&nbsp; <strong>BaaS API:</strong> <code>/ws-json/app/v1/</code></p>
<!-- /wp:paragraph -->
<!-- wp:paragraph -->
<p><strong>Public Root Projects:</strong> <code>public_html/</code> &nbsp;·&nbsp; <strong>Python Plugins:</strong> <code>ws-content/plugins/</code></p>
<!-- /wp:paragraph -->""",
        ),
        (
            "Sample Page",
            "sample-page",
            """<!-- wp:paragraph -->
<p>This is an example page managed inside Workshop. You can manage pages from <strong>Pages</strong> in the Workshop Dashboard, or build full Python web apps directly inside <strong>Public html</strong> and <strong>App Studio</strong>.</p>
<!-- /wp:paragraph -->""",
        ),
    ]
    for title, slug, content in pages:
        wsdb.execute(
            f"""
            INSERT INTO {p}posts (
                post_author, post_date, post_date_gmt, post_content, post_title,
                post_excerpt, post_status, post_name, post_modified, post_modified_gmt, post_type
            ) VALUES (?, ?, ?, ?, ?, '', 'publish', ?, ?, ?, 'page')
            """,
            (admin_id, now, now, content, title, slug, now, now),
        )

    # 7. Sample Comment
    wsdb.execute(
        f"""
        INSERT INTO {p}comments (
            comment_post_ID, comment_author, comment_author_email, comment_author_url,
            comment_date, comment_content, comment_approved
        ) VALUES (?, ?, ?, ?, ?, ?, '1')
        """,
        (
            p1,
            "A Workshop Contributor",
            "contributor@workshop-cms.org",
            "http://localhost:3000",
            now,
            "Hi! This is a sample comment on your first Workshop post. You can moderate, reply to, or delete comments from the Comments screen in Workshop Admin.",
        ),
    )
