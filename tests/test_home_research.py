"""Research topics should be visible and lead to populated project filters."""

from html.parser import HTMLParser
import unittest
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import parse_qs, urljoin, urlsplit

import build


TOPICS = {"agents", "llm", "retrieval", "geometry"}


class Home(HTMLParser):
    def __init__(self, home):
        super().__init__()
        self.ids, self.areas, self.filters, self.nav, self.text = [], [], [], [], []
        self.coverage = set()
        self.projects = []
        self.pinned = []
        self.headings = []
        self.in_heading = False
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
        if tag == "h3" and a.get("class") == "group-title":
            self.in_heading = True
        if tag == "a" and a.get("class") == "visual":
            self.projects.append(a["href"])
        if tag == "span" and a.get("class") == "pinned":
            self.pinned.append(self.projects[-1])
        if "data-topics" in a:
            self.coverage.update(a["data-topics"].split())

    def handle_endtag(self, tag):
        if tag == "h3":
            self.in_heading = False
        if tag == "nav":
            self.in_nav = False
        if tag == "section":
            self.in_research = False

    def handle_data(self, text):
        if self.in_heading:
            self.headings.append(text)
        if self.in_research:
            self.text.append(text)


class ResearchTests(unittest.TestCase):
    def test_homepage_pins_and_unpinned_order(self):
        projects = build.load_projects()
        by_slug = {p["slug"]: p for p in projects}
        config = tomllib.loads((build.ROOT / "pinned.toml").read_text())
        groups = config["groups"]
        pins = [slug for group in groups for slug in group["projects"]]
        order = pins + [p["slug"] for p in projects if p["slug"] not in pins]
        for home in ("/", "/zh/"):
            with self.subTest(home=home):
                page = Home(home)
                urls = [by_slug[s].get("page", f"{home}projects/{s}/") for s in order]
                self.assertEqual(page.projects, urls)
                for group in groups:
                    self.assertIn(group["title_zh" if home == "/zh/" else "title"], page.headings)
                self.assertEqual(page.pinned, urls[:len(pins)])
                self.assertEqual(len(page.projects), len(projects))

    def test_invalid_and_empty_pins(self):
        sample = build.load_projects()[0]
        with TemporaryDirectory() as tmp, patch.object(build, "ROOT", Path(tmp)):
            config = Path(tmp) / "pinned.toml"
            for item in ('["missing"]', str([sample["slug"]] * 2), '"oops"'):
                config.write_text(f"projects = {item}")
                with self.assertRaisesRegex(ValueError, "pinned.toml"):
                    build.project_cards([sample], "/", False)
            config.write_text(f'[[groups]]\nprojects = ["{sample["slug"]}"]\n' * 2)
            with self.assertRaisesRegex(ValueError, "duplicate"):
                build.project_cards([sample], "/", False)
            config.write_text("groups = []")
            self.assertEqual(build.project_cards([sample], "/", False),
                             build.make_card(sample, "/", False))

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
