"""Bad Decisions postmortems (BAD-1456): gated by the registry, complete, and scrubbed."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import decisions
import site_chrome

PATH = "/decisions/"


class Decisions(unittest.TestCase):
    def test_each_postmortem_has_the_standard_parts(self):
        _, items = decisions.load(ROOT)
        self.assertGreaterEqual(len(items), 2)
        pages = decisions.build(ROOT, drafts=True)
        for p in items:
            html = pages[ROOT / "public/decisions" / p["slug"] / "index.html"]
            for part in ("Summary", "Timeline", "Impact", "Root cause", "What we changed"):
                self.assertIn(f"</span> {part}</p>", html, p["slug"])

    def test_not_live_means_no_pages_and_no_links(self):
        live = site_chrome.is_live(PATH)
        built = decisions.build(ROOT)
        self.assertEqual(bool(built), live)
        self.assertEqual((ROOT / "public/decisions/index.html").exists(), live)
        if not live:
            self.assertNotIn('href="/decisions/"', site_chrome.nav())
            self.assertNotIn("Bad Decisions", (ROOT / "public/bad/index.html").read_text(encoding="utf-8"))

    def test_drafts_build_leaves_public_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, str(ROOT / "tools/sections.py"), "--drafts", tmp], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((Path(tmp) / "decisions/index.html").is_file())

    def test_nothing_private_in_the_copy(self):
        text = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "tools/decisions").glob("*.json"))
        for pat in (r"m5mac", r"m2mac", r"kif\b", r"roberto", r"@[\w-]+\.", r"https?://", r"\b\d{4}\b.*:8\d{3}", r"/Users/", r"~/"):
            self.assertIsNone(re.search(pat, text), pat)


if __name__ == "__main__":
    unittest.main()
