"""Shared page layout and curated catalog. No runtime or third-party packages."""
from __future__ import annotations

import hashlib
import html
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parent.parent


def escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def template(name: str, **values: str) -> str:
    source = (ROOT / "_templates" / name).read_text()
    # Single-pass substitution keeps literal {{tokens}} in articles intact.
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: values[m[1]], source)


def safe_url(value: str) -> str:
    parts = urlsplit(value)
    if parts.scheme not in ("", "https", "http") or (not parts.scheme and not value.startswith("/")) or value.startswith("//"):
        raise ValueError(f"Catalog URL must be a root-relative path or HTTP(S) URL: {value!r}")
    return escape(value)


def versioned_asset(url: str) -> str:
    source = ROOT / url.lstrip("/")
    if not source.is_file():
        return url
    return f"{url}?v={hashlib.sha256(source.read_bytes()).hexdigest()[:12]}"


def page(title: str, description: str, path: str, content: str, *, active: str = "", article: bool = False, extra_head: str = "", preview: bool = False, large_image: bool = False) -> str:
    # Coda demos start as regular Markdown links, including in the homepage excerpt.
    coda = 'href="/coda/embed.html?demo=' in content
    if coda:
        extra_head += f'\n  <script defer src="{versioned_asset("/coda/widgets.js")}"></script>'
    nav = "".join(f'<a href="{url}"' + (' aria-current="page"' if key == active else '') + f'>{label}</a>' for key, label, url in [
        ("writing", "Blog", "/"), ("research", "Research", "/research/"),
        ("projects", "Projects", "/making/"), ("about", "About", "/about/")])
    markup = template("base.html", TITLE=escape(title), DESCRIPTION=escape(description), PATH=escape(path),
                    NAV=nav, CONTENT=content, OG_TYPE="article" if article else "website",
                    CARD="summary_large_image" if large_image else "summary",
                    WRITER_URL="/admin/?edit=" + escape(path.strip("/").split("/")[-1]) if article else "/admin/",
                    WRITER_LABEL="Edit this post" if article else "Write",
                    EXTRA_HEAD=extra_head + ('<meta name="robots" content="noindex,nofollow">' if preview else ''),
                    PREVIEW_BANNER='<div class="preview-banner">Local preview · includes drafts · not published</div>' if preview else '')
    if coda:
        markup = markup.replace('href="/assets/site.css"', f'href="{versioned_asset("/assets/site.css")}"', 1)
    return markup


def write_page(output: Path, path: str, markup: str) -> None:
    dest = output / path.strip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(line.rstrip() for line in markup.splitlines()) + "\n")


def reading_row(item: dict, *, post: bool = False) -> str:
    meta = item.get("display_date", item.get("kind", "Project"))
    if post:
        meta = f'<time datetime="{escape(item["date"])}">{escape(meta)}</time> · {escape(item["read_time"])} read'
        if item.get("draft"):
            meta += ' · <strong>Draft</strong>'
    else:
        meta = escape(meta)
    return (f'<article class="writing-row"><div class="row-meta">{meta}</div><div>'
            f'<h3><a href="{safe_url(item["url"])}">{escape(item["title"])}</a></h3>'
            f'<p>{escape(item["description"])}</p></div><span class="row-arrow" aria-hidden="true">↗</span></article>')


def project_card(item: dict, *, full: bool = False) -> str:
    secondary = (f'<a class="text-link" href="{safe_url(item["secondary_url"])}">{escape(item["secondary_label"])} ↗</a>' if item.get("secondary_url") else '')
    image = (f'<img class="project-image" src="{safe_url(item["image"])}" alt="{escape(item["image_alt"])}" width="640" height="480" loading="lazy">' if item.get("image") and full else '')
    detail = f'<p>{escape(item["detail"])}</p>' if full else ''
    return (f'<article class="project-card {"case-study" if full else ""}">{image}<div class="project-copy">'
            f'<p class="project-medium">{escape(item["medium"])}</p><h3>{escape(item["title"])}</h3>'
            f'<p>{escape(item["description"])}</p>{detail}<div class="project-links">'
            f'<a class="text-link" href="{safe_url(item["url"])}">{escape(item["link_label"])} →</a>{secondary}</div></div></article>')


