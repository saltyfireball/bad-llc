"""Bad Ideas projects page (BAD-1458): gated by the registry, complete, and scrubbed."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ideas
import ideas_art
import site_chrome


class Ideas(unittest.TestCase):
    def test_each_idea_has_a_page_story_and_art(self):
        _, items = ideas.load(ROOT)
        self.assertGreaterEqual(len(items), 8)
        pages = ideas.build(ROOT, drafts=True)
        index = pages[ROOT / "public/ideas/index.html"]
        for p in items:
            folder = ROOT / "public/ideas" / p["slug"]
            self.assertIn(f'href="/ideas/{p["slug"]}/"', index)
            html = pages[folder / "index.html"]
            for part in ("The story", "Problem", "Solution", "Results"):
                self.assertIn(f"</span> {part}</p>", html, p["slug"])
            self.assertIn(folder / "art.svg", pages)
            self.assertIn(folder / "exhibit.svg", pages)
            self.assertIn("aria-label", pages[folder / "art.svg"])

    def test_not_live_means_nothing_built_or_linked(self):
        live = site_chrome.is_live("/ideas/")
        self.assertEqual(bool(ideas.build(ROOT)), live)
        self.assertEqual((ROOT / "public/ideas").exists(), live)
        if not live:
            self.assertNotIn("Bad Ideas", (ROOT / "public/bad/index.html").read_text(encoding="utf-8"))

    def test_nothing_private_in_the_copy(self):
        text = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "tools/ideas").glob("*.json"))
        for pat in (r"m5mac", r"m2mac", r"kif\b", r"roberto", r"@[\w-]+\.", r"https?://", r"/Users/", r"~/", r"\b\d{3}[-.]\d{3}[-.]\d{4}\b"):
            self.assertIsNone(re.search(pat, text), pat)


if __name__ == "__main__":
    unittest.main()
