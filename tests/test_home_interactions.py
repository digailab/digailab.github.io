"""Check the accessible, pre-JavaScript state of both homepages."""

from html.parser import HTMLParser
import unittest
from xml.etree.ElementTree import TreeBuilder

import build


class HomeMarkup(HTMLParser):
    """Parse generated HTML into elements, accounting for HTML's unclosed void tags."""

    def __init__(self, path):
        super().__init__()
        self.tree = TreeBuilder()
        self.feed(path.read_text(encoding="utf-8"))
        self.close()
        self.root = self.tree.close()

    def handle_starttag(self, name, attrs):
        self.tree.start(name, dict(attrs))
        if name in {"meta", "link", "img", "input", "br", "hr", "source", "wbr"}:
            self.tree.end(name)

    def handle_endtag(self, name):
        self.tree.end(name)

    def handle_data(self, text):
        self.tree.data(text)


def with_class(root, name):
    return [e for e in root.iter() if name in e.get("class", "").split()]


class HomeInteractionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {lang: HomeMarkup(build.OUT / lang / "index.html").root for lang in ("", "zh")}

    def test_manual_slides_and_alternative_project_links(self):
        for lang, page in self.pages.items():
            with self.subTest(lang=lang):
                hero, = with_class(page, "hero")
                slides = with_class(hero, "slide")
                self.assertEqual(["hidden" in s.attrib for s in slides], [False] + [True] * 4)
                targets = []
                for slide in slides:
                    self.assertEqual(slide.tag, "div")
                    self.assertTrue(slide.find(".//img").get("src"))
                    self.assertTrue(any("".join(h.itertext()).strip() for h in slide.iter() if h.tag in {"h1", "h2"}))
                    link, = with_class(slide, "slide-link")
                    self.assertEqual(link.tag, "a")
                    self.assertTrue(link.get("href"))
                    targets.append(link.get("href"))
                for name in ("slide-prev", "slide-next"):
                    button, = with_class(hero, name)
                    self.assertEqual(button.tag, "button")
                    self.assertTrue(button.get("data-tip"))
                catalog = {a.get("href") for a in with_class(page, "visual")}
                self.assertEqual(len(set(targets) & catalog), 4)

    def test_grouped_research_disclosures(self):
        for lang, page in self.pages.items():
            with self.subTest(lang=lang):
                areas = with_class(page.find(".//*[@id='research']"), "area")
                self.assertEqual(len(areas), 4)
                self.assertTrue(areas[0].get("name"))
                self.assertEqual(sum("open" in area.attrib for area in areas), 1)
                for area in areas:
                    self.assertEqual(area.tag, "details")
                    self.assertEqual(area.get("name"), areas[0].get("name"))
                    self.assertIsNotNone(area.find("summary"))
                    self.assertIsNotNone(area.find(".//a[@data-area]"))

    def test_topic_tabs_start_on_all(self):
        for lang, page in self.pages.items():
            with self.subTest(lang=lang):
                strip, = page.findall(".//*[@id='projects']//*[@role='tablist']")
                self.assertEqual(strip.get("aria-orientation", "horizontal"), "horizontal")
                tabs = strip.findall(".//button[@data-topic]")
                self.assertEqual(len(tabs), 5)
                self.assertEqual([t.get("data-topic") for t in tabs if t.get("aria-selected") == "true"], [""])
                for tab in tabs:
                    self.assertEqual(tab.get("role"), "tab")
                    self.assertIn(tab.get("aria-selected"), ("true", "false"))
