"""Check the files a visitor will see, without network access or a build step."""

import re
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
HOST = "https://www.guardtrellis.com/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.url = urljoin(HOST, path.relative_to(ROOT).as_posix())
        self.tags = []
        self.title = ""
        self.in_title = False
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        self.in_title = tag == "title"

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data

    def elements(self, name):
        return [attrs for tag, attrs in self.tags if tag == name]

    def ids(self):
        return [attrs["id"] for _, attrs in self.tags if "id" in attrs]


class PublicSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        paths = [*ROOT.glob("*.html"), *ROOT.glob("integrations/*.html")]
        cls.pages = {page.url: page for page in map(Page, paths)}

    def test_page_identity(self):
        for url, page in self.pages.items():
            with self.subTest(url=url):
                canonical = HOST if url == HOST + "index.html" else url
                self.assertEqual(len(page.elements("h1")), 1)
                self.assertEqual(len(page.elements("main")), 1)
                self.assertEqual(len(page.ids()), len(set(page.ids())))
                self.assertEqual([link["href"] for link in page.elements("link")
                                  if link.get("rel") == "canonical"], [canonical])
                meta = {tag.get("name", tag.get("property")): tag.get("content")
                        for tag in page.elements("meta")}
                self.assertTrue(meta["description"])
                self.assertTrue(page.title)
                self.assertEqual(meta["og:title"], page.title)
                self.assertEqual(meta["og:description"], meta["description"])
                self.assertEqual(meta["og:url"], canonical)
                self.assertEqual(meta["og:image"], HOST + "assets/preview.png")
        self.assertTrue((ROOT / "assets/preview.png").is_file())
        self.assertEqual(len({page.title for page in self.pages.values()}), len(self.pages))

    def test_links_fragments_and_resources(self):
        for url, page in self.pages.items():
            for tag, attrs in page.tags:
                link = attrs.get("href", attrs.get("src"))
                if link is None:
                    continue
                with self.subTest(page=url, link=link):
                    target = urlsplit(urljoin(url, link))
                    self.assertEqual(target.scheme, "https")
                    if target.netloc != urlsplit(HOST).netloc:
                        self.assertEqual(tag, "a", "external resource on page load")
                        continue
                    path = target.path.lstrip("/") or "index.html"
                    self.assertTrue((ROOT / path).is_file(), path)
                    if target.fragment:
                        self.assertIn(target.fragment, self.pages[HOST + path].ids())
            for img in page.elements("img"):
                self.assertIn("alt", img)
            self.assertTrue(all("src" in script for script in page.elements("script")))
        styles = ROOT / "assets/site.css"
        for asset in re.findall(r"""url\(['"]?([^'")]+)""", styles.read_text()):
            self.assertTrue((styles.parent / asset).is_file(), asset)

    def test_discovery(self):
        tree = ElementTree.parse(ROOT / "sitemap.xml")
        pages = set(self.pages) - {HOST + "index.html"} | {HOST}
        self.assertCountEqual([e.text for e in tree.findall(".//{*}loc")], pages)
        self.assertIn(HOST + "sitemap.xml", (ROOT / "robots.txt").read_text())
        for link in re.findall(r"\]\(([^)]+)\)", (ROOT / "llms.txt").read_text()):
            self.assertIn(link.split("#")[0], pages)

    def test_preview_boundaries(self):
        overview = self.pages[HOST + "index.html"]
        statuses = Counter(row["data-coverage"] for row in overview.elements("tr")
                           if "data-coverage" in row)
        self.assertEqual(statuses, {"observed": 4, "pending": 1})
        for url, page in self.pages.items():
            self.assertFalse(page.elements("input") + page.elements("textarea"))
            if url != HOST + "preview.html":
                self.assertFalse(page.elements("form"))
                continue
            form, = page.elements("form")
            self.assertNotIn("action", form)
            self.assertIn("hidden", form)
            self.assertCountEqual([item["name"] for item in page.elements("select")],
                                  ["tool", "os", "role", "goal"])
            self.assertTrue(all(item.get("type") == "button"
                                for item in page.elements("button")))


if __name__ == "__main__":
    unittest.main()
