#!/usr/bin/env python3
"""Build the blog, homepage, research and project catalogs, and About page.

Use new-post.sh to create a draft; serve.py to preview it without writing published
HTML; then set draft: false and run this script to build. Python stdlib + Node.js.
Node.js runs the shared, prebundled Markdown renderer.
Edit blog/posts/*.md, content/*.json, and _templates/ rather than generated HTML.
"""
from __future__ import annotations
import hashlib
import json
import subprocess
import math
import re
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
from urllib.parse import urljoin
from site_builder import escape, page, render_hubs, write_page

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "blog" / "posts"
TEMPLATE = (ROOT / "blog" / "_template.html").read_text()
AGENT_LESSON = "2026-11-25-what-is-an-agent"

_MONTHS = ["", "January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"]


def display_date(iso: str) -> str:
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", iso)
    if not m:
        return iso
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    return f"{_MONTHS[mo]} {d}, {y}" if 1 <= mo <= 12 else iso


def parse_post(path: Path) -> dict:
    source = path.read_bytes()
    text = source.decode("utf-8")
    meta: dict[str, str] = {}
    body = text
    frontmatter = re.match(r"\A---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|\Z)", text)
    if frontmatter:
        for line in frontmatter.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip()
        body = text[frontmatter.end():].lstrip("\n")
    slug = path.stem  # YYYY-MM-DD-slug
    m = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)", slug)
    file_date = m.group(1) if m else ""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]*", slug):
        raise ValueError(f"{path.name}: use YYYY-MM-DD-slug.md with lowercase letters, numbers, and hyphens")
    for field in ("title", "description"):
        if not meta.get(field):
            raise ValueError(f"{path.name}: missing {field} in frontmatter")
    post_date = meta.get("date", file_date)
    datetime.strptime(post_date, "%Y-%m-%d")
    if meta.get("draft", "false").lower() not in ("true", "false"):
        raise ValueError(f"{path.name}: draft must be true or false")
    return {
        "draft": meta.get("draft", "false").lower() == "true",
        "slug": slug,
        "title": meta.get("title", slug),
        "description": meta.get("description", ""),
        "showDescription": meta.get("show_description", "true").lower() != "false",
        "date": meta.get("date", file_date),
        "tags": meta.get("tags", ""),
        "body": body,
        "excerpt": meta.get("excerpt", "").replace(r"\n", "\n"),
        "source_sha256": hashlib.sha256(source).hexdigest(),
    }


def render_requests(requests):
    """Use the exact Markdown/template implementation used by the writer preview."""
    if not requests:
        return []
    try:
        result = subprocess.run(
            ["node", str(ROOT / "_scripts/render-markdown.mjs")],
            input=json.dumps(requests), text=True, capture_output=True, check=True, timeout=30,
        )
    except FileNotFoundError as exc:
        raise ValueError("Install Node.js 22 or newer to build the blog. No npm install is needed.") from exc
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise ValueError(f"Markdown rendering failed: {getattr(exc, 'stderr', '') or exc}") from exc
    return json.loads(result.stdout)


def render_markdown(body: str) -> str:
    return render_requests({"mode": "markdown", "body": body})


def read_time_minutes(body: str) -> str:
    words = len(re.findall(r"\S+", body))
    return f"{max(1, math.ceil(words / 200))} min"


def render_excerpt(body: str) -> str:
    return render_requests({"mode": "excerpt", "body": body})


class PreviewImage(HTMLParser):
    """Read the first rendered image, ignoring Markdown examples in code blocks."""
    def __init__(self, markup, *, local_only=False):
        super().__init__()
        self.local_only = local_only
        self.src = self.alt = ""
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        if tag != "img" or self.src:
            return
        image = dict(attrs)
        src = image.get("src", "")
        if self.local_only and (not src.startswith("/") or src.startswith("//")):
            return
        self.src = src
        self.alt = image.get("alt", "")


def listing_image(post):
    """Keep authored excerpt images in place. Otherwise use one from the article."""
    if "<img " in post["excerpt_html"]:
        return None
    image = PreviewImage(post["article_html"])
    if image.src:
        src = urljoin(post["url"], image.src)
        if src.startswith(("/", "https://", "http://")) and not src.startswith("//"):
            return {"src": src, "alt": image.alt}
    return None


def main(output: Path = ROOT, include_drafts: bool = False) -> int:
    all_posts = [parse_post(p) for p in sorted(POSTS_DIR.glob("*.md"))]
    posts = [p for p in all_posts if include_drafts or not p["draft"]]
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    for post in posts:
        post["url"] = f'/blog/{post["slug"]}/'
        post["display_date"] = display_date(post["date"])
        post["read_time"] = read_time_minutes(post["body"])

    rendered = render_requests([{"mode": "template"}] + [
        request for post in posts for request in (
            {"mode": "excerpt", "body": post["excerpt"] or post["body"]}, {"mode": "post", "post": post},
            {"mode": "tags", "tags": post["tags"]},
        )
    ])
    if rendered.pop(0) != TEMPLATE:
        raise ValueError("The article template changed. Run bash _scripts/build-markdown.sh before building.")
    for index, post in enumerate(posts):
        post["excerpt_html"], post["article_html"], post["tags"] = rendered[index * 3:index * 3 + 3]
        if post["slug"] == AGENT_LESSON:
            post.update(excerpt_html=f'<p>{escape(post["description"])}</p>',
                        kind="Interactive lesson", read_time="")
        else:
            post["listing_image"] = listing_image(post)

    # Validate the catalog before producing any article files.
    render_hubs(posts, output, preview=include_drafts)
    for post in posts:
        content = post["article_html"]
        extra_head = (f'<meta property="article:published_time" content="{post["date"]}">'
                      f'<meta name="article-source-sha256" content="{post["source_sha256"]}">')
        for tag in post["tags"]:
            extra_head += f'\n  <meta property="article:tag" content="{escape(tag["label"])}">'
        image = PreviewImage(post["excerpt_html"], local_only=True)
        if image.src:
            image_url = escape("https://clpanic.com" + image.src)
            extra_head += (f'\n  <meta property="og:image" content="{image_url}">'
                           f'\n  <meta property="og:image:alt" content="{escape(image.alt)}">'
                           f'\n  <meta name="twitter:image" content="{image_url}">'
                           f'\n  <meta name="twitter:image:alt" content="{escape(image.alt)}">')
        if post["slug"] == AGENT_LESSON:
            extra_head += f'<link rel="stylesheet" href="{escape(content["stylesheet"])}">'
            content = content["content"]
        markup = page(post["title"] + " — Charles Lee", post["description"], post["url"], content,
                      active="writing", article=True, extra_head=extra_head, preview=include_drafts,
                      large_image=bool(image.src))
        write_page(output, post["url"], markup)

    # A previously published post switched to draft must stop serving its old body.
    # Keep the route with a noindex notice; never delete an author's files or assets.
    if not include_drafts:
        for post in all_posts:
            if post["draft"] and (output / "blog" / post["slug"] / "index.html").exists():
                path = f'/blog/{post["slug"]}/'
                write_page(output, path, page("Post unavailable — Charles Lee", "This post is not currently published.", path,
                    '<header class="page-heading"><h1>Transmission interrupted.</h1><p>This post isn’t currently published.</p><a href="/blog/">Back to writing →</a></header>',
                    active="writing", extra_head='<meta name="robots" content="noindex,nofollow">'))

    print(f"Rendered {len(posts)} post(s), homepage, writing, research, projects, and about" + (" (preview)" if include_drafts else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
