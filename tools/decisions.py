"""Bad Decisions: postmortems in the standard incident format (BAD-1456).

tools/decisions/NN-SLUG.json is one postmortem; tools/decisions/_page.json is the section's copy.
The pages are built only when the registry (tools/bad_sections.json) lists /decisions/ as live, or
when sections.py --drafts asks for them. Stdlib only, ASCII only.
"""
import json
from datetime import date
from pathlib import Path

import site_chrome as site
from site_chrome import e

PATH = "/decisions/"
NEED = ("slug", "id", "title", "date", "severity", "status", "summary", "timeline", "impact", "root_cause", "changes")


def load(root):
    folder = root / "tools" / "decisions"
    page = json.loads((folder / "_page.json").read_text(encoding="utf-8"))
    items = []
    for p in sorted(folder.glob("[!_]*.json")):
        item = json.loads(p.read_text(encoding="utf-8"))
        missing = [k for k in NEED if not item.get(k)]
        if missing:
            raise SystemExit(f"{p.name}: missing {', '.join(missing)}")
        date.fromisoformat(item["date"])
        items.append(item)
    items.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
    return page, items


def when(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def crumbs(here):
    return f"""  <nav class="crumbs" aria-label="Breadcrumb"><ol>
    <li><a href="/">Home</a></li>
    <li><a href="{PATH}">Bad Decisions</a></li>
    <li><span aria-current="page">{e(here)}</span></li>
  </ol></nav>
"""


def index(page, items):
    rows = "\n".join(
        f"""      <li class="pm-row">
        <a href="{PATH}{e(p['slug'])}/">
          <span class="pm-meta">{e(p['id'])} &middot; <time datetime="{e(p['date'])}">{when(p['date'])}</time> &middot; {e(p['severity'])}</span>
          <span class="pm-hl">{e(p['title'])}</span>
          <span class="pm-sum">{e(p['summary'])}</span>
        </a>
      </li>"""
        for p in items
    )
    body = f"""
<main id="main">
  <header class="work-hero work-hero-index">
    <p class="hero-pre">Bad Omen</p>
    <h1 class="work-title">Bad Decisions</h1>
    <p class="hero-lede">{e(page['intro'])}</p>
  </header>
  <section class="section" aria-label="Postmortems">
    <p class="kicker"><span>{len(items):02d}</span> Postmortems</p>
    <ul class="pm-list">
{rows}
    </ul>
  </section>
</main>
"""
    return site.head("Bad Decisions · Bad Omen", f"Bad Decisions: {page['intro']}", PATH, "/img/og.png",
                     body_class="work-page pm-page", scripts=(), current=PATH) + body + site.foot(e(page["foot"]))


def post(page, items, i):
    p = items[i]
    steps = "\n".join(
        f'      <li><span class="pm-when">{e(t["when"])}</span> <span class="pm-what">{e(t["what"])}</span></li>' for t in p["timeline"]
    )
    bullets = lambda xs: "\n".join(f"      <li>{e(x)}</li>" for x in xs)
    paras = "\n".join(f'    <p class="pm-p">{e(x)}</p>' for x in p["root_cause"])
    links = []
    if i > 0:
        links.append(f'<a class="btn btn-line" href="{PATH}{e(items[i - 1]["slug"])}/" rel="prev">Newer</a>')
    links.append(f'<a class="btn btn-solid" href="{PATH}">All postmortems</a>')
    if i < len(items) - 1:
        links.append(f'<a class="btn btn-line" href="{PATH}{e(items[i + 1]["slug"])}/" rel="next">Older</a>')
    body = f"""
<main id="main">
{crumbs(p['id'])}  <header class="work-hero cs-hero">
    <p class="hero-pre">Postmortem {e(p['id'])}</p>
    <h1 class="cs-title">{e(p['title'])}</h1>
    <dl class="pm-facts">
      <div><dt>Date</dt><dd><time datetime="{e(p['date'])}">{when(p['date'])}</time></dd></div>
      <div><dt>Severity</dt><dd>{e(p['severity'])}</dd></div>
      <div><dt>Status</dt><dd>{e(p['status'])}</dd></div>
    </dl>
  </header>

  <section class="section cs-section" aria-labelledby="pm-summary-h">
    <p class="kicker" id="pm-summary-h"><span>01</span> Summary</p>
    <p class="cs-lead">{e(p['summary'])}</p>
  </section>

  <section class="section cs-section" aria-labelledby="pm-timeline-h">
    <p class="kicker" id="pm-timeline-h"><span>02</span> Timeline</p>
    <ol class="pm-timeline">
{steps}
    </ol>
  </section>

  <section class="section cs-section" aria-labelledby="pm-impact-h">
    <p class="kicker" id="pm-impact-h"><span>03</span> Impact</p>
    <ul class="pm-bullets">
{bullets(p['impact'])}
    </ul>
  </section>

  <section class="section cs-section" aria-labelledby="pm-cause-h">
    <p class="kicker" id="pm-cause-h"><span>04</span> Root cause</p>
{paras}
  </section>

  <section class="section cs-section" aria-labelledby="pm-changes-h">
    <p class="kicker" id="pm-changes-h"><span>05</span> What we changed</p>
    <ul class="pm-bullets">
{bullets(p['changes'])}
    </ul>
  </section>
  <p class="work-back section pager">{" ".join(links)}</p>
</main>
"""
    desc = f"{p['title']}: {p['summary']}"
    return site.head(f"{p['title']} · Bad Decisions · Bad Omen", desc, f"{PATH}{p['slug']}/", "/img/og.png",
                     body_class="work-page pm-page", scripts=(), current=PATH) + body + site.foot(e(page["foot"]))


def build(root, drafts=False):
    if not (drafts or site.is_live(PATH)):
        return {}
    public = root / "public"
    page, items = load(root)
    out = {public / "decisions" / "index.html": index(page, items)}
    for i, p in enumerate(items):
        out[public / "decisions" / p["slug"] / "index.html"] = post(page, items, i)
    return out
