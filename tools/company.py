"""Bad Company: the Bad Omen staff page (BAD-1457).

tools/company/staff.json lists the staff in order (slug, name, title, image, bio); an image of
"icon" means a generated icon from tools/staff_art.py, written next to the page. The pages and
icons are built only when the registry (tools/bad_sections.json) lists /company/ as live, or when
sections.py --drafts asks for them. Stdlib only, ASCII only.
"""
import json

import site_chrome as site
import staff_art
from site_chrome import e

PATH = "/company/"


def load(root):
    folder = root / "tools" / "company"
    page = json.loads((folder / "_page.json").read_text(encoding="utf-8"))
    staff = json.loads((folder / "staff.json").read_text(encoding="utf-8"))
    for s in staff:
        miss = [k for k in ("slug", "name", "title", "image", "bio") if not s.get(k)]
        if miss:
            raise SystemExit(f"company staff {s.get('slug', '?')}: missing {', '.join(miss)}")
        if s["image"] == "icon" and s["slug"] not in staff_art.ICONS:
            raise SystemExit(f"company staff {s['slug']}: no icon in tools/staff_art.py")
    return page, staff


def src(s):
    return f"{PATH}art/{s['slug']}.svg" if s["image"] == "icon" else s["image"]


def build(root, drafts=False):
    if not (drafts or site.is_live(PATH)):
        return {}
    public = root / "public"
    page, staff = load(root)
    cards = "\n".join(
        f"""      <li class="staff-card" id="{e(s['slug'])}">
        <img src="{e(src(s))}" alt="{e(s['name'])}" width="160" height="160" loading="lazy">
        <h2>{e(s['name'])}{(' &ldquo;' + e(s['nickname']) + '&rdquo;') if s.get('nickname') else ''}</h2>
        <p class="staff-card-role">{e(s['title'])}</p>
        <p>{e(s['bio'])}</p>
      </li>"""
        for s in staff
    )
    body = f"""
<main id="main">
  <header class="work-hero work-hero-index">
    <p class="hero-pre">Bad Omen</p>
    <h1 class="work-title">Bad Company</h1>
    <p class="hero-lede">{e(page['intro'])}</p>
  </header>
  <section class="section" aria-label="Staff">
    <p class="kicker"><span>{len(staff):02d}</span> Staff</p>
    <ul class="staff-grid">
{cards}
    </ul>
  </section>
</main>
"""
    html = site.head("Bad Company · Bad Omen", f"Bad Company: {page['intro']}", PATH, "/img/og.png",
                     body_class="work-page staff-page", scripts=(), current=PATH) + body + site.foot(e(page["foot"]))
    out = {public / "company" / "index.html": html}
    for s in staff:
        if s["image"] == "icon":
            out[public / "company" / "art" / f"{s['slug']}.svg"] = staff_art.ICONS[s["slug"]]()
    return out
