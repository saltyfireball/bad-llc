#!/usr/bin/env python3
"""Build the Projects and Bad News pages (BAD-1399) from data files.

    tools/projects/NN-SLUG.json   one project: name, pitch, problem, solution, results, quote
    tools/news/NN-SLUG.json       one story: headline, dateline, published, body (paragraphs)
    tools/*/_page.json            the section's own copy (intro line, masthead, tagline, desk)

Projects run in file name order. Every story needs "published", an ISO 8601 date and time with its
America/New_York offset ("2026-12-03T09:27:00-05:00"), or the build stops; an optional "updated" in
the same form adds "Updated 2:14 PM" after the dateline. Stories run newest first, the newest is the
lead unless a story says "lead": true, and the story with "desk": "weather" fills the Weather box
(and only that box). Art is public/projects/SLUG/art.svg (or
public/news/SLUG/art.svg); without one the page uses the section's placeholder, so a new project or
story needs only its JSON file. Then:

It also writes public/feed.xml (RSS for Bad News), public/404.html, and the generated parts of the
hand-made public/index.html: the header, the Bad News and Projects teasers and the footer links, each
between <!-- NAME --> and <!-- /NAME --> markers (BAD-1402).

    python3 tools/sections.py            write public/projects/**, public/news/** and the pages above
    python3 tools/sections.py --drafts DIR  copy public/ to DIR with the sections that are not live built in
    python3 tools/sections.py --check    exit 1 if the committed pages are stale (tests use this)

deploy.sh runs this before it publishes. Stdlib only. ASCII only; page copy is UTF-8 in the JSON.
"""
import json
import re
import shutil
import sys
from datetime import datetime
from email.utils import format_datetime
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

import company
import decisions
import ideas
import posts
import research
import brand
import bad_hub
import site_chrome as site
from site_chrome import e

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"

# A result that starts with a number shows the number big: "84,000 requests served".
METRIC = re.compile(r"^(\$?[\d][\d,.]*(?:%|/hour| GB)?)\s+(.*)$")
NEWSROOM = ZoneInfo("America/New_York")


def stamp(path, s, key):
    """The story's `key` time as an aware datetime; stops the build when it is missing or not New York time."""
    raw = s.get(key)
    if raw is None and key == "published":
        sys.exit(f"{path.relative_to(ROOT)}: no \"published\" (add an ISO 8601 time such as 2026-12-03T09:27:00-05:00)")
    try:
        t = datetime.fromisoformat(raw)
    except (TypeError, ValueError):
        sys.exit(f"{path.relative_to(ROOT)}: \"{key}\" is not an ISO 8601 date and time: {raw!r}")
    if t.tzinfo is None or t.utcoffset() != t.astimezone(NEWSROOM).utcoffset():
        sys.exit(f"{path.relative_to(ROOT)}: \"{key}\" needs its America/New_York offset: {raw!r}")
    return t


def clock(t):
    return f"{t.hour % 12 or 12}:{t.minute:02d} {'AM' if t.hour < 12 else 'PM'}"


def dateline_time(s):
    """THURSDAY, DECEMBER 3, 2026 \u00b7 9:27 AM ET, plus Updated 2:14 PM when the story has an update."""
    t = s["_published"]
    text = f"{t:%A, %B} {t.day}, {t.year} \u00b7 {clock(t)} ET".upper()
    out = f'<time datetime="{t.isoformat()}">{text}</time>'
    if s.get("_updated"):
        u = s["_updated"]
        out += f' <span class="news-upd">Updated <time datetime="{u.isoformat()}">{clock(u)}</time></span>'
    return out


def card_time(s):
    t = s["_published"]
    return f'<time class="news-when" datetime="{t.isoformat()}">{t:%b} {t.day} \u00b7 {clock(t)}</time>'


def load(kind):
    folder = ROOT / "tools" / kind
    page = json.loads((folder / "_page.json").read_text(encoding="utf-8"))
    items = []
    for p in sorted(folder.glob("[!_]*.json")):
        item = json.loads(p.read_text(encoding="utf-8"))
        if kind == "news":
            item["_published"] = stamp(p, item, "published")
            if "updated" in item:
                item["_updated"] = stamp(p, item, "updated")
        items.append(item)
    if kind == "news":
        items.sort(key=lambda s: s["_published"], reverse=True)
    return page, items


