"""Staff icons for Bad Company (BAD-1457): one flat 160x160 SVG per bot, in the site palette.

The animals and the people already have art on the site; the bots get these. The icons are built at
page-build time and written only when /company/ is live (or in a drafts build), so nothing here
sits in public/ before then. Stdlib only, ASCII only.
"""

INK2, LINE = "#121213", "#2a2926"
BONE, BONE2, ASH, ASHLT = "#e8e2d6", "#c9c3b7", "#6b6760", "#a29d93"
RED, MANILA, MANILA_MID = "#b3261e", "#cbb88c", "#4a4234"
CROW2 = "#3a3f52"
MONO = 'font-family="Geist Mono, ui-monospace, Menlo, monospace"'


def wrap(label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160" role="img" aria-label="{label}">'
            f'<rect width="160" height="160" fill="{INK2}"/>'
            f'<circle cx="80" cy="80" r="66" fill="{BONE}" opacity=".05"/>{body}</svg>\n')


def scotty():
    return wrap("A hard hat on a crossed wrench", (
        f'<g transform="rotate(35 80 96)"><rect x="74" y="46" width="12" height="96" rx="4" fill="{ASHLT}"/>'
        f'<circle cx="80" cy="46" r="16" fill="{ASHLT}"/><rect x="74" y="26" width="12" height="20" fill="{INK2}"/></g>'
        f'<g transform="rotate(-35 80 96)"><rect x="74" y="46" width="12" height="96" rx="4" fill="{ASH}"/>'
        f'<circle cx="80" cy="46" r="16" fill="{ASH}"/><rect x="74" y="26" width="12" height="20" fill="{INK2}"/></g>'
        f'<path d="M38 88a42 42 0 0 1 84 0Z" fill="{MANILA}"/><rect x="32" y="86" width="96" height="10" rx="5" fill="{MANILA}"/>'
        f'<rect x="75" y="46" width="10" height="42" fill="{MANILA_MID}"/><rect x="77" y="46" width="6" height="42" fill="{RED}"/>'))


def reviewer():
    return wrap("A rubber stamp that has just stamped NO", (
        f'<rect x="58" y="22" width="44" height="14" rx="7" fill="{BONE}"/><rect x="72" y="34" width="16" height="36" fill="{BONE2}"/>'
        f'<rect x="46" y="68" width="68" height="18" rx="3" fill="{ASHLT}"/><rect x="50" y="84" width="60" height="6" rx="2" fill="{ASH}"/>'
        f'<g transform="rotate(-6 80 122)"><rect x="42" y="104" width="76" height="36" rx="3" fill="none" stroke="{RED}" stroke-width="4"/>'
        f'<text x="80" y="132" {MONO} font-size="24" font-weight="700" fill="{RED}" text-anchor="middle" letter-spacing="4">NO</text></g>'))


def dispatcher():
    return wrap("A headset with a microphone, at the front desk", (
        f'<path d="M40 88V80a40 40 0 0 1 80 0v8" fill="none" stroke="{BONE}" stroke-width="7" stroke-linecap="round"/>'
        f'<rect x="30" y="84" width="20" height="34" rx="8" fill="{ASHLT}"/><rect x="110" y="84" width="20" height="34" rx="8" fill="{ASHLT}"/>'
        f'<path d="M120 112c0 20-16 28-38 28" fill="none" stroke="{BONE}" stroke-width="5" stroke-linecap="round"/>'
        f'<circle cx="78" cy="140" r="7" fill="{RED}"/>'))


def blackfish():
    return wrap("A black fish with a gear on its flank", (
        f'<path d="M28 80c20-30 62-34 92-6l24-18v48l-24-18c-30 28-72 24-92-6Z" fill="{CROW2}" stroke="{ASH}" stroke-width="3" stroke-linejoin="round"/>'
        f'<circle cx="52" cy="76" r="6" fill="{BONE}"/><circle cx="50" cy="75" r="2.4" fill="{INK2}"/>'
        f'<circle cx="92" cy="82" r="11" fill="none" stroke="{ASHLT}" stroke-width="5" stroke-dasharray="5 4"/>'
        f'<circle cx="92" cy="82" r="6" fill="none" stroke="{ASHLT}" stroke-width="3"/>'
        f'<circle cx="40" cy="118" r="4" fill="none" stroke="{ASH}" stroke-width="2"/><circle cx="52" cy="130" r="2.5" fill="none" stroke="{ASH}" stroke-width="2"/>'))


def dotfiles():
    cells = "".join(f'<rect x="{x}" y="{y}" width="12" height="12" fill="{MANILA}" opacity=".85"/>' for x in (50, 74, 98) for y in (50, 74))
    return wrap("A building with a single dot above the door", (
        f'<rect x="36" y="34" width="88" height="106" fill="{CROW2}" stroke="{ASH}" stroke-width="3"/>{cells}'
        f'<rect x="68" y="108" width="24" height="32" fill="{INK2}" stroke="{ASHLT}" stroke-width="3"/>'
        f'<circle cx="80" cy="22" r="7" fill="{RED}"/>'))


def avatar():
    return wrap("A figure under a coat hanger", (
        f'<path d="M80 22a6 6 0 1 1 6 6v6" fill="none" stroke="{BONE}" stroke-width="4" stroke-linecap="round"/>'
        f'<path d="M80 36 34 62h92Z" fill="none" stroke="{BONE}" stroke-width="4" stroke-linejoin="round"/>'
        f'<circle cx="80" cy="84" r="17" fill="{MANILA}"/><path d="M42 142c0-30 16-44 38-44s38 14 38 44Z" fill="{RED}"/>'
        f'<path d="M80 100v42" stroke="{INK2}" stroke-width="3"/>'))


def planet_express():
    return wrap("A small delivery ship beside a ringed planet", (
        f'<circle cx="112" cy="50" r="22" fill="{CROW2}" stroke="{ASH}" stroke-width="3"/>'
        f'<ellipse cx="112" cy="50" rx="34" ry="8" fill="none" stroke="{ASHLT}" stroke-width="3" transform="rotate(-18 112 50)"/>'
        f'<path d="M26 104c0-16 18-26 50-26s50 10 50 26-18 26-50 26-50-10-50-26Z" fill="{BONE2}" stroke="{ASH}" stroke-width="3"/>'
        f'<path d="M26 100 14 84v40l12-16Z" fill="{RED}"/><circle cx="92" cy="100" r="9" fill="{CROW2}" stroke="{ASH}" stroke-width="3"/>'
        f'<path d="M50 140h-22M60 148H34" stroke="{ASH}" stroke-width="3" stroke-linecap="round"/>'))


ICONS = {f.__name__.replace("_", "-"): f for f in (scotty, reviewer, dispatcher, blackfish, dotfiles, avatar, planet_express)}
