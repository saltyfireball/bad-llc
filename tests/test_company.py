"""Bad Company staff page (BAD-1457): gated by the registry, complete, and scrubbed."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import company
import site_chrome
import staff_art


class Company(unittest.TestCase):
    def test_every_member_is_on_the_page_with_art(self):
        _, staff = company.load(ROOT)
        pages = company.build(ROOT, drafts=True)
        html = pages[ROOT / "public/company/index.html"]
        names = {s["name"] for s in staff}
        for need in ("Scotty", "Reviewer", "Dispatcher", "Blackfish", "Dotfiles", "Avatar", "Planet Express",
                     "Cassandra", "Draven", "Damien", "Romero"):
            self.assertIn(need, names)
        for s in staff:
            self.assertIn(f'id="{s["slug"]}"', html)
            if s["image"] == "icon":
                self.assertIn(ROOT / f"public/company/art/{s['slug']}.svg", pages)
            else:
                self.assertTrue((ROOT / "public" / s["image"].lstrip("/")).is_file(), s["image"])

    def test_not_live_means_nothing_built_or_linked(self):
        live = site_chrome.is_live("/company/")
        self.assertEqual(bool(company.build(ROOT)), live)
        self.assertEqual((ROOT / "public/company").exists(), live)
        if not live:
            self.assertNotIn("Bad Company", (ROOT / "public/bad/index.html").read_text(encoding="utf-8"))

    def test_nothing_private_in_the_copy(self):
        text = (ROOT / "tools/company/staff.json").read_text(encoding="utf-8") + "".join(f() for f in staff_art.ICONS.values())
        for pat in (r"m5mac", r"m2mac", r"kif\b", r"roberto", r"@[\w-]+\.", r"https?://(?!www\.w3\.org)", r"/Users/", r"~/"):
            self.assertIsNone(re.search(pat, text), pat)


if __name__ == "__main__":
    unittest.main()
