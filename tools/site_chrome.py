"""Shared page chrome for every page: the head, the site header and the footer (BAD-1402).

Used by tools/works.py (Our work) and tools/sections.py (Projects, Bad News, the 404 page and the
header, footer and teasers it writes into the hand-made home page). Stdlib only, ASCII only.
"""
import json
import re
from functools import lru_cache
from html import escape
from pathlib import Path

SITE = "https://bad.llc"
CONTACT = "mailto:john@bad.llc"

HUB = "/bad/"
HUB_LABEL = "Bad ___"

# The Bad sections: one registry (tools/bad_sections.json) drives the dropdown, the hub page and the
# footer. An entry is name, path, tagline and live; an entry that is not live is left out everywhere.
REGISTRY = tuple(json.loads((Path(__file__).resolve().parent / "bad_sections.json").read_text(encoding="utf-8")))
SECTIONS = tuple(s for s in REGISTRY if s["live"])


@lru_cache(maxsize=1)
def brand_tokens():
    return json.loads((Path(__file__).resolve().parent.parent / "public" / "brand" / "tokens.json").read_text(encoding="utf-8"))


def brand_color(division, name):
    """A color from public/brand/tokens.json (BAD-1500): the division's own, else the parent's."""
    tokens = brand_tokens()
    own = tokens["divisions"][division]["color"] if division else {}
    return (own.get(name) or tokens["parent"]["color"][name])["value"]


def is_live(path):
    """True when the registry lists the section at `path` as live. A section that is not live has no
    pages in public/ at all (BAD-1454): its builder skips it unless sections.py --drafts asks for it."""
    return any(s["path"] == path and s["live"] for s in REGISTRY)

# The site nav on every page, header and footer alike. (href, label); HUB stands for the dropdown.
NAV = (
    ("/projects/", "Projects"),
    (HUB, HUB_LABEL),
    ("/work/", "Our work"),
    ("/#staff", "Staff"),
    (CONTACT, "Contact"),
)


def e(s):
    return escape(str(s), quote=True)


def nav(current=""):
    """The site header: the mark (home), then the sections. nav.js turns the list into a menu on a phone."""
    cur = ' aria-current="page"'
    in_hub = current == HUB or current in {x["path"] for x in SECTIONS}
    sub = "\n".join(
        f'        <li><a href="{x["path"]}"{cur if x["path"] == current else ""}>{e(x["name"])}</a></li>'
        for x in ((dict(name="All of it", path=HUB),) + SECTIONS)
    )
    dropdown = f"""    <li class="topbar-dd{' is-here' if in_hub else ''}">
      <button class="topbar-dd-btn" type="button" aria-expanded="false" aria-controls="bad-menu">{HUB_LABEL}</button>
      <ul id="bad-menu" class="topbar-dd-list">
{sub}
      </ul>
    </li>"""
    items = "\n".join(
        dropdown if href == HUB else f'    <li><a href="{href}"{cur if href == current else ""}>{label}</a></li>'
        for href, label in NAV
    )
    return f"""<header class="topbar">
  <a class="topbar-mark" href="/"><img src="/img/eye.svg" alt="" width="32" height="32"><span>Bad Omen</span></a>
  <button class="topbar-menu" type="button" aria-expanded="false" aria-controls="site-nav" hidden><span class="topbar-menu-icon" aria-hidden="true"></span>Menu</button>
  <nav id="site-nav" class="topbar-nav" aria-label="Site"><ul>
{items}
  </ul></nav>
</header>
"""


def foot_nav():
    """The same links again at the bottom of every page, plus home and the Bad News feed."""
    links = (("/", "Home"),) + tuple(
        y for href, label in NAV for y in (((HUB, HUB_LABEL),) + tuple((x["path"], x["name"]) for x in SECTIONS) if href == HUB else ((href, label),))
    ) + (("/feed.xml", "RSS"),)
    items = "".join(f'<li><a href="{href}">{label}</a></li>' for href, label in links)
    return f"""<nav class="bo-foot-nav foot-site" aria-label="Footer"><ul>{items}</ul></nav>"""


def head(title, desc, path, image, body_class="work-page", scripts=("/work.js",), current="", robots="",
         styles=(), division=None):
    """division= puts data-division on <html>, so tokens.css switches every --bo-* to that division's
    tokens (BAD-1500); styles= adds stylesheets after style.css."""
    css = "".join(f'<link rel="stylesheet" href="{s}">\n' for s in styles)
    attr = f' data-division="{e(division)}"' if division else ""
    theme = brand_color(division, "ink")
    js = "".join(f'<script src="{s}" defer></script>\n' for s in ("/nav.js", *scripts))
    meta_robots = f'<meta name="robots" content="{robots}">\n' if robots else ""
    return f"""<!doctype html>
<html lang="en"{attr}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{meta_robots}<meta name="color-scheme" content="dark">
<meta name="theme-color" content="{theme}">
<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/img/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="Bad News" href="/feed.xml">
<link rel="preload" href="/kit/v1/fonts/pirata-one-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/kit/v1/fonts/geist-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/kit/v1/tokens.css">
<link rel="stylesheet" href="/brand/tokens.css">
<link rel="stylesheet" href="/kit/v1/footer.css">
<link rel="stylesheet" href="/style.css">
{css}{js}<meta property="og:type" content="website">
<meta property="og:site_name" content="Bad Omen">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}{image}">
</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
{nav(current)}"""


def foot(note):
    return f"""
<footer class="bo-foot">
  <p class="foot-mark">bad.llc &middot; est. 2026 &middot; no refunds</p>
  <p>{note}</p>
  {foot_nav()}
  <div class="bo-foot-band">
    <p class="bo-foot-mark">A Bad Omen project &middot; <a href="https://bad.llc">bad.llc</a></p>
    <nav class="bo-foot-nav" aria-label="Bad Omen projects">
      <ul>
        <li><a href="https://bad.llc" aria-current="page">bad.llc</a></li>
        <li><a href="https://cassie.sh">cassie.sh</a></li>
        <li><a href="https://carrie.sh">carrie.sh</a></li>
        <li><a href="https://github.com/saltyfireball/orca">Orca</a></li>
      </ul>
    </nav>
  </div>
</footer>
</body>
</html>
"""


def splice(html, name, block):
    """Replace what sits between <!-- NAME --> and <!-- /NAME --> in a hand-made page."""
    pat = re.compile(rf"(<!-- {re.escape(name)} -->\n).*?(<!-- /{re.escape(name)} -->)", re.S)
    if not pat.search(html):
        raise SystemExit(f"marker <!-- {name} --> is missing")
    return pat.sub(lambda m: m.group(1) + block + m.group(2), html, count=1)