def blog_entry(item: dict) -> str:
    meta = escape(item.get("kind", "Article"))
    if item.get("date"):
        published = date.fromisoformat(item["date"])
        label = f'{published:%B} {published.day}, {published.year}'
        meta = f'<time datetime="{escape(item["date"])}">{label}</time>'
        if item.get("read_time"):
            meta += f' · {escape(item["read_time"])} read'
        elif item.get("kind"):
            meta += f' · {escape(item["kind"])}'
        if item.get("draft"):
            meta += ' · <strong>Draft</strong>'
    for tag in item.get("tags", []):
        meta += ' · ' + tag["link"]
    excerpt = item.get("excerpt_html") or ''.join(f'<p>{escape(p)}</p>' for p in item.get("excerpt", [item["description"]]))
    url = safe_url(item["url"])
    image = item.get("listing_image")
    if image:
        excerpt += (f'<a class="entry-photo" href="{url}" aria-label="Read {escape(item["title"])}">'
                    f'<img src="{safe_url(image["src"])}" alt="{escape(image["alt"])}" loading="lazy"></a>')
    return (f'<article class="blog-entry"><p class="row-meta">{meta}</p>'
            f'<h2><a href="{url}">{escape(item["title"])}</a></h2>'
            f'<div class="entry-excerpt prose">{excerpt}</div>'
            f'<a class="text-link" href="{url}">Continue reading <span aria-hidden="true">→</span>'
            f'<span class="sr-only">: {escape(item["title"])}</span></a></article>')


def render_tag_archives(posts: list[dict], output: Path, *, preview: bool) -> None:
    groups = {}
    for post in posts:
        for tag in post.get("tags", []):
            groups.setdefault(tag["slug"], (tag["label"], []))[1].append(post)
    for slug, (label, matches) in groups.items():
        path = f"/blog/tags/{slug}/"
        listing = template("tag.html", LABEL=escape(label), ARTICLES="".join(blog_entry(p) for p in matches))
        write_page(output, path, page(f"{label} — Writing by Charles Lee", f"Posts tagged {label} by Charles Lee",
                                      path, listing, active="writing", preview=preview))
    # Withdrawing or retagging the last post must also retire its public excerpt.
    for old in (output / "blog/tags").glob("*/index.html"):
        if old.parent.name not in groups and 'id="tag-archive"' in old.read_text():
            old.write_text(template("library.html"))


def current_edition(study: dict) -> dict:
    draft = study.get("working_draft")
    if draft and not draft.get("archived"):
        return draft
    return study["versions"][0]


