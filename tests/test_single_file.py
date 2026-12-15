"""A member can publish a working paper page by adding a single Markdown file."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import build


class SingleFileTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        folder = root / "projects" / "new-paper"
        folder.mkdir(parents=True)
        self.page = folder / "page.md"
        self.sample = (build.ROOT / "templates/new-project.md").read_text()
        self.page.write_text(self.sample)
        (root / "templates").mkdir()
        for name in ("home.html", "paper.html"):
            (root / "templates" / name).write_bytes((build.ROOT / "templates" / name).read_bytes())
        self.enterContext(patch.object(build, "ROOT", root))

    def test_markdown_alone_supplies_metadata_article_and_both_routes(self):
        p, = build.load_projects()
        for lang, home in ((False, "/"), (True, "/zh/")):
            index = build.home_html([p], [], home, lang)
            self.assertIn(f'href="{home}projects/new-paper/"', index)
            article = build.project_html(p, home, lang)
            self.assertIn('href="#experiments"', article)
            self.assertIn("87.9%", article)
            self.assertIn("@inproceedings", article)
            self.assertNotIn("+++", article)
        self.page.with_name("page.zh.md").write_text("## 概览 {#overview}\n示例正文")
        self.assertIn("示例正文", build.project_html(p, "/zh/", True))

    def test_reject_duplicate_or_unclosed_metadata(self):
        self.page.write_text(self.sample.replace("\n+++\n", "\n"))
        with self.assertRaisesRegex(ValueError, "closed"):
            build.load_projects()
        self.page.write_text(self.sample)
        self.page.with_name("project.toml").write_text("")
        with self.assertRaisesRegex(ValueError, "either"):
            build.load_projects()

    def test_author_annotations_and_original_site(self):
        p, = build.load_projects()
        metadata, _ = build.read_document(self.page)
        extra = {"equal_contribution": [1, 2], "website": "https://example.org/original"}
        build.validate({**metadata, **extra}, p["slug"], markdown=True)
        article = build.project_html({**p, **extra}, "/", False)
        self.assertIn('href="https://example.org/original"', article)
        self.assertIn("Equal contribution", article)
        for field, bad in (("website", "http://example.org"), ("equal_contribution", [0])):
            with self.subTest(field=field), self.assertRaises(ValueError):
                build.validate({**metadata, field: bad}, p["slug"], markdown=True)
