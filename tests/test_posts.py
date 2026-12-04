"""Bad Movies, Bad Reviews, Bad Code (BAD-1459): gated by the registry, complete, and scrubbed."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import posts
import site_chrome


class Posts(unittest.TestCase):
    def test_each_section_has_an_index_and_its_posts(self):
        built = posts.build(ROOT, drafts=True)
        for kind, path in posts.SECTIONS.items():
            page, items = posts.load(ROOT, kind)
            self.assertTrue(items, kind)
            index = built[ROOT / "public" / kind / "index.html"]
            for p in items:
                self.assertIn(f'href="{path}{p["slug"]}/"', index)
                self.assertIn(ROOT / "public" / kind / p["slug"] / "index.html", built)

    def test_movie_reuses_the_existing_trailer_and_page(self):
        _, items = posts.load(ROOT, "movies")
        v = items[0]["video"]
        for url in (v["src"], v["poster"], items[0]["link"]["href"] + "index.html"):
            self.assertTrue((ROOT / "public" / url.lstrip("/")).is_file(), url)

    def test_not_live_means_nothing_built_or_linked(self):
        for kind, path in posts.SECTIONS.items():
            live = site_chrome.is_live(path)
            self.assertEqual(any(k.parts[-3:-1] == ("public", kind) for k in posts.build(ROOT)), live)
            self.assertEqual((ROOT / "public" / kind).exists(), live)
        if not any(site_chrome.is_live(p) for p in posts.SECTIONS.values()):
            self.assertNotIn("Bad Code", (ROOT / "public/bad/index.html").read_text(encoding="utf-8"))

    def test_advice_columns_have_letters_with_answers_and_no_labels(self):
        _, items = posts.load(ROOT, "advice")
        for post in items:
            self.assertGreaterEqual(len(post["blocks"]), 3)
            for b in post["blocks"]:
                self.assertTrue(b.get("q") and b.get("p"), post["slug"])
        text = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "tools/advice").glob("*.json")).lower()
        for word in ("joke", "satire", "good answer", "bad answer"):
            self.assertNotIn(word, text)

    def test_nothing_private_in_the_copy(self):
        text = "".join(p.read_text(encoding="utf-8") for k in posts.SECTIONS for p in (ROOT / "tools" / k).glob("*.json"))
        for pat in (r"m5mac", r"m2mac", r"kif\b", r"roberto", r"@[\w-]+\.", r"https?://", r"/Users/", r"~/", r"zoidberg"):
            self.assertIsNone(re.search(pat, text), pat)


if __name__ == "__main__":
    unittest.main()
