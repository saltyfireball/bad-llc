"""Art for Bad Ideas (BAD-1458): a flat 320x180 scene per idea and a small flow diagram ("exhibit").

Simple drawings in the site palette. Built at page-build time and written only when /ideas/ is live
(or in a drafts build). Stdlib only, ASCII only.
"""
from html import escape

INK2, LINE = "#121213", "#2a2926"
BONE, BONE2, ASH, ASHLT = "#e8e2d6", "#c9c3b7", "#6b6760", "#a29d93"
RED, MANILA, MANILA_MID = "#b3261e", "#cbb88c", "#4a4234"
CROW2 = "#3a3f52"
MONO = 'font-family="Geist Mono, ui-monospace, Menlo, monospace"'


def frame(label, body, h=180):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 {h}" role="img" aria-label="{escape(label)}">'
            f'<rect width="320" height="{h}" fill="{INK2}"/><circle cx="160" cy="95" r="120" fill="{BONE}" opacity=".035"/>'
            f'<path d="M0 150H320" stroke="{LINE}" stroke-width="2"/>{body}</svg>\n')


def t(x, y, s, size=11, fill=BONE, anchor="middle", extra=""):
    return f'<text x="{x}" y="{y}" {MONO} font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'


def blackfish():
    return frame("A large black fish with a gear on its side, beside a small fork", (
        f'<path d="M60 90c30-44 110-48 160-6l40-26v76l-40-26c-50 42-130 38-160-6Z" fill="{CROW2}" stroke="{ASH}" stroke-width="3" stroke-linejoin="round"/>'
        f'<circle cx="100" cy="84" r="8" fill="{BONE}"/><circle cx="98" cy="83" r="3.2" fill="{INK2}"/>'
        f'<circle cx="170" cy="94" r="16" fill="none" stroke="{ASHLT}" stroke-width="7" stroke-dasharray="7 5"/><circle cx="170" cy="94" r="8" fill="none" stroke="{ASHLT}" stroke-width="4"/>'
        f'<path d="M280 110v32M272 110v14a8 8 0 0 0 16 0v-14M280 124v18" stroke="{MANILA}" stroke-width="3" stroke-linecap="round" fill="none"/>'))


def wardrobe():
    return frame("A wardrobe with its doors open and hangers inside", (
        f'<rect x="100" y="24" width="120" height="126" fill="{MANILA_MID}" stroke="{ASH}" stroke-width="3"/>'
        f'<rect x="108" y="32" width="104" height="110" fill="{INK2}"/>'
        f'<path d="M160 32v110" stroke="{ASH}" stroke-width="2"/>'
        f'<path d="M120 52l14 10 14-10M176 52l14 10 14-10" stroke="{BONE}" stroke-width="2.5" fill="none" stroke-linejoin="round"/>'
        f'<path d="M120 62h28l-4 52h-20ZM176 62h28l-4 52h-20Z" fill="{RED}" opacity=".85"/>'
        f'<path d="M100 24 64 38v108l36 4ZM220 24l36 14v108l-36 4Z" fill="{MANILA}" stroke="{ASH}" stroke-width="3" stroke-linejoin="round"/>'))


def newsroom():
    return frame("A desk with a typewriter and a stack of papers headlined EXTRA", (
        f'<rect x="40" y="118" width="240" height="14" fill="{MANILA}"/><path d="M60 132v18M260 132v18" stroke="{ASH}" stroke-width="4"/>'
        f'<rect x="64" y="90" width="80" height="28" rx="3" fill="{ASHLT}"/><rect x="80" y="74" width="48" height="18" fill="{BONE2}"/>'
        f'<path d="M72 100h64" stroke="{INK2}" stroke-width="2" stroke-dasharray="3 3"/>'
        f'<rect x="176" y="58" width="76" height="60" fill="{BONE}" transform="rotate(-4 214 88)"/>'
        f'{t(214, 82, "EXTRA", 15, INK2, extra="font-weight=\"700\" transform=\"rotate(-4 214 88)\"")}'
        f'<path d="M188 94h52M188 102h40M188 110h46" stroke="{ASH}" stroke-width="2" stroke-linecap="round" transform="rotate(-4 214 88)"/>'))


def phone():
    return frame("A telephone handset ringing, with a speech bubble", (
        f'<path d="M64 112c0-28 24-44 64-44s64 16 64 44l-20 4c-2-12-8-16-20-18h-48c-12 2-18 6-20 18Z" fill="{ASHLT}" stroke="{ASH}" stroke-width="3" stroke-linejoin="round"/>'
        f'<rect x="64" y="118" width="128" height="30" rx="6" fill="{CROW2}" stroke="{ASH}" stroke-width="3"/>'
        f'<path d="M104 40c-8 6-8 14 0 20M92 30c-14 12-14 28 0 40" stroke="{RED}" stroke-width="3" fill="none" stroke-linecap="round"/>'
        f'<rect x="212" y="52" width="86" height="40" rx="6" fill="{BONE}"/><path d="M226 92l-6 14 18-14Z" fill="{BONE}"/>{t(255, 77, "Hello.", 14, INK2)}'))


