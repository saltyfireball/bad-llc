"""The Bad ___ hub and dropdown: one registry drives both (BAD-1455)."""
import html
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import bad_hub
import site_chrome

REGISTRY = json.loads((ROOT / "tools/bad_sections.json").read_text(encoding="utf-8"))


class BadHub(unittest.TestCase):
    def test_registry_entries_have_the_fields(self):
        for s in REGISTRY:
            self.assertEqual(set(s), {"name", "path", "tagline", "live"})
            self.assertTrue(s["path"].startswith("/") and s["path"].endswith("/"))
            self.assertIsInstance(s["live"], bool)

    def test_live_sections_reach_hub_dropdown_and_footer(self):
        hub = bad_hub.build(ROOT / "public")[ROOT / "public/bad/index.html"]
        header = site_chrome.nav()
        for s in REGISTRY:
            if not s["live"]:
                continue
            self.assertIn(f'href="{s["path"]}"', hub)
            self.assertIn(html.escape(s["tagline"]), hub)
            self.assertIn(f'href="{s["path"]}"', header)
            self.assertIn(f'href="{s["path"]}"', site_chrome.foot_nav())

    def test_dropdown_is_a_button_with_aria(self):
        header = site_chrome.nav()
        self.assertIn('class="topbar-dd-btn" type="button" aria-expanded="false" aria-controls="bad-menu"', header)
        self.assertIn('id="bad-menu"', header)

    def test_not_live_entries_are_hidden_everywhere(self):
        original = site_chrome.SECTIONS
        site_chrome.SECTIONS = tuple(s for s in original if s["name"] != "Bad Research")
        try:
            hub = bad_hub.build(ROOT / "public")[ROOT / "public/bad/index.html"]
            self.assertNotIn("Bad Research", hub)
            self.assertNotIn('href="/research/"', site_chrome.nav())
            self.assertNotIn('href="/research/"', site_chrome.foot_nav())
            self.assertNotRegex(hub.lower(), "coming soon")
        finally:
            site_chrome.SECTIONS = original

    def test_built_hub_is_current_and_ascii(self):
        built = (ROOT / "public/bad/index.html").read_text(encoding="utf-8")
        self.assertEqual(built, bad_hub.build(ROOT / "public")[ROOT / "public/bad/index.html"])
        (ROOT / "tools/bad_hub.py").read_text().encode("ascii")


if __name__ == "__main__":
    unittest.main()
