"""Our work pages (BAD-932): generated pages are current, every file they name exists, and
nothing is over Cloudflare Pages' 25 MiB file limit.

Run: python3 -m unittest tests.test_works
"""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
LIMIT = 25 * 1024 * 1024


class WorksTest(unittest.TestCase):
    def test_pages_are_current(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "works.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_named_media_exists(self):
        for data in sorted((ROOT / "tools" / "works").glob("*.json")):
            w = json.loads(data.read_text(encoding="utf-8"))
            folder = PUBLIC / "work" / w["slug"]
            names = [w["video"], w["poster"]] + [g["src"] for g in w["gallery"]]
            for n in names:
                self.assertTrue((folder / n).is_file(), f"{w['slug']}: missing {n}")
            for f in folder.iterdir():
                self.assertLess(f.stat().st_size, LIMIT, f.name)

    def test_generator_is_ascii(self):
        (ROOT / "tools" / "works.py").read_text().encode("ascii")

    def test_pages_link_the_work_area(self):
        self.assertIn('href="work/"', (PUBLIC / "index.html").read_text())
        for page in (PUBLIC / "work").rglob("index.html"):
            html = page.read_text(encoding="utf-8")
            self.assertRegex(html, r'<video[^>]*\bplaysinline\b' if "<video" in html else r"<main")
            self.assertEqual(re.findall(r'href="/work/"', html) != [], True)


if __name__ == "__main__":
    unittest.main()
