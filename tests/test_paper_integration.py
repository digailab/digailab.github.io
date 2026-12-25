"""Check the contributor starter and the Markdown pages in a built site."""

from html import escape
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import build
from paper_markdown import render


class StarterTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.folder = root / "projects/example"
        shutil.copytree(build.ROOT / "templates/paper", self.folder)
        (root / "templates").mkdir()
        shutil.copyfile(build.ROOT / "templates/paper.html", root / "templates/paper.html")
        self.enterContext(patch.object(build, "ROOT", root))
        self.project, = build.load_projects()
        self.metadata = {key: self.project[key] for key in build.REQUIRED | {"booktitle"}}

    def test_starter_and_translation_fallback(self):
        self.assertTrue(self.project["markdown"])
        for zh, name in [(False, "page.md"), (True, "page.zh.md")]:
            source = self.folder / name
            page = build.project_html(self.project, "/zh/" if zh else "/", zh)
            content, toc = render(source.read_text(encoding="utf-8"), self.folder, "example")
            self.assertIn(content, page)
            for anchor, label in toc:
                self.assertIn(f'href="#{anchor}">{escape(label)}</a>', page)
        (self.folder / "page.zh.md").unlink()
        (self.folder / "page.md").write_text("## Example\nEnglish fallback", encoding="utf-8")
        fallback = build.project_html(self.project, "/zh/", True)
        self.assertIn("English fallback", fallback)
        self.assertIn('href="/zh/#projects"', fallback)

    def test_metadata_and_page_modes(self):
        build.validate(self.metadata, "example", markdown=True)
        with self.assertRaises(ValueError):
            build.validate(self.metadata, "example", markdown=False)
        for fields in [dict(page="https://example.org/"), dict(pdf="http://example.org/"),
                       dict(arxiv="javascript:alert(1)")]:
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                build.validate({**self.metadata, **fields}, "example", markdown=True)
        missing = self.metadata.copy()
        del missing["booktitle"]
        with self.assertRaises(ValueError):
            build.validate(missing, "example", markdown=True)

    def test_affiliations_and_corresponding_authors(self):
        base = dict(self.metadata, authors=["A & B", "C"])
        refs = dict(affiliations=["One", "Two"], author_affiliations=[[1, 2], [2]])
        for fields in [{}, refs, dict(corresponding=[1]), dict(refs, corresponding=[1, 2])]:
            build.validate({**base, **fields}, "example", markdown=True)
        paper = dict(base, slug="example", markdown=True, cover="/cover.jpg")
        self.assertNotIn('class="institutions"', build.project_html(paper, "/", False))
        with_credits = build.project_html(dict(paper, **refs, corresponding=[1]), "/", False)
        self.assertIn("A &amp; B<sup>1,2,*</sup>", with_credits)
        self.assertIn("<sup>2</sup>Two", with_credits)
        invalid = [
            dict(affiliations=["One"]), dict(author_affiliations=[[1], [1]]),
            dict(refs, affiliations=["One", " "]), dict(refs, author_affiliations=[[1]]),
            dict(refs, author_affiliations=[[1], [1], [2]]),
        ]
        for bad in [[], [0], [3], [-1], [True], ["1"], 1]:
            invalid.extend([dict(corresponding=bad), dict(refs, author_affiliations=[[1], bad])])
        for fields in invalid:
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                build.validate({**base, **fields}, "example", markdown=True)

    def test_only_static_illustrations_are_published(self):
        out = self.folder.parent.parent / "_site"
        self.enterContext(patch.object(build, "OUT", out))
        assets = self.folder / "assets"
        assets.mkdir()
        (assets / "notes.md").write_text("Internal notes")
        figure = assets / "method.svg"
        start = '<svg xmlns="http://www.w3.org/2000/svg">'
        figure.write_text(start + '<path id="x"/><use href="#x"/></svg>')
        build.publish_art(self.project)
        dest = out / "projects/example/assets"
        self.assertEqual((dest / "method.svg").read_bytes(), figure.read_bytes())
        self.assertFalse((dest / "notes.md").exists())
        for node in ["<script/>", '<g onload="run()"/>', '<image href="https://example.org/"/>']:
            figure.write_text(start + node + "</svg>")
            with self.subTest(node=node), self.assertRaises(ValueError):
                build.publish_art(self.project)

    def test_duplicate_paper_and_translation_without_original(self):
        second = self.folder.parent / "second"
        shutil.copytree(self.folder, second)
        with self.assertRaisesRegex(ValueError, "Duplicate paper"):
            build.load_projects()
        (second / "page.md").unlink()
        with self.assertRaisesRegex(ValueError, "page.md"):
            build.load_projects()


class PaperArtifactTests(unittest.TestCase):
    def test_pages_match_sources_in_both_editions(self):
        projects = [p for p in build.load_projects() if p["markdown"]]
        self.assertTrue(projects, "No Markdown papers found")
        for p in projects:
            route = f"projects/{p['slug']}/"
            folder = build.ROOT / route
            for prefix, other in [("", "/zh/"), ("zh/", "/")]:
                with self.subTest(project=p["slug"], prefix=prefix):
                    page = (build.OUT / prefix / route / "index.html").read_text(encoding="utf-8")
                    source = folder / "page.zh.md" if prefix else folder / "page.md"
                    if not source.exists():
                        source = folder / "page.md"
                    content, toc = render(build.read_document(source)[1], folder, p["slug"])
                    if "comparison" in p:
                        chart = build.comparison(p, bool(prefix))
                        self.assertIn(chart, page)
                        page = page.replace(chart, "")
                    self.assertIn(content, page)
                    for anchor, label in toc:
                        self.assertIn(f'href="#{anchor}">{escape(label)}</a>', page)
                    self.assertIn(f'href="{other}{route}"', page)
                    self.assertIn(escape(build.citation(p)), page)
                    for key in p.keys() & {"paper", "pdf", "arxiv", "code", "huggingface", "data", "demo", "website",
                                           "restricted_code", "related_code", "reading_list"}:
                        self.assertIn(f'href="{escape(p[key])}"', page)
                    self.assertIn('href="/assets/paper.css"', page)
                    self.assertIn('src="/assets/paper.js"', page)
