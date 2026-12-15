"""Build-time Markdown checks, independent of the generated website."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from paper_markdown import render


class PaperMarkdownTests(unittest.TestCase):
    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.folder = Path(root.name)
        (self.folder / "assets").mkdir()
        (self.folder / "tables").mkdir()

    def page(self, body):
        return render("## Overview {#overview}\n" + body, self.folder, "example-1")[0]

    def test_sections_and_text(self):
        html, toc = render("""
            ## 研究 & 方法 {#method}
            **Bold** *italic* `<x>`
            [Paper](https://example.org/?a=1&b=2)
            ### Finding
            > two
            > lines
            - one
            - two
            ## Discussion
            1. first
            2. second
        """, self.folder, "test")
        self.assertEqual(toc, [("method", "研究 & 方法"), ("section-2", "Discussion")])
        self.assertIn('<section id="method"><h2>研究 &amp; 方法</h2>', html)
        self.assertEqual(html.count("</section>"), 2)
        self.assertIn("<strong>Bold</strong> <em>italic</em> <code>&lt;x&gt;</code>", html)
        self.assertIn('<a href="https://example.org/?a=1&amp;b=2">Paper</a>', html)
        self.assertIn("<h3>Finding</h3>", html)
        self.assertIn("<blockquote><p>two lines</p></blockquote>", html)
        self.assertIn("<ul><li>one</li><li>two</li></ul>", html)
        self.assertIn("<ol><li>first</li><li>second</li></ol>", html)

    def test_fenced_code_and_literal_html(self):
        html = self.page("<script>x</script>\n```py\n  x < y\n\n## test\n```")
        self.assertIn("&lt;script&gt;x&lt;/script&gt;", html)
        self.assertIn("<pre><code>  x &lt; y\n\n## test</code></pre>", html)
        with self.assertRaises(ValueError):
            self.page("```\nunfinished")

    def test_bad_anchors_and_links(self):
        for text in ("", "# Title", "### Orphan", "##  \nBody", "## {#abc}", "## A {#A_2}",
                     "## A {#x}\n## B {#x}", "## A\n## B {#section-1}", "## A {#abc",
                     *(f"## A {{#{key}}}" for key in ["nav", "copy", "main", "top", "citation"])):
            with self.subTest(text=text), self.assertRaises(ValueError):
                render(text, self.folder, "test")
        for url in ("javascript:alert(1)", "//example.org", "http://example.org", "https://",
                    "https://a.invalid/ bad", "https://user@example.org", "tables/../note.md"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                self.page(f"[Click]({url})")

    def test_figures_use_project_relative_assets(self):
        assets = self.folder / "assets"
        (assets / "layout.png").write_bytes(
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x03\x20\x00\x00\x01\x90")
        self.assertIn('width="800" height="400"', self.page("![Test](assets/layout.png)"))
        (assets / "method-1.svg").touch()
        html = self.page('![A & B](assets/method-1.svg "A < B")')
        self.assertIn('loading="lazy" alt="A &amp; B" src="/projects/example-1/assets/method-1.svg"', html)
        self.assertIn("<figcaption>A &lt; B</figcaption>", html)
        self.assertNotIn("figcaption", self.page("![test](assets/method-1.svg)"))
        (assets / "symlink.png").symlink_to(assets / "method-1.svg")
        for src in ("assets/missing.png", "assets/symlink.png", "assets/../assets/method-1.svg",
                    "https://example.org/img.png", "assets/method-1.exe"):
            with self.subTest(src=src), self.assertRaises(ValueError):
                self.page(f"![test]({src})")
        with self.assertRaises(ValueError):
            self.page("![](assets/method-1.svg)")

    def test_inline_and_shared_tables(self):
        table = "| A | B |\n| --- | ---: |\n| **X** | 16 |"
        (self.folder / "tables" / "scores.md").write_text(table)
        inline = self.page(table)
        linked = self.page("[Scores](tables/scores.md)")
        for html in (inline, linked):
            self.assertIn('<div class="table-scroll" tabindex="0"><table>', html)
            self.assertIn("<thead><tr><th>A</th><th>B</th></tr></thead>", html)
            self.assertIn("<tbody><tr><td><strong>X</strong></td><td>16</td></tr></tbody>", html)
        self.assertNotIn("<figure", inline)
        self.assertIn('<figure class="results-table" data-table="scores"><figcaption>Scores</figcaption>', linked)
        for bad in ("| H |\n| --- |\n| x | y |", "[A](tables/missing.md)", "[A](tables/../test.md)"):
            with self.subTest(body=bad), self.assertRaises(ValueError):
                self.page(bad)
