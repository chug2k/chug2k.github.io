"""Exercise author-facing publishing behavior against isolated source/output trees."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import site_builder

spec = importlib.util.spec_from_file_location("blog_builder", SCRIPTS / "build-blog.py")
blog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blog)


class RenderedContent(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags = []
        self.list_depth = self.max_list_depth = 0
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        if tag in ("ul", "ol"):
            self.list_depth += 1
            self.max_list_depth = max(self.max_list_depth, self.list_depth)

    def handle_endtag(self, tag):
        if tag in ("ul", "ol"):
            self.list_depth -= 1


class PublishingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "source"
        self.output = Path(self.temp.name) / "public"
        self.posts = self.root / "blog/posts"
        self.posts.mkdir(parents=True)
        for name in ("_templates", "content"):
            shutil.copytree(site_builder.ROOT / name, self.root / name)
        (self.root / "content/research.json").write_text("[]")
        catalog_path = self.root / "content/catalog.json"
        catalog = json.loads(catalog_path.read_text())
        catalog["writing"] = [
            {"title": "July field guide", "url": "/july-guide/", "date": "2026-07-01",
             "kind": "Guide", "description": "A standalone guide."},
            {"title": "June field guide", "url": "/june-guide/", "date": "2026-06-10",
             "kind": "Guide", "description": "An earlier standalone guide."},
        ]
        catalog_path.write_text(json.dumps(catalog))
        self.original_root = site_builder.ROOT
        self.original_posts = blog.POSTS_DIR
        site_builder.ROOT = self.root
        blog.POSTS_DIR = self.posts

    def tearDown(self):
        site_builder.ROOT = self.original_root
        blog.POSTS_DIR = self.original_posts
        self.temp.cleanup()

    def post(self, slug, title, *, draft=None, tags="", body="A useful observation."):
        flag = f"draft: {str(draft).lower()}\n" if draft is not None else ""
        if tags:
            flag += f"tags: {tags}\n"
        path = self.posts / f"{slug}.md"
        path.write_text(f"---\ntitle: {title}\ndescription: Notes on {title}.\ndate: {slug[:10]}\n{flag}---\n\n{body}\n")
        return path

    def test_publication_updates_home_and_archive_but_excludes_drafts(self):
        self.post("2026-10-01-first", "First transmission")  # Existing editor: no draft field.
        self.post("2026-10-02-second", "Second transmission", draft=False)
        self.post("2026-10-03-secret", "Unfinished transmission", draft=True)
        blog.main(self.output)
        home = (self.output / "index.html").read_text()
        archive = (self.output / "blog/index.html").read_text()
        self.assertLess(home.index("Second transmission"), home.index("First transmission"))
        self.assertIn("First transmission", archive)
        for text in (home, archive):
            self.assertNotIn("Unfinished transmission", text)
            self.assertNotIn("feed.xml", text)
        self.assertFalse((self.output / "blog/2026-10-03-secret/index.html").exists())
        self.assertFalse((self.output / "feed.xml").exists())

    def test_coda_players_enhance_only_pages_with_demo_links(self):
        demo = "/coda/embed.html?demo=stock"
        for name in ("coda/widgets.js", "assets/site.css"):
            asset = self.root / name
            asset.parent.mkdir(exist_ok=True)
            asset.write_text(name)
        js = hashlib.sha256(b"coda/widgets.js").hexdigest()[:12]
        css = hashlib.sha256(b"assets/site.css").hexdigest()[:12]
        script = f'<script defer src="/coda/widgets.js?v={js}"></script>'
        self.post("2026-10-01-tune", "Listen", tags="Research",
                  body=f"[Play both]({demo})\n\n<!--more-->\n\n[Try a loop](/coda/embed.html?demo=sum)")
        self.post("2026-10-02-plain", "Plain", body=f'An ordinary [link](/coda/).\n\n<a href="{demo}">HTML</a>')
        blog.main(self.output)
        for path in ("index.html", "blog/index.html", "blog/tags/research/index.html", "blog/2026-10-01-tune/index.html"):
            html = (self.output / path).read_text()
            self.assertEqual(html.count(script), 1)
            self.assertIn(f'href="/assets/site.css?v={css}"', html)
            self.assertIn(f'<a href="{demo}">Play both</a>', html)
        for path in ("making/index.html", "blog/2026-10-02-plain/index.html"):
            self.assertNotIn(script, (self.output / path).read_text())

    def test_article_can_keep_description_only_in_metadata(self):
        path = self.post("2026-10-02-tune", "A tune")
        path.write_text(path.read_text().replace("title: A tune", "title: A tune\nshow_description: false"))
        self.post("2026-10-01-plain", "Plain")
        blog.main(self.output)
        article = (self.output / "blog/2026-10-02-tune/index.html").read_text()
        self.assertNotIn('class="post-description"', article)
        self.assertIn('<meta name="description" content="Notes on A tune.">', article)
        other = (self.output / "blog/2026-10-01-plain/index.html").read_text()
        self.assertIn('<p class="post-description">Notes on Plain.</p>', other)

    def test_custom_excerpt_can_feature_a_demo_from_later_in_the_article(self):
        path = self.post("2026-10-01-coda", "Coda", body="The story.\n\n[Play it](/coda/embed.html?demo=stock)")
        lead = r"Can you hear it?\n\n[Listen](/coda/embed.html?demo=stock)"
        path.write_text(path.read_text().replace("title: Coda", f"title: Coda\nexcerpt: {lead}"))
        blog.main(self.output)
        home = (self.output / "index.html").read_text()
        full = (self.output / "blog/2026-10-01-coda/index.html").read_text()
        self.assertIn("<p>Can you hear it?</p>", home)
        self.assertIn('href="/coda/embed.html?demo=stock">Listen</a>', home)
        self.assertNotIn("The story.", home)
        self.assertIn("The story.", full)
        self.assertNotIn("Can you hear it?", full)

    def test_listings_show_first_photo_beyond_the_break_without_more_text(self):
        slug = "2026-10-02-gallery"
        self.post(slug, "Gallery", tags="LinkedIn", body=(
            "Opening.\n\n<!--more-->\n\nFull article only.\n\n"
            "![Salt & pepper](/blog/assets/first.jpg)\n\n![Another](/blog/assets/second.jpg)"))
        blog.main(self.output)
        for name in ("index.html", "blog/index.html", "blog/tags/linkedin/index.html"):
            html = (self.output / name).read_text()
            self.assertIn("Opening.", html)
            self.assertNotIn("Full article only.", html)
            self.assertEqual(html.count('src="/blog/assets/first.jpg"'), 1)
            self.assertNotIn("second.jpg", html)
            self.assertIn(f'class="entry-photo" href="/blog/{slug}/"', html)
            self.assertIn('alt="Salt &amp; pepper" loading="lazy"', html)
        article = (self.output / f"blog/{slug}/index.html").read_text()
        self.assertIn("Full article only.", article)
        self.assertEqual(article.count('src="/blog/assets/first.jpg"'), 1)
        self.assertEqual(article.count('src="/blog/assets/second.jpg"'), 1)

    def test_listing_photos_respect_custom_excerpts_and_ignore_code_examples(self):
        path = self.post("2026-10-02-picture", "Picture", body=(
            "Article only.\n\n```\n![example](/sample.jpg)\n```\n\n![Real](photos/real.jpg)"))
        path.write_text(path.read_text().replace("title: Picture", "title: Picture\nexcerpt: Short intro."))
        self.post("2026-10-01-plain", "Plain", body="No photo here.")
        blog.main(self.output)
        html = (self.output / "index.html").read_text()
        self.assertIn("Short intro.", html)
        self.assertNotIn("Article only.", html)
        self.assertNotIn("sample.jpg", html)
        self.assertEqual(html.count('class="entry-photo"'), 1)
        self.assertIn('src="/blog/2026-10-02-picture/photos/real.jpg"', html)

    def test_tag_archives_use_public_excerpts_and_retire_when_empty(self):
        slug = "2026-10-02-study"
        self.post(slug, "Study", tags="Research, research, User studies",
                  body="Intro.\n\n[![A plot](/blog/assets/plot.png)](/blog/assets/plot.png)\n\n<!--more-->\n\nFull text.")
        self.post("2026-10-03-unfinished", "Private study", tags="Research", draft=True)
        self.post("2026-10-01-untagged", "Unrelated article")
        blog.main(self.output)
        archive = self.output / "blog/tags/research/index.html"
        article = self.output / f"blog/{slug}/index.html"
        for path in (self.output / "index.html", self.output / "blog/index.html", archive, article):
            html = path.read_text()
            self.assertEqual(html.count('rel="tag" href="/blog/tags/research/"'), 1)
            self.assertIn('href="/blog/tags/user-studies/"', html)
            self.assertEqual(html.count('<img src="/blog/assets/plot.png"'), 1)
        self.assertTrue((self.output / "blog/tags/user-studies/index.html").exists())
        for text in ("Full text.", "Private study", "Unrelated article"):
            self.assertNotIn(text, archive.read_text())
        html = article.read_text()
        self.assertIn("Full text.", html)
        self.assertIn('property="article:tag" content="Research"', html)
        self.assertIn('property="og:image" content="https://clpanic.com/blog/assets/plot.png"', html)
        self.assertIn('property="og:image:alt" content="A plot"', html)
        self.assertIn('name="twitter:card" content="summary_large_image"', html)

        self.post(slug, "Study")
        blog.main(self.output)
        self.assertIn('name="robots" content="noindex,follow"', archive.read_text())
        self.assertNotIn("Intro.", archive.read_text())
        self.assertNotIn('property="og:image"', article.read_text())

    def test_preview_includes_draft_with_noindex_and_does_not_publish_it(self):
        self.post("2026-10-03-draft", "A draft", draft=True)
        blog.main(self.output, include_drafts=True)
        preview = (self.output / "blog/2026-10-03-draft/index.html").read_text()
        self.assertIn('name="robots" content="noindex,nofollow"', preview)
        self.assertIn("Local preview", preview)
        self.assertIn("A draft", (self.output / "index.html").read_text())
        self.assertFalse((self.root / "blog/2026-10-03-draft/index.html").exists())

    def test_homepage_limits_recent_posts_and_archive_keeps_older_posts(self):
        for day in range(1, 11):
            self.post(f"2026-10-{day:02}-post", f"Article {day:02}")
        blog.main(self.output)
        home = (self.output / "index.html").read_text()
        archive = (self.output / "blog/index.html").read_text()
        self.assertIn("Article 10", home)
        self.assertIn("Article 03", home)
        self.assertNotIn("Article 02", home)
        self.assertIn("All posts →", home)
        self.assertIn("Article 01", archive)
        self.assertNotIn("More articles", home)

    def test_rebuild_replaces_retired_library_with_archive_redirect(self):
        old_page = self.output / "library/index.html"
        old_page.parent.mkdir(parents=True)
        for preview in (False, True):
            with self.subTest(preview=preview):
                old_page.write_text("<h1>The library</h1>")
                blog.main(self.output, include_drafts=preview)
                tags = RenderedContent(old_page.read_text()).tags
                self.assertIn(("meta", {"http-equiv": "refresh", "content": "0; url=/blog/"}), tags)
                self.assertIn(("a", {"href": "/blog/"}), tags)
                self.assertIn(("meta", {"name": "robots", "content": "noindex,follow"}), tags)
                home = (self.output / "index.html").read_text()
                self.assertNotIn('href="/library/"', home)

    def test_research_versions_keep_one_study_url_and_only_list_released_files(self):
        catalog = self.root / "content/research.json"
        study = {
            "slug": "study-one", "author": "An Author", "description": "A study of change costs.",
            "release_url": "https://example.org/releases/{version}",
            "asset_base": "https://example.org/files/{version}/",
            "versions": [{"version": "v1", "date": "2026-10-01", "title": "First title",
                          "status": "Preprint", "files": {"Paper (PDF)": "paper.pdf"}}],
        }
        catalog.write_text(json.dumps([study]))
        blog.main(self.output)
        path = self.output / "research/study-one/index.html"
        self.assertNotIn("Earlier versions", path.read_text())

        study["versions"].insert(0, {
            "version": "v2", "date": "2026-11-02", "title": "Revised & retitled", "status": "Preprint",
            "files": {"Paper (PDF)": "paper.pdf", "Technical report (PDF)": "technical-report.pdf",
                      "Public evidence (ZIP)": "data.zip"},
        })
        other = dict(study, slug="second-study", versions=study["versions"][1:])
        catalog.write_text(json.dumps([other, study]))
        blog.main(self.output)
        detail = path.read_text()
        index = (self.output / "research/index.html").read_text()
        self.assertIn('<h1>Revised &amp; retitled</h1>', detail)
        self.assertIn('<h3>First title</h3>', detail)
        for version in ("v1", "v2"):
            self.assertIn(f'id="{version}"', detail)
            self.assertIn(f'href="https://example.org/releases/{version}"', detail)
            self.assertIn(f'href="https://example.org/files/{version}/paper.pdf"', detail)
        for file in ("technical-report.pdf", "data.zip"):
            self.assertIn(f'/files/v2/{file}"', detail)
            self.assertNotIn(f'/files/v1/{file}"', detail)
        self.assertIn('rel="canonical" href="https://clpanic.com/research/study-one/"', detail)
        self.assertIn('href="/research/study-one/#paper"', index)
        self.assertEqual(detail.count('id="paper"'), 1)
        self.assertLess(detail.index('id="paper"'), detail.index('id="version-history"'))
        self.assertLess(index.index('href="/research/study-one/"'), index.index('href="/research/second-study/"'))
        self.assertTrue((self.output / "research/second-study/index.html").is_file())
        self.assertIn('href="/research/" aria-current="page"', detail)
        self.assertIn('href="/research/">Research</a>', (self.output / "index.html").read_text())

    def test_public_working_draft_has_stable_files_and_keeps_all_releases(self):
        study = {
            "slug": "one", "author": "An Author", "description": "First description",
            "asset_base": "https://github.com/author/one/releases/download/{version}/",
            "release_url": "https://github.com/author/one/releases/tag/{version}",
            "versions": [{"version": tag, "title": f"Published {tag}", "date": "2026-10-01",
                          "status": "Preprint", "files": {"Paper (PDF)": "paper.pdf",
                          "Public evidence (ZIP)": "evidence.zip"}} for tag in ["v2", "v1"]],
        }
        catalog = self.root / "content/research.json"
        folder = self.root / "research/one/working-draft"
        folder.mkdir(parents=True)
        (folder / "paper.pdf").write_bytes(b"%PDF-1.4\n%%EOF")
        (folder / "phone.txt").write_text("A new study\n\nAn Author\n20 December 2026\n\n"
                                           "Abstract\n\nA < B & C\n\nMP₁    Time\n 12    3 μs\n")
        # Files by themselves must not change the study's current edition.
        catalog.write_text(json.dumps([study]))
        site_builder.render_research(self.output)
        detail = self.output / "research/one/index.html"
        self.assertNotIn("working-draft", detail.read_text())
        self.assertFalse((detail.parent / "working-draft/index.html").exists())

        study["working_draft"] = {"title": "A new study", "date": "2026-12-20", "phone_edition": True,
                                  "description": "Six apps", "update": "Timing in progress."}
        catalog.write_text(json.dumps([study]))
        site_builder.render_research(self.output)
        index = (self.output / "research/index.html").read_text()
        current, history = detail.read_text().split('id="version-history"')
        for html in (index, current):
            self.assertIn("A new study", html)
            self.assertIn("Working draft", html)
            self.assertIn("20 December 2026", html)
            self.assertIn('href="/research/one/working-draft/"', html)
            self.assertNotIn("/releases/", html)
            self.assertNotIn("evidence.zip", html)
        self.assertIn('href="/research/one/working-draft/paper.pdf">Read PDF', index)
        self.assertIn('href="/research/one/working-draft/paper.pdf" download', current)
        self.assertIn('href="/research/one/working-draft/phone.txt" download', current)
        self.assertEqual(current.count("data-read-pdf="), 1)
        self.assertIn("Timing in progress.", current)
        self.assertIn("Published versions", history)
        for tag in ("v2", "v1"):
            self.assertIn(f'id="{tag}"', history)
            self.assertIn(f"/releases/tag/{tag}", history)
            self.assertIn(f"/releases/download/{tag}/paper.pdf", history)
            self.assertIn(f"/releases/download/{tag}/evidence.zip", history)
        phone = (detail.parent / "working-draft/index.html").read_text()
        self.assertIn('href="phone.txt" download', phone)
        self.assertIn("A &lt; B &amp; C", phone)
        self.assertIn("<pre>MP₁    Time\n 12    3 μs</pre>", phone)

    def test_working_preprint_with_a_supplement_needs_no_phone_edition_or_release(self):
        study = {
            "slug": "study", "author": "An Author", "description": "Study summary",
            "working_draft": {"title": "A first preprint", "date": "2026-12-20",
                              "status": "Working preprint", "supplement": "Data & analysis",
                              "cli_url": "https://example.org/tool"},
            "versions": [],
        }
        catalog = self.root / "content/research.json"
        catalog.write_text(json.dumps([study]))
        blog.main(self.output)
        index = (self.output / "research/index.html").read_text()
        detail = (self.output / "research/study/index.html").read_text()
        for html in (index, detail):
            self.assertIn("Working preprint", html)
            self.assertIn('href="/research/study/working-draft/supplement.zip" download', html)
            self.assertNotIn("Phone edition", html)
            self.assertNotIn("release notes", html)
        self.assertIn('href="/research/study/#paper"', index)
        self.assertIn('href="/research/study/working-draft/paper.pdf" data-read-pdf="Paper · Working preprint"', detail)
        self.assertIn('href="https://example.org/tool"', detail)
        self.assertIn("Data &amp; analysis (ZIP)", detail)
        self.assertNotIn("version-history", detail)
        self.assertFalse((self.output / "research/study/working-draft/index.html").exists())

        del study["working_draft"]
        catalog.write_text(json.dumps([study]))
        with self.assertRaisesRegex(ValueError, "working draft or at least one published version"):
            site_builder.research_studies(self.root)

    def test_zenodo_preprint_supersedes_draft_without_losing_older_editions(self):
        draft = {"title": "Old draft", "date": "2026-12-20", "archived": True, "phone_edition": True,
                 "supplement": "Draft data", "update": "Tests in progress."}
        current = {"version": "1.0", "date": "2026-12-21", "title": "New preprint", "phone_edition": True,
                   "status": "Preprint", "doi": "10.5281/zenodo.12345",
                   "files": {"Paper (PDF)": "New.pdf", "Supplement (ZIP)": "New-data.zip"}}
        older = {"version": "v1", "title": "Original", "date": "2026-11-01", "status": "Preprint",
                 "files": {"Paper (PDF)": "original.pdf"}}
        study = {"slug": "one", "author": "An Author", "description": "Current results",
                 "asset_base": "https://github.com/author/one/releases/download/{version}/",
                 "release_url": "https://github.com/author/one/releases/tag/{version}",
                 "working_draft": draft, "versions": [current, older]}
        catalog = self.root / "content/research.json"
        catalog.write_text(json.dumps([study]))
        folder = self.root / "research/one"
        (folder / "1.0").mkdir(parents=True)
        (folder / "1.0/New.pdf").write_bytes(b"%PDF-1.4\n%%EOF")
        (folder / "1.0/phone.txt").write_text("New preprint\n\nAn Author\n\nUpdated paper.\n")
        (folder / "working-draft").mkdir()
        (folder / "working-draft/phone.txt").write_text("Old draft\n\nAn Author\n\nOriginal text.\n")
        site_builder.render_research(self.output)
        index = (self.output / "research/index.html").read_text()
        page = self.output / "research/one"
        featured, history = (page / "index.html").read_text().split('id="version-history"')
        record = "https://zenodo.org/records/12345"
        for html in (index, featured):
            self.assertIn("New preprint", html)
            self.assertIn('href="https://doi.org/10.5281/zenodo.12345"', html)
            self.assertIn(f'href="{record}">Preprint 1.0 on Zenodo', html)
            self.assertIn(f'href="{record}/files/New-data.zip?download=1"', html)
            self.assertIn('href="/research/one/1.0/"', html)
            self.assertNotIn("working-draft", html)
            self.assertNotIn("Tests in progress", html)
        self.assertIn('href="/research/one/1.0/New.pdf" data-read-pdf=', featured)
        self.assertIn(f'href="{record}/files/New.pdf?download=1" download', featured)
        self.assertIn('href="/research/one/1.0/phone.txt" download', featured)
        updated = (page / "1.0/index.html").read_text()
        self.assertIn("Updated paper.", updated)
        self.assertIn('href="/research/one/#paper"', updated)
        self.assertIn("10.5281/zenodo.12345", updated)
        self.assertLess(history.index('id="working-draft"'), history.index('id="v1"'))
        self.assertIn('/working-draft/paper.pdf" data-read-pdf=', history)
        self.assertIn('/working-draft/supplement.zip" download', history)
        self.assertIn('/working-draft/phone.txt" download', history)
        self.assertIn('/releases/download/v1/original.pdf', history)
        self.assertNotIn('id="paper"', history)
        phone = (page / "working-draft/index.html").read_text()
        self.assertIn('href="/research/one/#working-draft"', phone)
        self.assertIn("Old draft", phone)
        study["versions"] = []
        catalog.write_text(json.dumps([study]))
        with self.assertRaisesRegex(ValueError, "working draft or at least one published version"):
            site_builder.research_studies(self.root)

    def test_only_the_current_study_page_cites_its_local_preprint_pdf(self):
        study = {"slug": "one", "author": "An Author", "description": "First.\n\nSecond & third.\n\nCost < time.",
                 "versions": [{"version": version, "date": "2026-12-21", "title": 'Cost & "time"',
                               "doi": f"10.5281/zenodo.{record}", "status": "Preprint",
                               "files": {"Paper (PDF)": "paper.pdf"}}
                              for version, record in [("2.0", 22), ("1.0", 11)]]}
        (self.root / "content/research.json").write_text(json.dumps([study]))
        with self.assertRaisesRegex(ValueError, "sync the published paper PDF"):
            site_builder.render_research(self.output)
        folder = self.root / "research/one/2.0"
        folder.mkdir(parents=True)
        (folder / "paper.pdf").write_bytes(b"%PDF-1.4\n%%EOF")
        site_builder.render_research(self.output)
        index = (self.output / "research/index.html").read_text()
        self.assertNotIn("citation_", index)
        self.assertIn('href="/research/one/"', index)
        self.assertIn('href="/research/one/2.0/paper.pdf">Read PDF', index)
        self.assertNotIn('/research/one/#paper', index)
        self.assertNotIn('/research/one/1.0/', index)
        self.assertNotIn('Cost &lt; time.', index)
        detail = (self.output / "research/one/index.html").read_text()
        for html in (index, detail):
            self.assertIn('<p>First.</p>\n<p>Second &amp; third.</p>', html)
        self.assertIn('<meta name="description" content="First.">', detail)
        self.assertIn('<h2 id="abstract">Abstract</h2>', detail)
        self.assertIn('href="#paper"', detail)
        self.assertIn('<p>Cost &lt; time.</p>', detail)
        self.assertLess(detail.index('Cost &lt; time.'), detail.index('id="paper"'))
        self.assertEqual(detail.count('name="citation_'), 5)
        metadata = {a["name"]: a["content"] for tag, a in RenderedContent(detail).tags
                    if tag == "meta" and a.get("name", "").startswith("citation_")}
        self.assertEqual(metadata, {
            "citation_author": "An Author", "citation_title": 'Cost & "time"',
            "citation_publication_date": "2026/12/21", "citation_doi": "10.5281/zenodo.22",
            "citation_pdf_url": "https://clpanic.com/research/one/2.0/paper.pdf",
        })

    def test_smaller_web_pdf_keeps_original_download_and_cache(self):
        edition = {"version": "1.0", "title": "Paper", "date": "2026-12-21",
                   "doi": "10.5281/zenodo.22", "status": "Preprint", "web_pdf": "web.pdf",
                   "files": {"Paper (PDF)": "original.pdf", "Appendix (PDF)": "appendix.pdf"}}
        study = {"slug": "one", "author": "An Author", "description": "Abstract", "versions": [edition]}
        (self.root / "content/research.json").write_text(json.dumps([study]))
        folder = self.root / "research/one/1.0"
        folder.mkdir(parents=True)
        for file in edition["files"].values():
            (folder / file).touch()
        self.assertEqual(next(site_builder.release_assets(study, edition))[2], Path("research/one/1.0/original.pdf"))
        with self.assertRaisesRegex(ValueError, "Missing web PDF"):
            site_builder.render_research(self.output)
        (folder / "web.pdf").touch()
        site_builder.render_research(self.output)
        index = (self.output / "research/index.html").read_text()
        detail = (self.output / "research/one/index.html").read_text()
        self.assertIn('href="/research/one/1.0/web.pdf">Read PDF', index)
        self.assertIn('name="citation_pdf_url" content="https://clpanic.com/research/one/1.0/web.pdf"', detail)
        self.assertIn('href="/research/one/1.0/web.pdf" data-read-pdf=', detail)
        self.assertIn('href="/research/one/1.0/appendix.pdf" data-read-pdf=', detail)
        self.assertIn('href="https://zenodo.org/records/22/files/original.pdf?download=1" download', detail)
        for filename in ("../draft.pdf", "web.txt", "https://example.org/test.pdf"):
            with self.subTest(filename=filename), self.assertRaisesRegex(ValueError, "web PDF filename"):
                site_builder.paper_link(study, dict(edition, web_pdf=filename))

    def test_zenodo_downloads_require_a_record_doi_and_plain_filename(self):
        for doi, name in [("10.5281/zenodo.123/other", "paper.pdf"), ("example.org", "paper.pdf"),
                          ("10.5281/zenodo.123", "../draft.pdf"),
                          ("10.5281/zenodo.123", "https://example.org/paper.pdf")]:
            with self.subTest(doi=doi, filename=name), self.assertRaises(ValueError):
                edition = {"version": "1.0", "doi": doi, "files": {"Paper (PDF)": name}}
                list(site_builder.release_assets({"slug": "one"}, edition))

    def test_research_reader_keeps_original_downloads_and_only_embeds_cached_releases(self):
        base = "https://github.com/author/study/releases/download/{version}/"
        study = {"slug": "study-one", "asset_base": base}
        edition = {"version": "v2", "files": {"Paper (PDF)": "paper.pdf",
                   "Technical report (PDF)": "technical-report.pdf", "Evidence (ZIP)": "data.zip"}}
        folder = self.root / "research/study-one/v2"
        folder.mkdir(parents=True)
        (folder / "paper.pdf").write_bytes(b"%PDF-1.4\n%%EOF")
        (folder / "data.zip").touch()
        html = site_builder.release_files(study, edition, featured=True)
        links = [attrs for tag, attrs in RenderedContent(html).tags if tag == "a"]
        self.assertEqual([link["href"] for link in links if "data-read-pdf" in link],
                         ["/research/study-one/v2/paper.pdf"])
        self.assertEqual([link["href"] for link in links if "data-read-pdf" not in link],
                         [base.format(version="v2") + name for name in edition["files"].values()])
        self.assertIn("Read paper", html)
        self.assertIn('aria-label="Download Paper (PDF), v2"', html)
        older = site_builder.release_files(study, dict(edition, version="v1"))
        self.assertNotIn("data-read-pdf", older)
        self.assertIn("/download/v1/paper.pdf", older)

    def test_pdf_cache_only_accepts_simple_public_github_release_paths(self):
        base = "https://github.com/author/study/releases/download/{version}/"
        for host, tag, name in [(base, "..", "paper.pdf"), (base, "v1", "../draft.pdf"),
                                (base, "v1", "https://example.org/paper.pdf"),
                                ("https://example.org/", "v1", "paper.pdf")]:
            with self.subTest(base=host, tag=tag, filename=name):
                study = {"slug": "example", "asset_base": host}
                edition = {"version": tag, "files": {"Paper": name}}
                self.assertIsNone(next(site_builder.release_assets(study, edition))[2])

    def test_posts_and_standalone_articles_share_one_chronology(self):
        self.post("2026-06-18-middle", "June notebook entry")
        self.post("2026-06-01-older", "Older notebook entry")
        self.post("2026-07-01-same-day", "Same-day notebook entry")
        blog.main(self.output)
        for path in ("index.html", "blog/index.html"):
            page = (self.output / path).read_text()
            self.assertLess(page.index("July field guide"), page.index("Same-day notebook entry"))
            self.assertLess(page.index("Same-day notebook entry"), page.index("June notebook entry"))
            self.assertLess(page.index("June notebook entry"), page.index("June field guide"))
            self.assertLess(page.index("June field guide"), page.index("Older notebook entry"))

    def test_homepage_excerpt_uses_article_body_and_respects_explicit_break(self):
        body = "The **opening** paragraph.\n\nA second paragraph.\n\n<!--more-->\n\nThe rest of the story."
        self.post("2026-10-01-post", "An article", body=body)
        blog.main(self.output)
        home = (self.output / "index.html").read_text()
        self.assertIn("The <strong>opening</strong> paragraph.", home)
        self.assertIn("A second paragraph.", home)
        self.assertNotIn("The rest of the story.", home)
        article = (self.output / "blog/2026-10-01-post/index.html").read_text()
        self.assertIn("The rest of the story.", article)
        self.assertNotIn("&lt;!--more--&gt;", article)
        default = blog.render_excerpt("One.\n\nTwo.\n\nThree.\n\nFour.\n\nFive.")
        self.assertIn("Four.", default)
        self.assertNotIn("Five.", default)

    def test_withdrawing_published_post_replaces_stale_body(self):
        self.post("2026-10-01-post", "Public then withdrawn", body="Unique original body.")
        blog.main(self.output)
        self.post("2026-10-01-post", "Public then withdrawn", draft=True, body="Unique original body.")
        blog.main(self.output)
        result = (self.output / "blog/2026-10-01-post/index.html").read_text()
        self.assertNotIn("Unique original body", result)
        self.assertIn("noindex", result)
        self.assertIn("isn’t currently published", result)
        self.assertTrue((self.posts / "2026-10-01-post.md").exists())

    def test_rebuilding_is_deterministic_and_metadata_is_escaped(self):
        self.post("2026-10-01-post", 'A "quote" & <experiment>', body="A literal {{TITLE}} placeholder.")
        blog.main(self.output)
        first = {str(p): p.read_bytes() for p in self.output.rglob("*") if p.is_file()}
        blog.main(self.output)
        second = {str(p): p.read_bytes() for p in self.output.rglob("*") if p.is_file()}
        self.assertEqual(first, second)
        content = (self.output / "blog/2026-10-01-post/index.html").read_text()
        self.assertIn("A &quot;quote&quot; &amp; &lt;experiment&gt;", content)
        self.assertIn("A literal {{TITLE}} placeholder.", content)

    def test_invalid_frontmatter_fails_before_writing(self):
        path = self.post("2026-10-01-post", "Broken metadata")
        path.write_text(path.read_text().replace("date: 2026-10-01", "date: 2026-99-01"))
        with self.assertRaises(ValueError):
            blog.main(self.output)
        self.assertFalse(self.output.exists())

    def test_dashes_in_title_do_not_end_frontmatter(self):
        self.post("2026-10-01-post", "A thought --- continued", body="The whole article.")
        blog.main(self.output)
        article = (self.output / "blog/2026-10-01-post/index.html").read_text()
        self.assertIn("A thought --- continued", article)
        self.assertIn("The whole article.", article)

    def test_tables_render_in_posts_with_formatting_and_alignment(self):
        body = """# At a glance

