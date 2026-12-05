"""The brand kit (BAD-1500): tokens.json is the one source, and tokens.css, the kit page and the
site agree with it.

Run: python3 -m unittest tests.test_brand
"""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
BRAND = PUBLIC / "brand"
sys.path.insert(0, str(ROOT / "tools"))
import brand  # noqa: E402


def blocks(css):
    """{selector: {name: value}} for every rule in tokens.css that declares custom properties."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out = {}
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        props = dict(re.findall(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", body))
        if props:
            out[sel.strip()] = {k: v.strip() for k, v in props.items()}
    return out


class Brand(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tokens = json.loads((BRAND / "tokens.json").read_text(encoding="utf-8"))
        cls.css = blocks((BRAND / "tokens.css").read_text(encoding="utf-8"))

    def test_generated_files_are_current(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/brand.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_schema_is_versioned_and_valid(self):
        self.assertRegex(self.tokens["version"], r"^\d+\.\d+\.\d+$")
        brand.validate(self.tokens)
        self.assertEqual(set(self.tokens["divisions"]), {"research", "news", "hub"})
        self.assertEqual(self.tokens["divisions"]["research"]["status"], "live")

    def test_css_agrees_with_json(self):
        root = self.css[":root"]
        res = brand.resolve(self.tokens)
        for k, v in res["color"].items():
            self.assertEqual(root[f"--bo-{k}"], v["value"], k)
        for k, v in res["role"].items():
            self.assertEqual(root[f"--bo-role-{k}"], f"var(--bo-{v})", k)
        for k, v in res["type"]["size"].items():
            self.assertEqual(root[f"--bo-text-{k}"], v, k)
        for k, v in res["space"].items():
            self.assertEqual(root["--bo-section" if k == "section" else f"--bo-space-{k}"], v, k)
        for name, d in self.tokens["divisions"].items():
            scope = self.css[f'[data-division="{name}"]']
            res = brand.resolve(self.tokens, name)
            for k, v in d["color"].items():
                self.assertEqual(scope[f"--bo-{k}"], v["value"], f"{name} {k}")
            for k, v in res["role"].items():
                self.assertEqual(scope[f"--bo-role-{k}"], f"var(--bo-{v})", f"{name} {k}")
            for k, v in d["type"].get("family", {}).items():
                self.assertTrue(scope[f"--bo-{k}"].startswith(f'"{self.tokens["fonts"][v]["family"]}"'))

    def test_parent_matches_the_kit(self):
        """The parent's values are the kit's, so pages that read them now look the same."""
        kit = blocks((PUBLIC / "kit/v1/tokens.css").read_text(encoding="utf-8"))[":root"]
        root = self.css[":root"]
        norm = lambda v: v.replace('"', "").lower()  # noqa: E731
        shared = set(kit) & set(root)
        self.assertGreaterEqual(len(shared), 35)
        for k in shared - {"--bo-section"}:
            self.assertEqual(norm(root[k]), norm(kit[k]), k)
        self.assertEqual(set(kit) - set(root), set())

    def test_contrast_meets_wcag_aa(self):
        for division in (None, *self.tokens["divisions"]):
            for fg, fgh, bg, bgh, r, need, ok, _ in brand.contrast_rows(self.tokens, division):
                if ok is not None:
                    self.assertTrue(ok, f"{division or 'parent'}: {fg} {fgh} on {bg} {bgh} is {r:.2f}, needs {need}")
        self.assertAlmostEqual(brand.ratio("#ffffff", "#000000"), 21.0)
        self.assertAlmostEqual(brand.ratio("#777777", "#ffffff"), 4.48, places=2)

    def test_kit_page_records_contrast_and_logos(self):
        page = (BRAND / "index.html").read_text(encoding="utf-8")
        for division in (None, "research"):
            for fg, fgh, bg, bgh, r, *_ in brand.contrast_rows(self.tokens, division):
                self.assertIn(f"{r:.2f}:1", page)
        for d in [self.tokens["parent"], *self.tokens["divisions"].values()]:
            for lg in d.get("logo", {}).values():
                self.assertIn(f'src="{lg["file"]}"', page)
        self.assertIn('href="/brand/brand.css"', page)
        self.assertIn('data-division="research"', page)

    def test_logos_are_plain_svg(self):
        for f in sorted((BRAND / "logo").glob("*.svg")):
            text = f.read_text(encoding="ascii")
            self.assertTrue(text.startswith("<svg "), f.name)
            self.assertIn('role="img"', text)
            self.assertIn("aria-label=", text)
            self.assertNotIn("<text", text, "outlined text only")
            self.assertNotIn("<script", text)
            self.assertNotIn("href=", text.replace('xmlns="http://www.w3.org/2000/svg"', ""), f.name)

    def test_site_reads_tokens_css_and_research_is_the_division(self):
        pages = [p for p in PUBLIC.rglob("index.html") if "kit" not in p.parts]
        self.assertGreater(len(pages), 20)
        for p in pages + [PUBLIC / "404.html"]:
            html = p.read_text(encoding="utf-8")
            self.assertRegex(html, r'href="/?brand/tokens\.css"', str(p.relative_to(ROOT)))
            self.assertLess(html.index("kit/v1/tokens.css"), html.index("brand/tokens.css"))
            self.assertLess(html.index("brand/tokens.css"), html.index("style.css"))
            research = p.parts[-3:-1] and "research" in p.relative_to(PUBLIC).parts
            self.assertEqual('<html lang="en" data-division="research">' in html, bool(research), str(p))
            self.assertNotIn("BADRESEARCHREDACTED", html)

    def test_public_brand_files_have_no_private_details(self):
        bad = re.compile(r"slrm|192\.168\.|\b10\.\d+\.\d+\.\d+|\.local\b|localhost|m2mac|m5mac|zoidberg|kif\b|"
                         r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}|\(?\b\d{3}\)?[ .-]\d{3}[ .-]\d{4}\b", re.I)
        files = [p for p in BRAND.rglob("*") if p.is_file() and p.suffix in (".json", ".css", ".md", ".svg")]
        files += [ROOT / "tools/brand.py", ROOT / "tools/brand_logos.py"]
        for p in files:
            text = p.read_text(encoding="utf-8")
            self.assertTrue(text.isascii(), p.name)
            if p.suffix == ".svg":
                continue  # path data is all digits
            self.assertIsNone(bad.search(text), f"{p.name}: {bad.search(text)}")


if __name__ == "__main__":
    unittest.main()
