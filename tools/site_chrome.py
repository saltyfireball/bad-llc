"""Shared page chrome for the generated pages: the head, the top bar nav and the footer.

Used by tools/works.py (Our work) and tools/sections.py (Projects, Bad News). Stdlib only, ASCII only.
"""
from html import escape

SITE = "https://bad.llc"

# The site nav on every generated page. (href, label)
NAV = (
    ("/work/", "Our work"),
    ("/projects/", "Projects"),
    ("/news/", "Bad News"),
    ("/#services", "Services"),
)


def e(s):
    return escape(str(s), quote=True)


def nav(current=""):
    cur = ' aria-current="page"'
    items = "\n".join(
        f'    <li><a href="{href}"{cur if href == current else ""}>{label}</a></li>' for href, label in NAV
    )
    return f"""<header class="topbar">
  <a class="topbar-mark" href="/">Bad Omen</a>
  <nav aria-label="Site"><ul>
{items}
  </ul></nav>
</header>
"""


def head(title, desc, path, image, body_class="work-page", scripts=("/work.js",), current=""):
    js = "".join(f'<script src="{s}" defer></script>\n' for s in scripts)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#0b0b0c">
<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/img/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preload" href="/kit/v1/fonts/pirata-one-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/kit/v1/fonts/geist-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/kit/v1/tokens.css">
<link rel="stylesheet" href="/kit/v1/footer.css">
<link rel="stylesheet" href="/style.css">
{js}<meta property="og:type" content="website">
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