def art(kind, item):
    """URL of an item's illustration, or the section placeholder when it has none."""
    name = item.get("image", "art.svg")
    if (PUBLIC / kind / item["slug"] / name).is_file():
        return f"/{kind}/{item['slug']}/{name}"
    return f"/{kind}/placeholder.svg"


LABEL = re.compile(r'aria-label="([^"]*)"')


def alt(kind, item, title):
    """Alt text for an item's art: the drawing's own aria-label, or a plain line when it has none."""
    url = art(kind, item)
    if url != f"/{kind}/placeholder.svg":
        m = LABEL.search((PUBLIC / url.lstrip("/")).read_text(encoding="utf-8")[:2000])
        if m:
            return m.group(1)
    return f"Illustration for {title}"


def crumbs(kind, label, here):
    return f"""  <nav class="crumbs" aria-label="Breadcrumb"><ol>
    <li><a href="/">Home</a></li>
    <li><a href="/{kind}/">{label}</a></li>
    <li><span aria-current="page">{here}</span></li>
  </ol></nav>
"""


def more(kind, items, i, title, n=3):
    """The next n items after this one (wrapping round), as small cards: 'More bad news' / 'More projects'."""
    pool = [it for it in items[i + 1:] + items[:i] if it.get("desk") != "weather"][:n]
    cards = []
    for it in pool:
        name = it.get("headline") or it["name"]
        when = f"\n          {card_time(it)}" if kind == "news" else ""
        cards.append(f"""      <li class="more-card">
        <a href="/{kind}/{e(it['slug'])}/">
          <img src="{art(kind, it)}" alt="" width="320" height="180" loading="lazy">{when}
          <span class="more-hl">{e(name)}</span>
        </a>
      </li>""")
    return f"""  <section class="section more" aria-labelledby="more-h">
    <p class="kicker" id="more-h"><span>{len(pool):02d}</span> {title}</p>
    <ul class="more-list">
{chr(10).join(cards)}
    </ul>
  </section>
"""


def metric(text):
    m = METRIC.match(text)
    if m:
        return f'<span class="metric-n">{e(m.group(1))}</span> <span class="metric-t">{e(m.group(2))}</span>'
    return f'<span class="metric-t metric-only">{e(text)}</span>'


def projects_index(page, items):
    cards = "\n".join(
        f"""      <li class="card work-card">
        <a class="work-card-link" href="/projects/{e(p['slug'])}/">
          <img src="{art('projects', p)}" alt="" width="320" height="180" loading="lazy">
          <span class="work-card-rel">Case study {i:02d}</span>
          <h3>{e(p['name'])}</h3>
          <p>{e(p['pitch'])}</p>
        </a>
      </li>"""
        for i, p in enumerate(items, 1)
    )
    body = f"""
<main id="main">
  <header class="work-hero work-hero-index">
    <p class="hero-pre">Bad Omen</p>
    <h1 class="work-title">Projects</h1>
    <p class="hero-lede">{e(page['intro'])}</p>
  </header>
  <section class="section" id="case-studies" aria-label="Case studies">
    <p class="kicker"><span>{len(items):02d}</span> Case studies</p>
    <ul class="cards proj-cards">
{cards}
    </ul>
  </section>
</main>
"""
    desc = f"Projects: {page['intro']}"
    return site.head("Projects \u00b7 Bad Omen", desc, "/projects/", art("projects", items[0]),
                     body_class="work-page proj-page", scripts=(), current="/projects/") + body + site.foot(e(page["intro"]))


def pager(kind, items, i, label):
    links = []
    if i > 0:
        p = items[i - 1]
        links.append(f'<a class="btn btn-line" href="/{kind}/{e(p["slug"])}/" rel="prev">Previous</a>')
    links.append(f'<a class="btn btn-solid" href="/{kind}/">{label}</a>')
    if i < len(items) - 1:
        n = items[i + 1]
        links.append(f'<a class="btn btn-line" href="/{kind}/{e(n["slug"])}/" rel="next">Next</a>')
    return f'  <p class="work-back section pager">{" ".join(links)}</p>\n'