def office():
    return frame("A closed door with a sign that says OUT", (
        f'<rect x="108" y="24" width="104" height="126" fill="{MANILA_MID}" stroke="{ASH}" stroke-width="3"/>'
        f'<rect x="120" y="36" width="80" height="106" fill="{CROW2}"/><circle cx="188" cy="92" r="4" fill="{MANILA}"/>'
        f'<path d="M146 52v14M174 52v14" stroke="{ASHLT}" stroke-width="2"/>'
        f'<rect x="136" y="64" width="48" height="26" rx="3" fill="{MANILA}"/>{t(160, 82, "OUT", 15, INK2, extra="font-weight=\"700\"")}'
        f'<path d="M252 150v-36M252 114c-14-4-22-14-24-22M252 114c14-4 22-14 24-22M252 112c-4-14 0-22 4-28" stroke="{ASHLT}" stroke-width="3" fill="none" stroke-linecap="round"/>'))


def alarm():
    return frame("An alarm clock with a speech bubble asking whether you mean it", (
        f'<circle cx="130" cy="96" r="44" fill="{BONE2}" stroke="{ASH}" stroke-width="4"/><circle cx="130" cy="96" r="36" fill="{INK2}"/>'
        f'<path d="M130 96V70M130 96l18 10" stroke="{BONE}" stroke-width="4" stroke-linecap="round"/>'
        f'<circle cx="104" cy="56" r="12" fill="{RED}"/><circle cx="156" cy="56" r="12" fill="{RED}"/>'
        f'<path d="M110 144l-8 8M150 144l8 8" stroke="{ASH}" stroke-width="4" stroke-linecap="round"/>'
        f'<rect x="200" y="46" width="100" height="42" rx="6" fill="{BONE}"/><path d="M212 88l-6 14 18-14Z" fill="{BONE}"/>{t(250, 64, "Six?", 13, INK2)}{t(250, 80, "Do you mean it.", 9, ASH)}'))


def desk():
    return frame("A desk raised on its legs with numbered balls beside it", (
        f'<rect x="76" y="68" width="150" height="12" fill="{MANILA}"/><path d="M96 80v70M206 80v70" stroke="{ASH}" stroke-width="6"/>'
        f'<path d="M96 44v-12l-8 8M96 32l8 8M206 44v-12l-8 8M206 32l8 8" stroke="{BONE}" stroke-width="3" fill="none" stroke-linecap="round"/>'
        f'<circle cx="262" cy="132" r="14" fill="{BONE}"/>{t(262, 137, "7", 13, INK2)}<circle cx="244" cy="116" r="14" fill="{RED}"/>{t(244, 121, "3", 13, BONE)}'
        f'<circle cx="282" cy="116" r="14" fill="{MANILA}"/>{t(282, 121, "9", 13, INK2)}'))


def notes():
    sq = "".join(
        f'<g transform="rotate({r} {x + 15} {y + 15})"><rect x="{x}" y="{y}" width="30" height="30" fill="{MANILA}"/><path d="M{x + 6} {y + 10}h18M{x + 6} {y + 17}h12" stroke="{MANILA_MID}" stroke-width="2" stroke-linecap="round"/></g>'
        for x, y, r in ((100, 70, -6), (134, 52, 4), (170, 60, -3), (206, 76, 6), (118, 98, 3), (156, 94, -5), (192, 106, 4))
    )
    return frame("A cloud made of sticky notes", (
        f'<path d="M96 126c-26 0-34-30-8-40 0-30 40-34 56-16 16-22 60-16 64 12 30-2 40 34 8 44Z" fill="{CROW2}" stroke="{ASH}" stroke-width="3" stroke-linejoin="round"/>{sq}'))


SCENES = {f.__name__: f for f in (blackfish, wardrobe, newsroom, phone, office, alarm, desk, notes)}
SCENES["newsroom"] = newsroom


def exhibit(caption, nodes, notes):
    """A flow diagram: boxes joined by arrows, a caption under it."""
    n = len(nodes)
    w = (300 - 16 * (n - 1)) / n
    parts = []
    for i, name in enumerate(nodes):
        x = 10 + i * (w + 16)
        parts.append(f'<rect x="{x:.1f}" y="52" width="{w:.1f}" height="44" rx="4" fill="{CROW2}" stroke="{ASH}" stroke-width="2"/>')
        parts.append(t(round(x + w / 2, 1), 78, name, 9 if n > 3 else 10, BONE))
        if i < n - 1:
            ax = x + w + 2
            parts.append(f'<path d="M{ax:.1f} 74h12m-5-4 5 4-5 4" stroke="{RED}" stroke-width="2" fill="none" stroke-linecap="round"/>')
    parts.append(t(160, 128, caption, 11, BONE2))
    parts.append(t(160, 146, "Note: " + notes + ".", 9, ASHLT))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 170" role="img" aria-label="Diagram: {escape(caption)}">'
            f'<rect width="320" height="170" fill="{INK2}"/>{"".join(parts)}</svg>\n')
