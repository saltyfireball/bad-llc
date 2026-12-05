"""Write the brand kit's logo files in public/brand/logo/ (BAD-1500).

Built from the marks the site already has: the eye from tools/art.py, Pirata One for names and
Geist Mono for the endorsement line, both OFL and read from public/kit/v1/fonts/. Run from the
repo root:

    uv run --with fonttools --with brotli python tools/brand_logos.py

Every lockup sits in one 240-unit-tall box with the eye on the left, so the clear space and
minimum sizes in public/brand/tokens.json mean the same thing for each. Dark grounds only.
"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import art  # noqa: E402
from glyphs import MONO, PIRATA, text_path  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "brand" / "logo"
TOKENS = json.loads((ROOT / "public" / "brand" / "tokens.json").read_text(encoding="utf-8"))
BONE = TOKENS["parent"]["color"]["bone"]["value"]
ASH_LT = TOKENS["parent"]["color"]["ash-lt"]["value"]
RED = TOKENS["parent"]["color"]["red"]["value"]
H = 240          # the eye's box; every lockup is this tall
GAP = 44         # eye to name


def n(v):
    return art.n(v)


def eye(prefix):
    return art.eye_parts(worn=True, ids=False, prefix=prefix)


def name_path(text, size, baseline):
    d, adv, (x0, y0, x1, y1) = text_path(text, PIRATA, size, H + GAP, baseline, tracking=1)
    return d, x1


def lockup(label, name, endorse=None, rule=None, prefix="lk"):
    """The eye, then the name. A division adds a short rule in its signal color and the
    Bad Omen endorsement in mono under the name."""
    if endorse is None:
        d, right = name_path(name, 150, 172)
        body = f'<g>{eye(prefix)}</g><path fill="{BONE}" d="{d}"/>'
        return art.svg(n(right + 4), H, body, label)
    d, right = name_path(name, 128, 128)
    e, eadv, (ex0, ey0, ex1, ey1) = text_path(endorse, MONO, 22, H + GAP + 4, 206, tracking=5, kern=False)
    rule_y = 156
    body = (f'<g>{eye(prefix)}</g><path fill="{BONE}" d="{d}"/>'
            f'<rect x="{H + GAP + 4}" y="{rule_y}" width="72" height="5" fill="{rule}"/>'
            f'<path fill="{ASH_LT}" d="{e}"/>')
    return art.svg(n(max(right, ex1) + 4), H, body, label)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    research = TOKENS["divisions"]["research"]["color"]
    files = {
        "mark.svg": art.svg(H, H, eye("mk"), "Bad Omen"),
        "wordmark.svg": art.wordmark()[0],
        "lockup.svg": lockup("Bad Omen", "Bad Omen", prefix="lk"),
        "lockup-research.svg": lockup("Bad Research, a Bad Omen division", "Bad Research",
                                      "A BAD OMEN DIVISION", research["cyan"]["value"], prefix="lr"),
        "lockup-news.svg": lockup("Bad News, a Bad Omen network (placeholder)", "Bad News",
                                  "A BAD OMEN NETWORK", RED, prefix="ln"),
    }
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="ascii")
    print(f"wrote {len(files)} logos to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