def project_page(page, items, i):
    p = items[i]
    base = f"/projects/{p['slug']}/"
    results = "\n".join(f"      <li>{metric(r)}</li>" for r in p["results"])
    body = f"""
<main id="main">
{crumbs("projects", "Projects", f"Case study {i + 1:02d}")}  <header class="work-hero cs-hero">
    <p class="hero-pre">Case study {i + 1:02d}</p>
    <h1 class="cs-title">{e(p['name'])}</h1>
    <p class="work-tag">{e(p['pitch'])}</p>
    <figure class="cs-art"><img src="{art('projects', p)}" alt="{e(alt('projects', p, p['name']))}" width="320" height="180"></figure>
  </header>

  <section class="section cs-section" id="problem" aria-labelledby="problem-h">
    <p class="kicker"><span>01</span> Problem</p>
    <p id="problem-h" class="cs-lead">{e(p['problem'])}</p>
  </section>

  <section class="section cs-section" id="solution" aria-labelledby="solution-h">
    <p class="kicker"><span>02</span> Solution</p>
    <p id="solution-h" class="cs-lead">{e(p['solution'])}</p>
  </section>

  <section class="section cs-section" id="results" aria-labelledby="results-h">
    <p class="kicker" id="results-h"><span>03</span> Results</p>
    <ul class="metrics">
{results}
    </ul>
  </section>

  <section class="section cs-section" aria-label="Pull quote">
    <figure class="pull cs-pull">
      <blockquote><p>&ldquo;{e(p['quote']['text'])}&rdquo;</p></blockquote>
      <figcaption>&mdash; {e(p['quote']['who'])}</figcaption>
    </figure>
  </section>
{more("projects", items, i, "More projects")}{pager("projects", items, i, "All projects")}</main>
"""
    desc = f"{p['name']}: {p['pitch']}"
    return site.head(f"{p['name']} \u00b7 Projects \u00b7 Bad Omen", desc, base, art("projects", p),
                     body_class="work-page proj-page", scripts=(), current="/projects/") + body + site.foot(e(page["intro"]))


def masthead(page, level="h1"):
    desk = "".join(f"<li><span>{e(k)}:</span> {e(v)}</li>" for k, v in page["desk"])
    return f"""  <header class="news-mast">
    <{level} class="news-title"><a href="/news/">{e(page['masthead'])}</a></{level}>
    <p class="news-tag">{e(page['tagline'])}</p>
    <ul class="news-desk">{desk}</ul>
  </header>
"""


def news_index(page, items):
    lead, weather, rest = front(items)
    rows = "\n".join(
        f"""      <li class="news-row">
        <a href="/news/{e(s['slug'])}/">
          <img src="{art('news', s)}" alt="" width="320" height="180" loading="lazy">
          <span class="news-meta"><span class="news-dl">{e(s['dateline'])}</span> {card_time(s)}</span>
          <span class="news-hl">{e(s['headline'])}</span>
        </a>
      </li>"""
        for s in rest
    )
    wx = ""
    if weather:
        wx = f"""    <aside class="news-wx" aria-labelledby="wx-h">
      <p class="news-wx-k" id="wx-h">{e(page['desk'][1][0])}</p>
      <p class="news-wx-by">{e(page['desk'][1][1])} {card_time(weather)}</p>
      <img src="{art('news', weather)}" alt="" width="320" height="180">
      <p class="news-wx-hl"><a href="/news/{e(weather['slug'])}/">{e(weather['headline'])}</a></p>
      <p>{e(weather['body'][0])}</p>
    </aside>
"""
    body = f"""
<main id="main" class="news">
{masthead(page)}
  <div class="news-front">
    <article class="news-lead">
      <a class="news-lead-link" href="/news/{e(lead['slug'])}/">
        <img src="{art('news', lead)}" alt="" width="320" height="180">
        <span class="news-meta"><span class="news-dl">{e(lead['dateline'])}</span> {card_time(lead)}</span>
        <h2 class="news-lead-hl">{e(lead['headline'])}</h2>
      </a>
      <p>{e(lead['body'][0])}</p>
      <p class="news-more"><a href="/news/{e(lead['slug'])}/">Read the story</a></p>
    </article>
{wx}  </div>
  <section class="news-list" aria-labelledby="more-h">
    <p class="kicker" id="more-h"><span>{len(rest):02d}</span> More bad news</p>
    <ul>
{rows}
    </ul>
  </section>
</main>
"""
    desc = f"{page['masthead']}: {page['tagline']}"
    return site.head("Bad News \u00b7 Bad Omen", desc, "/news/", art("news", lead),
                     body_class="work-page news-page", scripts=(), current="/news/") + body + site.foot(e(page["tagline"]))