def research_studies(root: Path) -> list[dict]:
    """Only explicitly catalogued public editions belong on the research pages."""
    studies = json.loads((root / "content/research.json").read_text())
    slugs = set()
    for study in studies:
        slug = study["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in slugs:
            raise ValueError(f"Invalid or repeated research slug: {slug!r}")
        slugs.add(slug)
        tags = [edition["version"] for edition in study["versions"]]
        draft = study.get("working_draft")
        if not tags and (not draft or draft.get("archived")):
            raise ValueError(f"{slug}: provide a working draft or at least one published version")
        if not all(tags) or len(tags) != len(set(tags)) or "working-draft" in tags:
            raise ValueError(f"{slug}: give each published version its own tag")
    return sorted(studies, key=lambda s: current_edition(s)["date"], reverse=True)


def zenodo_record(doi: str) -> str:
    match = re.fullmatch(r"10\.5281/zenodo\.([0-9]+)", doi)
    if not match:
        raise ValueError(f"Expected a Zenodo DOI, got {doi!r}")
    return f"https://zenodo.org/records/{match[1]}"


def edition_byline(study: dict, edition: dict) -> str:
    published = date.fromisoformat(edition["date"])
    when = f'<time datetime="{published.isoformat()}">{published.day} {published:%B %Y}</time>'
    author = escape(study["author"])
    if "doi" in edition:
        doi = edition["doi"]
        record = zenodo_record(doi)
        if study.get("author_url"):
            author = f'<a href="{safe_url(study["author_url"])}">{author}</a>'
        return (f'<span class="study-citation"><span>{author} · {when}</span>'
                f'<a href="{record}">{escape(edition["status"])} {escape(edition["version"])} on Zenodo</a>'
                f'<a href="https://doi.org/{doi}">DOI {doi}</a></span>')
    if "version" in edition:
        tag = edition["version"]
        url = study["release_url"].replace("{version}", quote(tag, safe=""))
        status = (f'{escape(edition["status"])} <a href="{safe_url(url)}">{escape(tag)}'
                  '<span class="sr-only"> release notes</span></a>')
    else:
        status = f'<strong>{escape(edition.get("status", "Working draft"))}</strong>'
    return f'{author} · {status} · {when}'


def release_assets(study: dict, edition: dict, *, for_web: bool = False):
    """Keep downloads and cache sync tied to the originals, even with a smaller reader copy."""
    if "doi" in edition:
        base = zenodo_record(edition["doi"]) + "/files/"
    else:
        base = study["asset_base"].replace("{version}", quote(edition["version"], safe=""))
    cacheable = "doi" in edition or re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+/releases/download/[\w.-]+/", base)
    for index, (label, filename) in enumerate(edition["files"].items()):
        if "doi" in edition:
            if not re.fullmatch(r"[\w-][\w.-]*", filename):
                raise ValueError(f"Expected a Zenodo filename, got {filename!r}")
            url = base + filename + "?download=1"
        else:
            url = urljoin(base, filename)
        pdf = None
        if (cacheable
                and re.fullmatch(r"[\w-][\w.-]*\.pdf", filename, re.IGNORECASE)
                and re.fullmatch(r"[\w-][\w.-]*", edition["version"])):
            pdf = Path("research") / study["slug"] / edition["version"] / filename
        if for_web and index == 0 and "web_pdf" in edition:
            web_pdf = edition["web_pdf"]
            if not pdf or not re.fullmatch(r"[\w-][\w.-]*\.pdf", web_pdf, re.IGNORECASE):
                raise ValueError(f"Expected a local web PDF filename, got {web_pdf!r}")
            pdf = pdf.with_name(web_pdf)
            if not (ROOT / pdf).is_file():
                raise ValueError(f"Missing web PDF: {pdf}")
        yield label, url, pdf


def paper_link(study: dict, edition: dict) -> str:
    """Link to the main PDF, falling back to the study if no local file is available."""
    if "version" in edition:
        _, _, pdf = next(release_assets(study, edition, for_web=True))
    else:
        pdf = Path("research") / study["slug"] / "working-draft/paper.pdf"
    if pdf and (ROOT / pdf).is_file():
        return "/" + pdf.as_posix()
    if "doi" in edition:
        raise ValueError(f'{study["slug"]}: sync the published paper PDF before building')
    return f'/research/{study["slug"]}/#paper'


def citation_meta(study: dict, edition: dict, paper_url: str) -> str:
    """Cite only the current preprint and the same public PDF as the research index."""
    if "doi" not in edition:
        return ""
    fields = {
        "title": edition["title"],
        "author": study["author"],
        "publication_date": date.fromisoformat(edition["date"]).strftime("%Y/%m/%d"),
        "doi": edition["doi"],
        "pdf_url": "https://clpanic.com" + paper_url,
    }
    return ''.join(f'\n  <meta name="citation_{key}" content="{escape(value)}">' for key, value in fields.items())


def research_file(name: str, version: str, url: str, download: str, *, style="text-link", fmt="PDF") -> str:
    reader = f' data-read-pdf="{escape(name)} · {escape(version)}"' if fmt == "PDF" else ""
    return template("research-file.html", STYLE=style, URL=safe_url(url), READER=reader,
                    READ="Read paper" if name == "Paper" else escape(name),
                    NAME=escape(f"{name} ({fmt})"), VERSION=escape(version), DOWNLOAD=safe_url(download))


def edition_path(study: dict, edition: dict) -> str:
    tag = edition.get("version", "working-draft")
    if not re.fullmatch(r"[\w-][\w.-]*", tag):
        raise ValueError(f"Invalid edition directory: {tag!r}")
    return f'/research/{study["slug"]}/{tag}/'


def release_files(study: dict, edition: dict, *, featured: bool = False) -> str:
    version = edition.get("version") or edition.get("status", "Working draft")
    files = []
    if "version" in edition:
        for label, download, pdf in release_assets(study, edition, for_web=True):
            style = "button" if featured and not files else "text-link"
            if pdf and (ROOT / pdf).is_file():
                name = label.removesuffix(" (PDF)")
                files.append(research_file(name, version, "/" + pdf.as_posix(), download, style=style))
            else:
                files.append(f'<a class="{style}" href="{safe_url(download)}">{escape(label)}</a>')
    else:
        path = edition_path(study, edition)
        pdf_url = path + "paper.pdf"
        files.append(research_file("Paper", version, pdf_url, pdf_url, style="button" if featured else "text-link"))
        if edition.get("supplement"):
            files.append(f'<a class="text-link" href="{path}supplement.zip" download>'
                         f'{escape(edition["supplement"])} (ZIP)</a>')
    if edition.get("phone_edition"):
        path = edition_path(study, edition)
        files.insert(1, research_file("Phone edition", version, path, path + "phone.txt", fmt="TXT"))
    if edition.get("cli_url"):
        files.append(f'<a class="text-link" href="{safe_url(edition["cli_url"])}">CLI on GitHub ↗</a>')
    anchor = ' id="paper"' if featured else ''
    return f'<div class="research-files"{anchor}>' + ''.join(files) + '</div>'


def index_files(study: dict, edition: dict) -> str:
    links = []
    if edition.get("phone_edition"):
        links.append(f'<a class="text-link" href="{edition_path(study, edition)}">Phone edition</a>')
    if "version" in edition:
        links.extend(f'<a class="text-link" href="{safe_url(url)}">{escape(label)}</a>'
                     for label, url, _ in release_assets(study, edition)
                     if urlsplit(url).path.lower().endswith(".zip"))
    elif edition.get("supplement"):
        links.append(f'<a class="text-link" href="{edition_path(study, edition)}supplement.zip" download>'
                     'Supplement (ZIP)</a>')
    return "".join(links)


def phone_edition(study: dict, edition: dict, study_path: str) -> str:
    """Reflow the phone copy's prose, keeping aligned data and code in fixed-width type."""
    source = ROOT / edition_path(study, edition).strip("/") / "phone.txt"
    title, credits, text = source.read_text(encoding="utf-8").strip().split("\n\n", 2)
    blocks = []
    for block in text.split("\n\n"):
        if "  " in block or "=>" in block or " = " in block:
            tag = "pre"
        elif len(block) <= 60 and not block.endswith(".") and not block.startswith("But "):
            tag = "h2"
        else:
            tag = "p"
        blocks.append(f'<{tag}>{escape(block)}</{tag}>')
    if "version" in edition:
        byline = edition_byline(study, edition)
    else:
        byline = f'{escape(credits)} · <strong>{escape(edition.get("status", "Working draft"))}</strong>'
    anchor = "paper" if edition is current_edition(study) else edition.get("version", "working-draft")
    return template("research-phone.html", STUDY=study_path, TITLE=escape(title), BYLINE=byline,
                    ANCHOR=escape(anchor), TEXT="\n".join(blocks))


def render_research(output: Path, *, preview: bool = False) -> None:
    head = '<link rel="stylesheet" href="/assets/research.css?v=7">'
    entries = []
    for study in research_studies(ROOT):
        current = current_edition(study)
        path = f'/research/{study["slug"]}/'
        title = escape(current["title"])
        heading, _, subtitle = title.partition(" — ")
        if subtitle:
            heading += f' <span class="study-subtitle"><span class="sr-only">— </span>{subtitle}</span>'
        paragraphs = current.get("description", study["description"]).split("\n\n")
        rendered = [f'<p>{escape(paragraph)}</p>' for paragraph in paragraphs]
        excerpt = "\n".join(rendered[:2])
        paper_url = paper_link(study, current)
        byline = edition_byline(study, current)
        draft = study.get("working_draft")
        version = current.get("version", "working-draft")
        update = f'<p class="post-meta">{escape(current["update"])}</p>' if current.get("update") else ""
        files = release_files(study, current, featured=True)
        extra_links = index_files(study, current)
        if current is draft:
            earlier = study["versions"]
            history_label = "Published versions"
        else:
            earlier = study["versions"][1:]
            if draft:
                earlier.append(draft)
                earlier.sort(key=lambda edition: edition["date"], reverse=True)
            history_label = "Earlier versions"
        for edition in [current, *earlier]:
            if edition.get("phone_edition"):
                phone_path = edition_path(study, edition)
                phone = phone_edition(study, edition, path)
                description = edition.get("description", study["description"]).split("\n\n", 1)[0]
                write_page(output, phone_path, page(edition["title"] + " — Phone edition", description, phone_path,
                                                    phone, active="research", preview=preview, extra_head=head))
        entries.append(f'<article class="blog-entry"><h2><a href="{path}">{heading}</a></h2>'
                       f'<p class="row-meta">{byline}</p><div class="study-description">{excerpt}</div>'
                       '<div class="study-links">'
                       f'<a class="text-link" href="{safe_url(paper_url)}">Read PDF <span aria-hidden="true">→</span>'
                       f'<span class="sr-only"> of {title}</span></a>{extra_links}</div></article>')
        rows = ""
        for edition in earlier:
            tag = edition.get("version", "working-draft")
            links = release_files(study, edition)
            rows += (f'<li id="{escape(tag)}"><h3>{escape(edition["title"])}</h3>'
                     f'<p class="post-meta">{edition_byline(study, edition)}</p>{links}</li>')
        history = (f'<section class="version-history" aria-labelledby="version-history">'
                   f'<h2 id="version-history">{history_label}</h2><ol>{rows}</ol></section>') if rows else ''
        content = template("research-study.html", VERSION=escape(version), TITLE=heading,
                           BYLINE=byline, ABSTRACT="\n".join(rendered), UPDATE=update,
                           FILES=files, HISTORY=history)
        write_page(output, path, page(current["title"] + " — " + study["author"], paragraphs[0], path, content,
                                      active="research", preview=preview, extra_head=head + citation_meta(study, current, paper_url)))
    index = template("research.html", STUDIES="".join(entries))
    write_page(output, "/research/", page("Research — Charles Lee", "Research by Charles Lee", "/research/", index,
                                          active="research", preview=preview, extra_head=head))


def render_hubs(posts: list[dict], output: Path, *, preview: bool = False) -> None:
    catalog = json.loads((ROOT / "content" / "catalog.json").read_text())
    # Validate every destination before rendering; broken internal paths are checked separately.
    def validate(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key.endswith("url") or key == "image":
                    if item:
                        safe_url(item)
                else:
                    validate(item)
        elif isinstance(value, list):
            for item in value:
                validate(item)
    validate(catalog)
    render_research(output, preview=preview)
    render_tag_archives(posts, output, preview=preview)
    articles = sorted([*posts, *catalog['writing']],
                      key=lambda item: (item.get('date', ''), item['url']), reverse=True)
    home = template("home.html", ARTICLES=''.join(blog_entry(p) for p in articles[:8]) or '<p>No articles yet.</p>',
                    ARCHIVE_LINK='<a class="text-link archive-link" href="/blog/">All posts →</a>' if len(articles) > 8 else '')
    write_page(output, '/', page('Charles Lee — Blog', 'Software, AI, pickleball, and whatever I take apart next. Articles and build notes by Charles Lee.', '/', home, active='writing', preview=preview))
    writing = template('writing.html', ARTICLES=''.join(blog_entry(p) for p in articles) or '<p>No articles yet.</p>')
    write_page(output, '/blog/', page('Writing — Charles Lee', 'Build notes, essays, and useful rabbit holes. What I tried, what broke, and what I learned.', '/blog/', writing, active='writing', preview=preview))
    # Replace the old hub in existing builds, including previews already running.
    write_page(output, '/library/', template('library.html'))
    bench = ''.join(f'<article><span class="bench-status">{escape(p["status"])}</span><h3>{escape(p["title"])}</h3><p>{escape(p["description"])}</p><p class="row-meta">{escape(p["notes"])}</p></article>' for p in catalog['bench'])
    projects = template('projects.html', PROJECTS=''.join(project_card(p, full=True) for p in catalog['projects']),
                        APPS=''.join(reading_row(p) for p in catalog['apps']), BENCH=bench, BENCH_COUNT=str(len(catalog['bench'])))
    write_page(output, '/making/', page('Projects — Charles Lee', 'Selected apps, interactive stories, and experiments with AI, with build notes and working demos.', '/making/', projects,
                                      active='projects', preview=preview, extra_head='<link rel="stylesheet" href="/assets/workshop-search.css?v=1">'))
    write_page(output, '/about/', page('About — Charles Lee', 'I make small things and write them up. How I work, and where else I am on the internet.', '/about/', template('about.html'), active='about', preview=preview))
