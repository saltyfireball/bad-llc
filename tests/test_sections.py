"""Projects and Bad News (BAD-1399): generated pages are current, each item has its page and art,
and the site nav reaches both sections.

Run: python3 -m unittest tests.test_sections
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
TOOLS = ROOT / "tools"


def items(kind):
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((TOOLS / kind).glob("[!_]*.json"))]


class SectionsTest(unittest.TestCase):
    def test_pages_are_current(self):
        r = subprocess.run([sys.executable, str(TOOLS / "sections.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_every_item_has_a_page_and_art(self):
        for kind, need in (("projects", ("name", "pitch", "problem", "solution", "results", "quote")),
                           ("news", ("headline", "dateline", "body"))):
            listing = (PUBLIC / kind / "index.html").read_text(encoding="utf-8")
            self.assertTrue((PUBLIC / kind / "placeholder.svg").is_file())
            for it in items(kind):
                for k in need:
                    self.assertTrue(it.get(k), f"{kind}/{it['slug']}: missing {k}")
                self.assertTrue((PUBLIC / kind / it["slug"] / "index.html").is_file(), it["slug"])
                self.assertTrue((PUBLIC / kind / it["slug"] / "art.svg").is_file(), f"{it['slug']}: no art")
                self.assertIn(f'href="/{kind}/{it["slug"]}/"', listing)

    def test_batch_one_is_all_there(self):
        self.assertGreaterEqual(len(items("projects")), 11)
        self.assertGreaterEqual(len(items("news")), 10)
        news = (PUBLIC / "news" / "index.html").read_text(encoding="utf-8")
        for part in ('class="news-mast"', 'class="news-lead"', 'class="news-wx"', "All the news that&#x27;s unfit."):
            self.assertIn(part, news)

    def test_news_is_dated_and_newest_first(self):
        stories = items("news")
        for s in stories:
            t = datetime.fromisoformat(s["published"])
            self.assertIsNotNone(t.tzinfo, s["slug"])
        news = (PUBLIC / "news" / "index.html").read_text(encoding="utf-8")
        stamps = re.findall(r'class="news-when" datetime="([^"]+)"', news)
        lead, wx, *rows = stamps
        self.assertEqual(lead, max(s["published"] for s in stories if s.get("desk") != "weather"))
        self.assertEqual(rows, sorted(rows, reverse=True))
        weather = next(s for s in stories if s.get("desk") == "weather")
        self.assertEqual(news.count(f'href="/news/{weather["slug"]}/"'), 1, "weather shows only in the sidebar")
        for s in stories:
            html = (PUBLIC / "news" / s["slug"] / "index.html").read_text(encoding="utf-8")
            self.assertIn(f'<p class="news-dateline"><time datetime="{datetime.fromisoformat(s["published"]).isoformat()}">', html)
            self.assertEqual("news-upd" in html, "updated" in s, s["slug"])

    def test_undated_story_fails_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(TOOLS, root / "tools", ignore=shutil.ignore_patterns("trailer*", "damien", "ident", "works"))
            (root / "public").mkdir()
            story = next((root / "tools" / "news").glob("0*.json"))
            data = json.loads(story.read_text(encoding="utf-8"))
            del data["published"]
            story.write_text(json.dumps(data), encoding="utf-8")
            r = subprocess.run([sys.executable, str(root / "tools" / "sections.py"), "--check"], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn('no "published"', r.stderr)

    def test_no_machine_nicknames_in_copy(self):
        pages = [*(TOOLS / "news").glob("*.json"), *(TOOLS / "projects").glob("*.json"), *PUBLIC.glob("*.html"),
                 PUBLIC / "feed.xml", *(PUBLIC / "projects").rglob("*.html"), *(PUBLIC / "news").rglob("*.html")]
        for p in pages:
            text = p.read_text(encoding="utf-8").lower()
            for name in ("m5mac", "roberto", "m2mac", "zoidberg", "slrm", "192.168."):
                self.assertNotIn(name, text, p.name)
            self.assertNotRegex(text, r"\bkif\b", p.name)

    def test_case_study_has_every_part(self):
        for it in items("projects"):
            html = (PUBLIC / "projects" / it["slug"] / "index.html").read_text(encoding="utf-8")
            for part in ('id="problem"', 'id="solution"', 'id="results"', 'class="pull cs-pull"'):
                self.assertIn(part, html, it["slug"])
            self.assertEqual(html.count('<li><span class="metric-'), len(it["results"]), it["slug"])

    def test_nav_reaches_both(self):
        home = (PUBLIC / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="projects/"', home)
        self.assertIn('href="news/"', home)
        for page in [*(PUBLIC / "work").rglob("index.html"), *(PUBLIC / "projects").rglob("index.html"),
                     *(PUBLIC / "news").rglob("index.html")]:
            html = page.read_text(encoding="utf-8")
            self.assertIn('href="/projects/"', html, page)
            self.assertIn('href="/news/"', html, page)

    def test_tools_and_art_are_ascii(self):
        for f in ("sections.py", "site_chrome.py", "placeholder_art.py"):
            (TOOLS / f).read_text().encode("ascii")
        for svg in [*(PUBLIC / "projects").rglob("*.svg"), *(PUBLIC / "news").rglob("*.svg")]:
            text = svg.read_text()
            text.encode("ascii")
            self.assertNotRegex(text, r"<script|on\w+=", svg)


class SiteChromeTest(unittest.TestCase):
    """BAD-1402: every page has the header and footer links, the home page teases both sections."""

    PAGES = [PUBLIC / "index.html", PUBLIC / "404.html", *(PUBLIC / "work").rglob("index.html"),
             *(PUBLIC / "projects").rglob("index.html"), *(PUBLIC / "news").rglob("index.html")]

    def test_every_page_has_header_and_footer_links(self):
        for page in self.PAGES:
            html = page.read_text(encoding="utf-8")
            header = html.split('<header class="topbar">', 1)[1].split("</header>", 1)[0]
            for href in ('href="/"', 'href="/projects/"', 'href="/news/"', 'href="/#staff"', 'href="mailto:'):
                self.assertIn(href, header, f"{page}: header lacks {href}")
            footer = html.split('class="bo-foot-nav foot-site"', 1)[1].split("</nav>", 1)[0]
            for href in ('href="/"', 'href="/projects/"', 'href="/news/"', 'href="/feed.xml"'):
                self.assertIn(href, footer, f"{page}: footer lacks {href}")
            self.assertIn('<a class="skip" href="#main">', html, page)
            self.assertIn('id="main"', html, page)
            self.assertIn('src="/nav.js"' if page.parent != PUBLIC or page.name == "404.html" else 'src="nav.js"', html, page)

    def test_home_teases_news_and_projects(self):
        home = (PUBLIC / "index.html").read_text(encoding="utf-8")
        news = home.split('id="news"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(news.count('href="/news/'), 1 + 3 + 1 + 1, "lead, three headlines, weather, front page")
        self.assertIn('class="home-wx"', news)
        self.assertIn('href="/feed.xml"', news)
        proj = home.split('id="projects"', 1)[1].split('class="proj-groups"', 1)[0]
        cards = re.findall(r'href="/projects/[^"]+/"', proj)
        self.assertTrue(3 <= len(cards) <= 6, cards)
        self.assertEqual(proj.count("<img "), len(cards))
        self.assertIn('href="/projects/"', proj)
        self.assertLess(home.index('id="news"'), home.index('id="services"'), "the news comes before the rest")

    def test_detail_pages_link_back_and_onward(self):
        for kind in ("news", "projects"):
            for it in items(kind):
                html = (PUBLIC / kind / it["slug"] / "index.html").read_text(encoding="utf-8")
                crumbs = html.split('class="crumbs"', 1)[1].split("</nav>", 1)[0]
                self.assertIn(f'href="/{kind}/"', crumbs, it["slug"])
                more = html.split('class="more-list"', 1)[1].split("</ul>", 1)[0]
                links = re.findall(rf'href="/{kind}/([^"/]+)/"', more)
                self.assertEqual(len(links), 3, it["slug"])
                self.assertNotIn(it["slug"], links)
                art = re.search(r'class="(?:cs-art|news-story-art)"><img [^>]*alt="([^"]*)"', html)
                self.assertTrue(art and art.group(1), f"{it['slug']}: art has no alt text")

    def test_feed_lists_every_story_newest_first(self):
        import xml.etree.ElementTree as ET
        from email.utils import parsedate_to_datetime
        rss = ET.parse(PUBLIC / "feed.xml").getroot()
        got = rss.findall("./channel/item")
        self.assertEqual(len(got), len(items("news")))
        dates = [parsedate_to_datetime(i.findtext("pubDate")) for i in got]
        self.assertEqual(dates, sorted(dates, reverse=True))
        for i in got:
            self.assertTrue(i.findtext("link").startswith("https://bad.llc/news/"))

    def test_404_links_home(self):
        html = (PUBLIC / "404.html").read_text(encoding="utf-8")
        self.assertIn('<a class="btn btn-solid" href="/">', html)
        self.assertIn('content="noindex"', html)
        self.assertNotRegex(html, r'(src|href)="(?!/|https?:|mailto:|#)', "404 is served at any depth")


if __name__ == "__main__":
    unittest.main()
