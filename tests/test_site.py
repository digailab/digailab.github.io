"""Offline checks for contributors and the generated Pages artifact."""

from html import escape
from html.parser import HTMLParser
import tomllib
import unittest
from urllib.parse import unquote, urljoin, urlsplit

import build


class ContentTests(unittest.TestCase):
    def setUp(self):
        self.project = tomllib.loads((build.ROOT / "templates/project.toml").read_text())

    def test_template_and_external_page(self):
        build.validate(self.project, "test-project")
        for key in build.HOSTED:
            with self.subTest(key=key), self.assertRaises(ValueError):
                build.validate({k: v for k, v in self.project.items() if k != key}, "test")
        external = {k: self.project[k] for k in build.REQUIRED}
        external["page"] = "https://example.org/paper/"
        build.validate(external, "test")
        del external["paper"]
        with self.assertRaises(ValueError):
            build.validate(external, "test")

    def test_publication_and_code_link_labels(self):
        example = dict(self.project, slug="example", cover="/art.webp",
                       paper="https://neurips.cc/virtual/2026/loc/sydney/poster/123",
                       code="https://openaccess.thecvf.com/supplement.zip")
        example.pop("pdf", None)
        html = build.make_card(example, "/", False)
        self.assertIn("Poster</a>", html)
        self.assertIn("Code (ZIP)</a>", html)
        self.assertNotIn("i-github", html)
        self.assertEqual(build.publication_button({**example, "pdf": "https://example.org/paper.pdf"})[0], "pdf")

    def test_distinguish_project_resources(self):
        for field in ("restricted_code", "related_code", "reading_list"):
            with self.subTest(field=field):
                sample = dict(self.project, code="https://example.org/code")
                with self.assertRaises(ValueError):
                    build.validate({**sample, field: "https://example.org/other"}, "test")
                sample.pop("code")
                with self.assertRaises(ValueError):
                    build.validate({**sample, field: "http://example.org/other"}, "test")

    def test_reject_invalid_metadata(self):
        for key, value in [
            ("paper", "javascript:alert(1)"), ("page", "http://example.org"),
            ("code", "//example.org"), ("demo", "https://"), ("data", "https://bad url"),
            ("authors", []), ("year", "2026"), ("topics", ["invalid"]), ("summary", " "),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                build.validate({**self.project, key: value}, "test")
        with self.assertRaises(ValueError):
            build.validate(self.project, "../test")

    def test_chart_and_citation(self):
        p = dict(self.project, doi="10.0000/abc", pages="1--12")
        bib = build.citation(dict(p, slug="test"))
        self.assertIn("10.0000/abc", bib)
        self.assertIn("1--12", bib)
        self.assertEqual(build.comparison(p, True), "")
        chart = dict(metric="Accuracy", baseline="Example", score=85, baseline_score=75,
                     source="https://example.org/table", table=1)
        p["comparison"] = chart
        build.validate(p, "test")
        self.assertIn("85%", build.comparison(p, True))
        for key, value in [("score", 101), ("table", -1), ("source", "file:///bad")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                build.validate(dict(p, comparison={**chart, key: value}), "test")

    def test_escape_content_and_fallback_language(self):
        text = '"<script>alert(1)</script> & data"'
        p = dict(self.project, slug="test", cover="/cover.png", name=text,
                 title=text, authors=[text], method=text, summary=text, bibtex=text)
        p.pop("summary_zh", None)
        self.assertEqual(build.local(p, "summary", True), escape(text))
        for html in (build.make_card(p, "/", False), build.project_html(p, "/", False)):
            self.assertNotIn("<script>", html)
            self.assertIn(escape(text), html)


class Document(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.ids = set()
        self.links = set()
        self.languages = {}
        self.feed(file.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for attr in ("href", "src"):
            if attr in attrs:
                self.links.add(attrs[attr])
        if tag == "a" and "hreflang" in attrs:
            self.languages[attrs["hreflang"]] = attrs["href"]


class PublishedSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projects = build.load_projects()
        cls.docs = {file: Document(file) for file in build.OUT.rglob("*.html")}

    def test_project_routes_and_translations(self):
        for home, other, lang in [("/", "/zh/", "zh-Hans"), ("/zh/", "/", "en")]:
            root = build.OUT / home.lstrip("/")
            index = self.docs[root / "index.html"]
            self.assertEqual(index.languages[lang], other)
            for p in self.projects:
                route = f"projects/{p['slug']}/"
                file = root / route / "index.html"
                with self.subTest(home=home, route=route):
                    self.assertIn(p.get("page", home + route), index.links)
                    self.assertIn(p["paper"], index.links)
                    if "page" in p:
                        self.assertFalse(file.exists())
                    else:
                        self.assertEqual(self.docs[file].languages[lang], other + route)
                        self.assertIn(p["paper"], self.docs[file].links)

    def test_project_titles_and_summaries(self):
        for home in ("/", "/zh/"):
            html = (build.OUT / home.lstrip("/") / "index.html").read_text()
            for p in self.projects:
                with self.subTest(project=p["slug"], home=home):
                    href = p.get("page", f"{home}projects/{p['slug']}/")
                    title = escape(p["title"])
                    summary = build.local(p, "summary", home == "/zh/")
                    self.assertIn(f'<h3 lang="en"><a href="{escape(href)}">{title}</a></h3>', html)
                    self.assertIn(f'<p><strong lang="en">TL;DR</strong> {summary}</p>', html)
                    if "restricted_code" in p:
                        self.assertIn(f'href="{href}#resources"', html)
                        self.assertNotIn(p["restricted_code"], html)
                    for key in p.keys() & {"code", "related_code", "reading_list"}:
                        self.assertIn(f'href="{escape(p[key])}"', html)

    def test_local_links_and_fragments(self):
        # A separate project site may share the organization's github.io host.
        external = {p[key] for p in self.projects for key in ("page", "website") if key in p}
        internal = {}
        for file, document in self.docs.items():
            base = build.ORIGIN + "/" + file.relative_to(build.OUT).as_posix()
            for href in document.links - external:
                url = urlsplit(urljoin(base, href))
                if url.netloc == urlsplit(build.ORIGIN).netloc:
                    internal.setdefault((url.path, url.fragment), file)
        for (path, fragment), file in internal.items():
            with self.subTest(file=file, path=path, fragment=fragment):
                target = (build.OUT / unquote(path.lstrip("/"))).resolve()
                self.assertTrue(target.is_relative_to(build.OUT))
                if target.is_dir():
                    target /= "index.html"
                self.assertTrue(target.is_file(), str(target))
                if fragment:
                    linked = self.docs.get(target) or Document(target)
                    self.assertIn(unquote(fragment), linked.ids)

    def test_no_editorial_files(self):
        for file in build.OUT.rglob("*"):
            if file.is_file():
                self.assertNotIn(file.suffix, {".toml", ".md", ".py", ".yml", ".yaml"}, str(file))
            self.assertNotIn(file.relative_to(build.OUT).parts[0], {".github", ".git", "templates", "tests"})
