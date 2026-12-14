"""Research topics should be visible and lead to populated project filters."""

from html.parser import HTMLParser
import unittest
from urllib.parse import parse_qs, urljoin, urlsplit

import build


TOPICS = {"agents", "llm", "retrieval", "geometry"}


class Home(HTMLParser):
    def __init__(self, home):
        super().__init__()
        self.ids, self.areas, self.filters, self.nav, self.text = [], [], [], [], []
        self.coverage = set()
        self.in_nav = self.in_research = False
        self.feed((build.OUT / home.strip("/") / "index.html").read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if a.get("id") == "research":
            self.in_research = True
        if tag == "nav":
            self.in_nav = True
        if self.in_nav and tag == "a":
            self.nav.append(a["href"])
        if self.in_research and tag == "a" and "data-area" in a:
            self.areas.append((a["data-area"], a["href"]))
        if tag == "button" and "data-topic" in a:
            self.filters.append(a["data-topic"])
        if "data-topics" in a:
            self.coverage.update(a["data-topics"].split())

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_nav = False
        if tag == "section":
            self.in_research = False

    def handle_data(self, text):
        if self.in_research:
            self.text.append(text)


class ResearchTests(unittest.TestCase):
    def test_area_links_and_filters(self):
        for home in ("/", "/zh/"):
            with self.subTest(home=home):
                page = Home(home)
                self.assertLess(page.ids.index("research"), page.ids.index("projects"))
                self.assertIn(home + "#research", page.nav)
                self.assertCountEqual([key for key, _ in page.areas], TOPICS)
                self.assertCountEqual(page.filters, TOPICS | {""})
                self.assertTrue(TOPICS <= page.coverage)
                for key, href in page.areas:
                    url = urlsplit(urljoin(home, href))
                    self.assertEqual((url.netloc, url.path, url.fragment), ("", home, "projects"))
                    self.assertEqual(parse_qs(url.query).get("topic"), [key])

    def test_research_vocabulary(self):
        for home, terms in [
            ("/", "agent world memory skill enterprise latent loop transformer deep search retrieval recommendation hyperbolic"),
            ("/zh/", "智能体 世界模型 记忆 技能 企业 潜 循环 检索 推荐 深度 双曲"),
        ]:
            text = " ".join(Home(home).text).casefold()
            for term in ["rsi", "pcb", "rag", *terms.split()]:
                with self.subTest(home=home, term=term):
                    self.assertIn(term, text)
