"""
Workshop Frontend Content Fallback (`ws_blog_header.py`).

Renders native Python HTML views for direct CMS posts, pages, archives,
search queries, and 404 responses without relying on external themes.
"""

from typing import Any, Optional

from ws_load import load_workshop
from ws_includes.db import get_option, is_site_installed
from ws_includes.formatting import esc_html
from ws_includes.hooks import apply_filters, do_action
from ws_includes.query import WS_Query, get_post_by_id, get_post_by_slug


def _render_native_html(
    title: str,
    body_html: str,
    subtitle: str = "",
) -> str:
    site_name = esc_html(str(get_option("blogname", "Workshop")))
    tagline = esc_html(str(get_option("blogdescription", "Dedicated Python Web & Application Framework")))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc_html(title)} — {site_name}</title>
  <style>
    :root {{ color-scheme: dark; }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      background: #0b1120;
      color: #e2e8f0;
      line-height: 1.65;
    }}
    a {{ color: #38bdf8; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .ws-shell {{ max-width: 880px; margin: 0 auto; padding: 32px 20px 64px; }}
    .ws-nav {{
      display: flex; align-items: center; justify-content: space-between;
      gap: 16px; padding-bottom: 20px; border-bottom: 1px solid #1e293b; margin-bottom: 32px;
    }}
    .ws-brand {{ display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 18px; color: #f8fafc; }}
    .ws-nav-links {{ display: flex; gap: 16px; align-items: center; font-size: 14px; }}
    .ws-btn {{
      background: #0284c7; color: #ffffff; padding: 8px 14px;
      border-radius: 6px; font-weight: 600; font-size: 13px;
    }}
    .ws-btn:hover {{ background: #0369a1; text-decoration: none; }}
    .ws-card {{
      background: #111827; border: 1px solid #1f2937; border-radius: 10px;
      padding: 28px; margin-bottom: 20px;
    }}
    h1 {{ margin: 0 0 10px; font-size: 28px; color: #f8fafc; }}
    h2 {{ margin: 0 0 8px; font-size: 20px; color: #f1f5f9; }}
    .ws-meta {{ color: #94a3b8; font-size: 13px; margin-bottom: 18px; }}
    .ws-footer {{ margin-top: 40px; padding-top: 20px; border-top: 1px solid #1e293b; color: #64748b; font-size: 13px; }}
  </style>
</head>
<body>
  <div class="ws-shell">
    <header class="ws-nav">
      <a class="ws-brand" href="/">{site_name}</a>
      <nav class="ws-nav-links">
        <a href="/">Framework Home</a>
        <a href="/ws-admin/public-html">public_html</a>
        <a href="/ws-admin/app-studio">App Studio</a>
        <a class="ws-btn" href="/ws-admin/">Admin Console</a>
      </nav>
    </header>
    {f'<p class="ws-meta">{esc_html(subtitle)}</p>' if subtitle else ''}
    {body_html}
    <footer class="ws-footer">{site_name} &middot; {tagline}</footer>
  </div>
</body>
</html>"""


def _render_post_detail(post: dict[str, Any]) -> str:
    content_html = post.get("content_rendered") or post.get("post_content") or ""
    body = f"""
    <article class="ws-card">
      <h1>{esc_html(post.get("post_title", "Untitled"))}</h1>
      <div class="ws-meta">Published {esc_html(str(post.get("post_date", ""))[:10])} &middot; By {esc_html(post.get("author_name", "Workshop"))}</div>
      <div>{content_html}</div>
    </article>"""
    return _render_native_html(post.get("post_title", "Post"), body)


def _render_post_list(title: str, posts: list[dict[str, Any]], empty_msg: str) -> str:
    if not posts:
        body = f'<div class="ws-card"><h1>{esc_html(title)}</h1><p>{esc_html(empty_msg)}</p></div>'
    else:
        cards = []
        for p in posts:
            cards.append(
                f"""<article class="ws-card">
                  <h2><a href="{esc_html(p.get('permalink', '/'))}">{esc_html(p.get('post_title', 'Untitled'))}</a></h2>
                  <div class="ws-meta">{esc_html(str(p.get('post_date', ''))[:10])} &middot; {esc_html(p.get('author_name', 'Workshop'))}</div>
                  <p>{esc_html(p.get('excerpt_rendered', ''))}</p>
                </article>"""
            )
        body = f"<h1>{esc_html(title)}</h1>" + "\n".join(cards)
    return _render_native_html(title, body)


def ws_main(
    path: str,
    query: dict[str, str],
    current_user: Optional[dict[str, Any]] = None,
) -> tuple[int, str, str, dict[str, str]]:
    """Execute the fallback Workshop frontend query with native Python rendering."""
    load_workshop()
    if not is_site_installed():
        return 302, "text/html", "", {"Location": "/ws-admin/install"}
    do_action("ws", path, query)

    per_page = int(get_option("posts_per_page", "6") or 6)
    paged = int(query.get("paged", "1")) if str(query.get("paged", "1")).isdigit() else 1

    # Plain permalink ?p=123
    if query.get("p", "").isdigit():
        post = get_post_by_id(int(query["p"]))
        if post:
            return 200, "text/html; charset=utf-8", _render_post_detail(post), {}

    # Search ?s=...
    if query.get("s"):
        search_term = query["s"].strip()
        q = WS_Query(post_type="post", posts_per_page=per_page, paged=paged, search=search_term)
        return (
            200,
            "text/html; charset=utf-8",
            _render_post_list(f"Search Results: {search_term}", q.posts, "No matching content found."),
            {},
        )

    clean = path.strip("/")
    if not clean:
        q = WS_Query(post_type="post", posts_per_page=per_page, paged=paged)
        return (
            200,
            "text/html; charset=utf-8",
            _render_post_list("Published Content", q.posts, "No public_html project mounted at /."),
            {},
        )

    parts = clean.split("/")
    if parts[0] == "category" and len(parts) >= 2:
        slug = parts[1]
        q = WS_Query(post_type="post", posts_per_page=per_page, paged=paged, category_slug=slug)
        return (
            200,
            "text/html; charset=utf-8",
            _render_post_list(f"Category: {slug.replace('-', ' ').title()}", q.posts, "No posts in this category."),
            {},
        )

    if parts[0] == "tag" and len(parts) >= 2:
        slug = parts[1]
        q = WS_Query(post_type="post", posts_per_page=per_page, paged=paged, tag_slug=slug)
        return (
            200,
            "text/html; charset=utf-8",
            _render_post_list(f"Tag: {slug.replace('-', ' ').title()}", q.posts, "No posts with this tag."),
            {},
        )

    target_slug = parts[-1]
    post = get_post_by_slug(target_slug)
    if post:
        return 200, "text/html; charset=utf-8", _render_post_detail(post), {}

    custom = apply_filters("ws_template_redirect", None, path, query, current_user)
    if custom is not None:
        return custom

    body = f"""
    <div class="ws-card">
      <h1>404 — Route Not Found</h1>
      <p>The requested path <code style="color:#38bdf8;">{esc_html(path)}</code> was not found.</p>
      <p><a class="ws-btn" href="/">Back to Home</a></p>
    </div>"""
    return 404, "text/html; charset=utf-8", _render_native_html("404 Not Found", body), {}
