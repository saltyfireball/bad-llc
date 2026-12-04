"""Bad Movies, Bad Reviews, Bad Code (BAD-1459) and Bad Advice (BAD-1460): small post sections from one builder.

tools/movies, tools/reviews and tools/code each hold _page.json (the section's copy) and one
NN-SLUG.json per post: slug, title, date, dek, meta [[key, value]], blocks [{h, q[] (a reader's letter), p[], list[], code}],
and for a movie "video" {src, poster, label} and "link" {href, label}. Posts run newest first.
Each section is built only when the registry (tools/bad_sections.json) lists its path as live, or
when sections.py --drafts asks for it. The video of a movie is the file already in /work/; nothing
is copied. Stdlib only, ASCII only.
"""
import json
from datetime import date

import site_chrome as site
from site_chrome import e

SECTIONS = {"movies": "/movies/", "reviews": "/reviews/", "code": "/code/", "advice": "/advice/"}
NEED = ("slug", "title", "date", "dek", "meta", "blocks")


def load(root, kind):
    folder = root / "tools" / kind
    page = json.loads((folder / "_page.json").read_text(encoding="utf-8"))
    posts = []
    for p in sorted(folder.glob("[!_]*.json")):
        post = json.loads(p.read_text(encoding="utf-8"))
        missing = [k for k in NEED if not post.get(k)]
        if missing:
            raise SystemExit(f"{p.name}: missing {', '.join(missing)}")
        date.fromisoformat(post["date"])
        posts.append(post)
    posts.sort(key=lambda x: (x["date"], x["slug"]), reverse=True)
    return page, posts


def when(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def block(b):
    out = []
    if b.get("h"):
        out.append(f'    <h2 class="post-h">{e(b["h"])}</h2>')
    if b.get("q"):
        out.append("    <blockquote class=\"post-letter\">\n" + "\n".join(f"      <p>{e(x)}</p>" for x in b["q"]) + "\n    </blockquote>")
    out += [f'    <p class="idea-p">{e(x)}</p>' for x in b.get("p", [])]
    if b.get("list"):
        out.append('    <ul class="pm-bullets">\n' + "\n".join(f"      <li>{e(x)}</li>" for x in b["list"]) + "\n    </ul>")
    if b.get("code"):
        out.append(f'    <pre class="post-code"><code>{e(b["code"])}</code></pre>')
    return "\n".join(out)


def index(kind, path, page, posts):
    rows = "\n".join(
        f"""      <li class="pm-row">
        <a href="{path}{e(p['slug'])}/">
          <span class="pm-meta"><time datetime="{e(p['date'])}">{when(p['date'])}</time></span>
          <span class="pm-hl">{e(p['title'])}</span>
          <span class="pm-sum">{e(p['dek'])}</span>
        </a>
      </li>"""
        for p in posts
    )
    body = f"""
<main id="main">
  <header class="work-hero work-hero-index">
    <p class="hero-pre">{e(page['kicker'])}</p>
    <h1 class="work-title">{e(page['title'])}</h1>
    <p class="hero-lede">{e(page['intro'])}</p>
  </header>
  <section class="section" aria-label="{e(page['count'])}">
    <p class="kicker"><span>{len(posts):02d}</span> {e(page['count'])}</p>
    <ul class="pm-list">
{rows}
    </ul>
  </section>
</main>
"""
    return site.head(f"{page['title']} · Bad Omen", f"{page['title']}: {page['intro']}", path, "/img/og.png",
                     body_class="work-page pm-page", scripts=(), current=path) + body + site.foot(e(page["foot"]))


def post(kind, path, page, posts, i):
    p = posts[i]
    facts = "\n".join(f'      <div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in p["meta"])
    video = ""
    if p.get("video"):
        v = p["video"]
        video = f"""
    <figure class="work-video">
      <video controls playsinline preload="metadata" poster="{e(v['poster'])}" aria-label="{e(v['label'])}">
        <source src="{e(v['src'])}" type="video/mp4">
      </video>
    </figure>"""
    link = ""
    if p.get("link"):
        link = f'\n  <p class="work-back section"><a class="btn btn-line" href="{e(p["link"]["href"])}">{e(p["link"]["label"])}</a></p>'
    links = []
    if i > 0:
        links.append(f'<a class="btn btn-line" href="{path}{e(posts[i - 1]["slug"])}/" rel="prev">{e(page["newer"])}</a>')
    links.append(f'<a class="btn btn-solid" href="{path}">{e(page["all"])}</a>')
    if i < len(posts) - 1:
        links.append(f'<a class="btn btn-line" href="{path}{e(posts[i + 1]["slug"])}/" rel="next">{e(page["older"])}</a>')
    body = f"""
<main id="main">
  <nav class="crumbs" aria-label="Breadcrumb"><ol>
    <li><a href="/">Home</a></li>
    <li><a href="{path}">{e(page['title'])}</a></li>
    <li><span aria-current="page">{e(p['title'])}</span></li>
  </ol></nav>
  <header class="work-hero cs-hero">
    <p class="hero-pre"><time datetime="{e(p['date'])}">{when(p['date'])}</time></p>
    <h1 class="cs-title">{e(p['title'])}</h1>
    <p class="work-tag">{e(p['dek'])}</p>{video}
    <dl class="pm-facts">
{facts}
    </dl>
  </header>
  <section class="section cs-section post-body">
{chr(10).join(block(b) for b in p['blocks'])}
  </section>{link}
  <p class="work-back section pager">{" ".join(links)}</p>
</main>
"""
    image = p["video"]["poster"] if p.get("video") else "/img/og.png"
    return site.head(f"{p['title']} · {page['title']} · Bad Omen", f"{p['title']}: {p['dek']}", f"{path}{p['slug']}/",
                     image, body_class="work-page pm-page", scripts=(), current=path) + body + site.foot(e(page["foot"]))


def build(root, drafts=False):
    out = {}
    for kind, path in SECTIONS.items():
        if not (drafts or site.is_live(path)):
            continue
        page, posts = load(root, kind)
        folder = root / "public" / kind
        out[folder / "index.html"] = index(kind, path, page, posts)
        for i, p in enumerate(posts):
            out[folder / p["slug"] / "index.html"] = post(kind, path, page, posts, i)
    return out