def story_page(page, items, i):
    s = items[i]
    base = f"/news/{s['slug']}/"
    paras = [f'      <p><span class="news-dl">{e(s["dateline"])}.</span> {e(s["body"][0])}</p>']
    paras += [f"      <p>{e(b)}</p>" for b in s["body"][1:]]
    body = f"""
<main id="main" class="news">
{crumbs("news", "Bad News", "Story")}{masthead(page, level="p")}
  <article class="news-story">
    <h1 class="news-story-hl">{e(s['headline'])}</h1>
    <p class="news-dateline">{dateline_time(s)}</p>
    <figure class="news-story-art"><img src="{art('news', s)}" alt="{e(alt('news', s, s['headline']))}" width="320" height="180"></figure>
    <div class="news-body">
{chr(10).join(paras)}
    </div>
  </article>
{more("news", items, i, "More bad news")}{pager("news", items, i, "Front page")}</main>
"""
    desc = f"{s['headline']}. {page['masthead']}: {page['tagline']}"
    return site.head(f"{s['headline']} \u00b7 Bad News", desc, base, art("news", s),
                     body_class="work-page news-page", scripts=(), current="/news/") + body + site.foot(e(page["tagline"]))


def front(items):
    """The front page's pick: the lead, the weather story, and the rest newest first."""
    lead = next((s for s in items if s.get("lead")), items[0])
    weather = next((s for s in items if s.get("desk") == "weather"), None)
    return lead, weather, [s for s in items if s is not lead and s is not weather]


def home_news(page, items):
    """The Bad News block on the home page: the lead, three more headlines and the Cat's weather."""
    lead, weather, rest = front(items)
    heads = "\n".join(
        f"""          <li><a href="/news/{e(s['slug'])}/">{card_time(s)} <span class="home-hl">{e(s['headline'])}</span></a></li>"""
        for s in rest[:3]
    )
    wx = ""
    if weather:
        wx = f"""        <p class="home-wx"><span class="news-wx-k">{e(page['desk'][1][0])}</span> <a href="/news/{e(weather['slug'])}/">{e(weather['headline'])}</a> <span class="home-wx-by">{e(page['desk'][1][1])}</span></p>
"""
    return f"""  <section class="section home-news" id="news" aria-labelledby="news-h">
    <p class="kicker"><span>01</span> Bad News</p>
    <h2 id="news-h">{e(page['masthead'])} <span class="home-news-tag">{e(page['tagline'])}</span></h2>
    <div class="home-news-grid">
      <article class="news-lead">
        <a class="news-lead-link" href="/news/{e(lead['slug'])}/">
          <img src="{art('news', lead)}" alt="" width="320" height="180">
          <span class="news-meta"><span class="news-dl">{e(lead['dateline'])}</span> {card_time(lead)}</span>
          <h3 class="news-lead-hl">{e(lead['headline'])}</h3>
        </a>
        <p>{e(lead['body'][0])}</p>
      </article>
      <div class="home-news-side">
        <p class="home-side-k">Also breaking</p>
        <ul class="home-heads">
{heads}
        </ul>
{wx}      </div>
    </div>
    <p class="home-all"><a class="btn btn-solid" href="/news/">The whole front page</a> <a class="btn btn-line" href="/feed.xml">RSS feed</a></p>
  </section>
"""


def home_projects(items, n=6):
    """The case study strip on the home page."""
    cards = "\n".join(
        f"""        <li class="card work-card">
          <a class="work-card-link" href="/projects/{e(p['slug'])}/">
            <img src="{art('projects', p)}" alt="" width="320" height="180" loading="lazy">
            <span class="work-card-rel">Case study {i:02d}</span>
            <h3>{e(p['name'])}</h3>
            <p>{e(p['pitch'])}</p>
          </a>
        </li>"""
        for i, p in enumerate(items[:n], 1)
    )
    return f"""    <ul class="cards proj-cards home-proj">
{cards}
    </ul>
    <p class="proj-all"><a class="btn btn-solid" href="/projects/">All {len(items)} case studies</a></p>
"""


def home(news_page, stories, projects):
    """The hand-made home page with its generated parts (header, teasers, footer links) brought up to date."""
    html = (PUBLIC / "index.html").read_text(encoding="utf-8")
    html = site.splice(html, "site:nav", site.nav())
    html = site.splice(html, "home:news", home_news(news_page, stories))
    html = site.splice(html, "home:projects", home_projects(projects))
    return site.splice(html, "site:foot-nav", "  " + site.foot_nav() + "\n")


