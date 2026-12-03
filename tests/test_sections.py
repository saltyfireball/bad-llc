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
        for p in (TOOLS / "news").glob("*.json"):
            text = p.read_text(encoding="utf-8").lower()
            for name in ("m5mac", "roberto", "m2mac", "kif"):
                self.assertNotIn(name, text, p.name)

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


if __name__ == "__main__":
    unittest.main()
