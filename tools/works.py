#!/usr/bin/env python3
"""Build the "Our work" pages (BAD-932) from tools/works/*.json.

Each JSON file is one fake work; its media lives in public/work/SLUG/. Adding a work is a new
JSON file plus its media, then:

    python3 tools/works.py            write public/work/index.html and public/work/SLUG/index.html
    python3 tools/works.py --check    exit 1 if the committed pages are stale (tests use this)

The video is one line of the JSON: "video" (a file in the work's folder), with "poster".
Stdlib only. ASCII only; page copy is UTF-8 in the JSON.
"""
import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "tools" / "works"
OUT = ROOT / "public" / "work"
SITE = "https://bad.llc"


def e(s):
    return escape(str(s), quote=True)


def head(title, desc, path, image, depth_note=""):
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
<script src="/work.js" defer></script>
<meta property="og:type" content="website">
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
<body class="work-page">
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <a class="topbar-mark" href="/">Bad Omen</a>
  <nav aria-label="Site"><ul>
    <li><a href="/work/">Our work</a></li>
    <li><a href="/#services">Services</a></li>
  </ul></nav>
</header>
"""


def foot():
    return """
<footer class="bo-foot">
  <p class="foot-mark">bad.llc &middot; est. 2026 &middot; no refunds</p>
  <p>Every work on this page is fake. The budget is the most real part.</p>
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


def section(n, kicker, h, inner, sid):
    return f"""
  <section class="section" id="{sid}" aria-labelledby="{sid}-h">
    <p class="kicker"><span>{n:02d}</span> {e(kicker)}</p>
    <h2 id="{sid}-h">{h}</h2>
{inner}
  </section>
"""


def work_page(w):
    base = f"/work/{w['slug']}/"
    video = f"""
  <figure class="work-video">
    <video controls playsinline preload="metadata" poster="{base}{e(w['poster'])}" aria-label="{e(w['video_label'])}">
      <source src="{base}{e(w['video'])}" type="video/mp4">
    </video>
  </figure>"""
    story = "\n".join(f"      <p>{e(p)}</p>" for p in w["story"])
    top = f"""
<main id="main">
  <header class="work-hero">
    <p class="hero-pre">{e(w['release'])}</p>
    <h1 class="work-title">{e(w['title'])}</h1>
    <p class="work-tag">{e(w['tagline'])}</p>
{video}
    <p class="work-rating">{e(w['rating'])}</p>
  </header>

  <section class="section work-story" id="story" aria-labelledby="story-h">
    <p class="kicker"><span>01</span> The story</p>
    <h2 id="story-h" class="work-logline">{e(w['logline'])}</h2>
    <div class="work-prose">
{story}
    </div>
  </section>
"""
    facts = "\n".join(
        f"""      <li class="card fact"><span class="fact-k">{e(f['k'])}</span><span class="fact-v">{e(f['v'])}</span><p>{e(f['note'])}</p></li>"""
        for f in w["facts"]
    )
    quotes = "\n".join(
        f"""      <figure class="pull">
        <blockquote><p>&ldquo;{e(q['q'])}&rdquo;</p></blockquote>
        <figcaption>&mdash; {e(q['who'])}. {e(q['ctx'])}</figcaption>
      </figure>"""
        for q in w["quotes"]
    )
    reviews = "\n".join(
        f"""      <figure class="pull review">
        <blockquote><p>&ldquo;{e(r['q'])}&rdquo;</p></blockquote>
        <figcaption>&mdash; {e(r['who'])} <span class="stars">{e(r['stars'])}</span></figcaption>
      </figure>"""
        for r in w["reviews"]
    )
    cast = "\n".join(
        f"""      <li class="card">
        <h3>{e(c['name'])}</h3>
        <p class="cast-role">{e(c['role'])}</p>
        <p>{e(c['bio'])}</p>
        <p class="risk"><span class="risk-k">Risk</span> <span class="risk-v">{e(c['risk'])}</span></p>
      </li>"""
        for c in w["cast"]
    )
    gallery = "\n".join(
        f"""      <li><a href="{base}{e(g['src'])}" data-gallery><img src="{base}{e(g['src'])}" alt="{e(g['alt'])}" width="960" height="540" loading="lazy"></a></li>"""
        for g in w["gallery"]
    )
    body = (
        section(2, "Facts", e(w["facts_title"]), f'    <ul class="cards facts">\n{facts}\n    </ul>', "facts")
        + section(3, "Quotes", e(w["quotes_title"]), f'    <div class="quote-list">\n{quotes}\n    </div>', "quotes")
        + section(4, "Stills", e(w["gallery_title"]), f'    <ul class="gallery">\n{gallery}\n    </ul>', "stills")
        + section(5, "Cast", e(w["cast_title"]), f'    <ul class="cards">\n{cast}\n    </ul>', "cast")
        + section(6, "Reviews", e(w["reviews_title"]), f'    <div class="quote-list">\n{reviews}\n    </div>', "reviews")
        + f"""
  <p class="work-back section"><a class="btn btn-line" href="/work/">All our work</a></p>
</main>
"""
    )
    desc = f"{w['title']}: {w['logline']} {w['release']}."
    return head(f"{w['title']} \u00b7 Our work \u00b7 Bad Omen", desc, base, f"{base}{w['poster']}") + top + body + foot()


def index_page(works):
    cards = "\n".join(
        f"""      <li class="card work-card">
        <a class="work-card-link" href="/work/{e(w['slug'])}/">
          <img src="/work/{e(w['slug'])}/{e(w['poster'])}" alt="" width="1280" height="720" loading="lazy">
          <span class="work-card-rel">{e(w['release'])}</span>
          <h3>{e(w['title'])}</h3>
          <p>{e(w['card'])}</p>
        </a>
        <p class="risk"><span class="risk-k">Risk</span> <span class="risk-v">{e(w['risk'])}</span></p>
      </li>"""
        for w in works
    )
    first = works[0]
    body = f"""
<main id="main">
  <header class="work-hero work-hero-index">
    <p class="hero-pre">Bad Omen presents</p>
    <h1 class="work-title">Our work</h1>
    <p class="hero-lede">Films, series and other things we have not made. Every one has a budget. None of them has a release date you should plan around.</p>
  </header>
  <section class="section" id="works" aria-labelledby="works-h">
    <p class="kicker"><span>01</span> Now showing</p>
    <h2 id="works-h">Works that do not exist</h2>
    <ul class="cards">
{cards}
    </ul>
  </section>
</main>
"""
    return (
        head("Our work \u00b7 Bad Omen", "Our work: the films and series Bad Omen has not made. Budgets are real. Nothing else is.", "/work/", f"/work/{first['slug']}/{first['poster']}")
        + body
        + foot()
    )


def build():
    works = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(DATA.glob("*.json"))]
    out = {OUT / "index.html": index_page(works)}
    for w in works:
        out[OUT / w["slug"] / "index.html"] = work_page(w)
    return out


def main():
    pages = build()
    if "--check" in sys.argv:
        stale = [str(p.relative_to(ROOT)) for p, h in pages.items() if not p.exists() or p.read_text(encoding="utf-8") != h]
        if stale:
            print("stale (run python3 tools/works.py):", *stale)
            sys.exit(1)
        return
    for p, h in pages.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(h, encoding="utf-8")
        print("wrote", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
