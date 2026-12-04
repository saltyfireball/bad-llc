"""The Bad ___ hub page, built from the registry in tools/bad_sections.json.

Adding a section is one entry there: name, path, tagline, live. Entries that are not live are
left out of the hub, the header dropdown and the footer. Stdlib only, ASCII only.
"""
import site_chrome as site
from site_chrome import e

TAGLINE = "Everything we make is Bad something."


def build(public):
    cards = "\n".join(
        f"""    <li class="bad-card"><a href="{e(s['path'])}">
      <span class="bad-name">{e(s['name'])}</span>
      <span class="bad-tag">{e(s['tagline'])}</span>
    </a></li>"""
        for s in site.SECTIONS
    )
    body = f"""
<main id="main" class="bad-hub">
  <p class="kicker">Index</p>
  <h1 class="bad-title">{e(site.HUB_LABEL)}</h1>
  <p class="bad-lede">{e(TAGLINE)}</p>
  <ul class="bad-list">
{cards}
  </ul>
</main>
"""
    page = site.head("Bad ___ \u00b7 Bad Omen", TAGLINE, site.HUB, "/img/og.png", body_class="work-page bad-page",
                     scripts=(), current=site.HUB)
    return {public / "bad" / "index.html": page + body + site.foot(e(TAGLINE))}