def lost(projects):
    """The 404 page. Served at any depth, so every link is root-relative."""
    museum = next((p for p in projects if p["slug"] == "404-museum"), None)
    exhibit = ""
    if museum:
        exhibit = f"""  <p class="lost-museum">This page has been moved to the <a href="/projects/{e(museum['slug'])}/">{e(museum['name'])}</a>, where it is very happy.</p>
"""
    body = f"""
<main id="main" class="hero lost">
  <div class="mark" aria-hidden="true">
    <img src="/img/raven.svg" alt="" width="120" height="150">
  </div>
  <p class="hero-pre">Error 404</p>
  <h1>This page was a bad omen.</h1>
  <p class="hero-lede">It&rsquo;s gone now.</p>
{exhibit}  <p class="hero-cta">
    <a class="btn btn-solid" href="/">Back to safety</a>
    <a class="btn btn-line" href="/news/">Bad News</a>
    <a class="btn btn-line" href="/projects/">Projects</a>
  </p>
</main>
"""
    return site.head("Gone \u00b7 Bad Omen", "This page was a bad omen. It's gone now.", "/404", "/img/og.png",
                     body_class="lost-page", scripts=(), robots="noindex") + body + site.foot("Nothing to see here. Literally.")


def feed(page, items):
    """RSS 2.0 for Bad News, newest first, from the same story files."""
    def x(t):
        return escape(str(t), quote=False)
    entries = []
    for s in items:
        url = f"{site.SITE}/news/{s['slug']}/"
        entries.append(f"""  <item>
    <title>{x(s['headline'])}</title>
    <link>{url}</link>
    <guid isPermaLink="true">{url}</guid>
    <pubDate>{format_datetime(s['_published'])}</pubDate>
    <description>{x(s['body'][0])}</description>
  </item>""")
    newest = max(s.get("_updated") or s["_published"] for s in items)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>Bad News from Bad Omen</title>
  <link>{site.SITE}/news/</link>
  <description>{x(page['tagline'])}</description>
  <language>en-us</language>
  <lastBuildDate>{format_datetime(newest)}</lastBuildDate>
  <atom:link href="{site.SITE}/feed.xml" rel="self" type="application/rss+xml"/>
{chr(10).join(entries)}
</channel>
</rss>
"""


def build(drafts=False):
    out = {}
    news_page, items = load("news")
    page, projects = load("projects")
    out.update(research.build(ROOT))
    out.update(brand.build(ROOT))
    out.update(bad_hub.build(PUBLIC))
    out.update(decisions.build(ROOT, drafts))
    out.update(company.build(ROOT, drafts))
    out.update(ideas.build(ROOT, drafts))
    out.update(posts.build(ROOT, drafts))
    out[PUBLIC / "projects" / "index.html"] = projects_index(page, projects)
    for i, p in enumerate(projects):
        out[PUBLIC / "projects" / p["slug"] / "index.html"] = project_page(page, projects, i)
    page = news_page
    out[PUBLIC / "news" / "index.html"] = news_index(page, items)
    for i, s in enumerate(items):
        out[PUBLIC / "news" / s["slug"] / "index.html"] = story_page(page, items, i)
    out[PUBLIC / "feed.xml"] = feed(page, items)
    out[PUBLIC / "404.html"] = lost(projects)
    if (PUBLIC / "index.html").is_file():
        out[PUBLIC / "index.html"] = home(page, items, projects)
    return out


def main():
    if "--drafts" in sys.argv:
        # A copy of public/ with the sections that are not live built in, for screenshots and review.
        # Nothing here touches public/.
        out = Path(sys.argv[sys.argv.index("--drafts") + 1]).resolve()
        shutil.copytree(PUBLIC, out, dirs_exist_ok=True)
        for p, h in build(drafts=True).items():
            dest = out / p.relative_to(PUBLIC)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(h, encoding="utf-8")
        print(f"drafts built in {out}")
        return
    pages = build()
    if "--check" in sys.argv:
        stale = [str(p.relative_to(ROOT)) for p, h in pages.items() if not p.exists() or p.read_text(encoding="utf-8") != h]
        if stale:
            print("stale (run python3 tools/sections.py):", *stale)
            sys.exit(1)
        return
    for p, h in pages.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(h, encoding="utf-8")
    print(f"wrote {len(pages)} pages")


if __name__ == "__main__":
    main()