| Paddle | Price | Verdict |
| :--- | ---: | :---: |
| **Spitfire** | $109.99 | [Demo](https://example.com) |
| `<b>` | $220 | Soft \\| stable |

The story continues.
"""
        self.post("2026-10-01-post", "A comparison", body=body)
        blog.main(self.output)
        article = (self.output / "blog/2026-10-01-post/index.html").read_text()
        self.assertIn('role="region" aria-label="At a glance table" tabindex="0"', article)
        self.assertIn('<th scope="col" class="table-align-right">Price</th>', article)
        self.assertIn('<td class="table-align-left"><strong>Spitfire</strong></td>', article)
        self.assertIn('<td class="table-align-center"><a href="https://example.com">Demo</a></td>', article)
        self.assertIn('<code>&lt;b&gt;</code>', article)
        self.assertIn('Soft | stable</td>', article)
        self.assertIn('<p>The story continues.</p>', article)
        home = (self.output / "index.html").read_text()
        self.assertNotIn("Scroll sideways", home)

    def test_table_optional_outer_pipes_and_short_rows(self):
        result = blog.render_markdown("Name | Price\n--- | ---:\nFirst | $100\nSecond |\nThird | $200 | extra\n# Next section")
        self.assertEqual(result.count('<table>'), 1)
        self.assertIn('<td class="table-align-right"></td>', result)
        self.assertNotIn('extra', result)
        self.assertIn('<h2>Next section</h2>', result)

    def test_pipe_prose_and_fenced_examples_are_not_tables(self):
        for body in ("A | B\nnot | separators", "A | B\n--- | --- | ---", "```md\n| A | B |\n| --- | --- |\n```"):
            with self.subTest(body=body):
                self.assertNotIn('<table>', blog.render_markdown(body))

    def test_visual_editor_markdown_retains_lists_checks_strike_and_link_queries(self):
        body = """# Main section

Some **bold**, *italic*, ~~struck~~, and [a link](https://example.org/?a=1&b=2).

* Parent item
  * Child item
* [x] Done
* [ ] To do

> A quote.

![A photo](/assets/favicon.svg)
"""
        rendered = blog.render_markdown(body)
        tree = RenderedContent(rendered)
        self.assertEqual(tree.max_list_depth, 2)
        self.assertIn('<s>struck</s>', rendered)
        self.assertIn('<h2>Main section</h2>', rendered)
        self.assertEqual([a['href'] for t, a in tree.tags if t == 'a'], ['https://example.org/?a=1&b=2'])
        checks = [a for t, a in tree.tags if t == 'input']
        self.assertEqual(len(checks), 2)
        self.assertTrue(all(a['type'] == 'checkbox' and 'disabled' in a for a in checks))
        self.assertIn('checked', checks[0])
        self.assertNotIn('checked', checks[1])
        self.assertIn(('img', {'src': '/assets/favicon.svg', 'alt': 'A photo', 'loading': 'lazy'}), tree.tags)

    def test_raw_html_and_unsafe_link_protocols_do_not_execute(self):
        rendered = blog.render_markdown('<script>alert(1)</script>\n\n[Click](javascript:alert(1))\n\n![file](file:///etc/passwd)')
        tree = RenderedContent(rendered)
        self.assertFalse(any(t in ('script', 'iframe') for t, a in tree.tags))
        self.assertFalse(any(a.get('href', '').startswith('javascript:') or a.get('src', '').startswith('file:') for t, a in tree.tags))
        self.assertIn('&lt;script&gt;', rendered)

    def test_excerpt_marker_in_code_is_preserved(self):
        body = 'Opening.\n\n```html\n<!--more-->\n```\n\nStill the intro.\n\n<!--more-->\n\nThe rest.'
        rendered = blog.render_markdown(body)
        self.assertEqual(rendered.count('&lt;!--more--&gt;'), 1)
        self.assertNotIn('<p>&lt;!--more--&gt;</p>', rendered)
        excerpt = blog.render_excerpt(body)
        self.assertIn('Still the intro.', excerpt)
        self.assertNotIn('The rest.', excerpt)

    def test_generated_page_identifies_the_exact_published_source(self):
        path = self.post('2026-10-01-post', 'A saved revision', body='Café 🐩')
        blog.main(self.output)
        article = (self.output / 'blog/2026-10-01-post/index.html').read_text()
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertIn(f'name="article-source-sha256" content="{digest}"', article)
        path.write_text(path.read_text().replace('Café', 'Changed'))
        blog.main(self.output)
        article = (self.output / 'blog/2026-10-01-post/index.html').read_text()
        self.assertNotIn(digest, article)

    def test_interactive_lesson_republishes_visual_edits_at_its_original_url(self):
        slug = "2026-11-25-what-is-an-agent"
        source = self.original_posts / f"{slug}.md"
        path = self.posts / source.name
        manuscript = source.read_text()
        marker = "<!-- passage: standfirst -->\n"
        start = manuscript.index(marker) + len(marker)
        end = manuscript.index("\n\n", start)
        path.write_text(manuscript[:start] + "Choose **one** <paper boat>." + manuscript[end:])
        blog.main(self.output)
        article = (self.output / "blog" / slug / "index.html").read_text()
        self.assertIn("Choose <strong>one</strong> &lt;paper boat&gt;.", article)
        self.assertIn('id="toy-advance"', article)
        self.assertIn('href="/admin/?edit=what-is-an-agent"', article)
        self.assertNotIn("data-passage=", article)
        self.assertEqual(article.count('<section class="reveal"'), 3)
        self.assertNotIn('id="builder"', article)
        bundle = self.original_root / "assets/lessons/driving-cockpit.min.js"
        camera_version = hashlib.sha256(bundle.read_bytes()).hexdigest()[:12]
        self.assertIn(f"/assets/lessons/{bundle.name}?v={camera_version}", article)
        self.assertIn('class="site-header"', article)
        self.assertIn('class="site-footer"', article)
        self.assertIn('href="/assets/site.css"', article)
        self.assertIn('class="lesson-contents"', article)
        for section in ("vending", "field-notes", "account-simulation"):
            self.assertIn(f'href="#{section}"', article)
            self.assertIn(f'<section class="reveal" id="{section}"', article)
        self.assertNotIn("what-is-an-agent.css", (self.output / "index.html").read_text())
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertIn(f'name="article-source-sha256" content="{digest}"', article)


if __name__ == "__main__":
    unittest.main()
