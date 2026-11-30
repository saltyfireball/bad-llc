"""Romero the opossum (BAD-1197): hand-made SVG in the raven's style.

Same family as public/img/raven.svg: viewBox 0 0 120 150, faces left, cream
rim stroke (1.8), soft gradients, one small night-shift prop.

    python3 tools/romero.py --sheet OUT.svg        concept sheet (4 takes)
    python3 tools/romero.py --take A OUT.svg       one take as a standalone svg
"""
import sys

RIM = 'stroke="url(#r-rim)" stroke-width="1.8" stroke-linejoin="round"'
PINK = "#e8a0a8"
PINK_D = "#c9737f"

DEFS = """<defs>
<linearGradient id="r-rim" gradientUnits="userSpaceOnUse" x1="20" y1="10" x2="100" y2="140"><stop offset="0" stop-color="#e8e2d6"/><stop offset=".5" stop-color="#bdb6a9"/><stop offset="1" stop-color="#6b6760"/></linearGradient>
<linearGradient id="r-fur" gradientUnits="userSpaceOnUse" x1="30" y1="10" x2="95" y2="140"><stop offset="0" stop-color="#b4b6c4"/><stop offset=".5" stop-color="#8a8c9b"/><stop offset="1" stop-color="#585a69"/></linearGradient>
<linearGradient id="r-belly" gradientUnits="userSpaceOnUse" x1="40" y1="80" x2="70" y2="140"><stop offset="0" stop-color="#f4efe4"/><stop offset="1" stop-color="#cfc9bb"/></linearGradient>
<linearGradient id="r-face" gradientUnits="userSpaceOnUse" x1="-30" y1="-24" x2="30" y2="26"><stop offset="0" stop-color="#fbf8f0"/><stop offset="1" stop-color="#ddd7c9"/></linearGradient>
<radialGradient id="r-glow" gradientUnits="userSpaceOnUse" cx="58" cy="78" r="66"><stop offset="0" stop-color="#e8e2d6" stop-opacity=".18"/><stop offset=".45" stop-color="#e8e2d6" stop-opacity=".09"/><stop offset="1" stop-color="#e8e2d6" stop-opacity="0"/></radialGradient>
</defs>"""


def tail(d, sw=5.5):
    return (f'<path fill="none" stroke="#0b0b0c" stroke-opacity=".55" stroke-width="{sw+1.2}" stroke-linecap="round" d="{d}"/>'
            f'<path fill="none" stroke="#d9aeb0" stroke-width="{sw}" stroke-linecap="round" d="{d}"/>'
            f'<path fill="none" stroke="#f3d3d3" stroke-width="1.2" stroke-linecap="round" opacity=".7" d="{d}" transform="translate(-.8 -1)"/>')


def ear(cx, cy, r):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#r-fur)" {RIM}/>'
            f'<circle cx="{cx-.5}" cy="{cy+.8}" r="{r*.58:.1f}" fill="{PINK}"/>'
            f'<circle cx="{cx-1.4}" cy="{cy-.2}" r="{r*.22:.1f}" fill="#f6cfd2"/>')


def hand(x, y, a=0, s=1.0):
    return (f'<g transform="translate({x} {y}) rotate({a}) scale({s})"><ellipse rx="4.6" ry="4" fill="{PINK}" stroke="#0b0b0c" stroke-opacity=".5" stroke-width=".8"/>'
            '<path fill="none" stroke="#a85a66" stroke-width=".8" stroke-linecap="round" d="M-2.6 -1.2L-3.4 -3M0 -2L0 -4M2.6 -1.2L3.4 -3"/></g>')


def foot(x, y, a=0):
    return (f'<g transform="translate({x} {y}) rotate({a})"><ellipse rx="8" ry="4.4" fill="{PINK}" stroke="url(#r-rim)" stroke-width="1.4"/>'
            '<path fill="none" stroke="#a85a66" stroke-width=".9" stroke-linecap="round" d="M-6.2 -1L-7 -2.6M-3.4 -2L-3.6 -3.8M-.4 -2.2L-.4 -4"/></g>')


def eye(style):
    """Eye at the head's local origin offset; returns svg for eye at (0,0)."""
    base = ('<ellipse rx="6.6" ry="7.6" fill="#0b0b0c" stroke="#e8e2d6" stroke-width=".7" stroke-opacity=".5"/>'
            '<ellipse cx="1.2" cy="1.8" rx="3.6" ry="4.2" fill="#2a2c3a" opacity=".8"/>'
            '<circle cx="2.2" cy="-2.6" r="2.4" fill="#fff"/><circle cx="-2.2" cy="2.6" r="1.1" fill="#fff" opacity=".9"/>')
    if style == "sleepy":
        lid = "M-7.4 -2.6C-3 -5.8 3.2 -5.8 7.6 -2.6C8.4 -6.4 4.6 -10 0 -10C-4.6 -10 -8.2 -6.4 -7.4 -2.6Z"
        return (base + f'<path d="{lid}" fill="#6e7080"/>'
                '<path d="M-7.4 -2.6C-3 -5.8 3.2 -5.8 7.6 -2.6" fill="none" stroke="#e8e2d6" stroke-width="1.4" stroke-linecap="round"/>')
    if style == "worried":
        return base + '<path d="M-6 -11L7 -14" fill="none" stroke="#e8e2d6" stroke-width="1.6" stroke-linecap="round" transform="rotate(14 0 -11)"/>'
    return base


def head(cx, cy, k, snout, estyle, tilt=0, mouth="smile"):
    tx = -(26 + snout)
    path = (f"M2 -24C22 -24 32 -6 28 12C24 26 4 28 -8 20C{tx+8} 20 {tx} 14 {tx} 8"
            f"C{tx} 2 {tx+8} -8 {tx+14} -16C-14 -22 -8 -24 2 -24Z")
    cap = f"M-60 -50L60 -50L60 2C34 -4 14 -16 -4 -14C-16 -12 -22 -22 {tx+12} -28Z"
    ex, ey = -11, -1
    m = {"smile": f"M{tx+2} 14C{tx+6} 19 {tx+12} 19 {tx+15} 15",
         "o": f"M{tx+5} 17C{tx+8} 19 {tx+11} 19 {tx+13} 17",
         "flat": f"M{tx+4} 16L{tx+14} 16"}[mouth]
    return (f'<g transform="translate({cx} {cy}) rotate({tilt}) scale({k})">'
            + ear(9, -23, 9.5) + ear(-8, -24, 8.5)
            + f'<clipPath id="hc{cx}{cy}"><path d="{path}"/></clipPath>'
            f'<path d="{path}" fill="url(#r-face)"/>'
            f'<g clip-path="url(#hc{cx}{cy})"><path d="{cap}" fill="url(#r-fur)"/>'
            f'<ellipse cx="{ex}" cy="{ey+1}" rx="11" ry="12" fill="#5a5c6c" opacity=".55"/></g>'
            f'<path d="{path}" fill="none" {RIM}/>'
            f'<g transform="translate({ex} {ey})">{eye(estyle)}</g>'
            f'<path d="M{tx+3} 8L{tx-10} 2M{tx+3} 10L{tx-11} 10M{tx+4} 12L{tx-8} 18" fill="none" stroke="#e8e2d6" stroke-width=".8" stroke-linecap="round" opacity=".8"/>'
            f'<ellipse cx="{tx+1.5}" cy="7.4" rx="4" ry="3.4" fill="{PINK}" stroke="#0b0b0c" stroke-opacity=".5" stroke-width=".8"/>'
            f'<circle cx="{tx+0.5}" cy="6.2" r="1.1" fill="#fbe4e6"/>'
            f'<path d="{m}" fill="none" stroke="#6b6760" stroke-width="1.1" stroke-linecap="round"/>'
            f'<ellipse cx="12" cy="10" rx="5" ry="3" fill="{PINK}" opacity=".35"/></g>')


def lanyard(x0, y0, x1, y1, bx, by, rot=-7, w=20, h=14):
    """Night-shift lanyard: red strap, cream card with a moon."""
    return (f'<path fill="none" stroke="#b3261e" stroke-width="1.4" stroke-linejoin="round" d="M{x0} {y0}L{bx+5} {by-1}M{x1} {y1}L{bx+w-5} {by-1}"/>'
            f'<g transform="rotate({rot} {bx+w/2} {by+h/2})"><rect x="{bx}" y="{by}" width="{w}" height="{h}" rx="1.4" fill="#e8e2d6" stroke="#0b0b0c" stroke-width=".6"/>'
            f'<rect x="{bx}" y="{by}" width="{w}" height="3" fill="#b3261e"/>'
            f'<rect x="{bx+w/2-2.2}" y="{by-1.4}" width="4.4" height="2.4" rx=".6" fill="#6b6760"/>'
            f'<path d="M{bx+6} {by+6}a3.6 3.6 0 1 0 4.4 5.2a2.9 2.9 0 0 1 -4.4 -5.2Z" fill="#24262f"/>'
            f'<path d="M{bx+12.5} {by+7.5}h4.5M{bx+12.5} {by+10}h4.5" stroke="#6b6760" stroke-width=".9" stroke-linecap="round"/></g>')


def body_ellipse(cx, cy, rx, ry, belly=True, bw=0.62):
    s = (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#r-fur)" {RIM}/>')
    if belly:
        s += f'<ellipse cx="{cx-rx*.18:.1f}" cy="{cy+ry*.12:.1f}" rx="{rx*bw:.1f}" ry="{ry*.78:.1f}" fill="url(#r-belly)"/>'
    return s


def take_a():
    """A: Pear. Seated, long gentle snout, hands clasped at the lanyard."""
    t = tail("M86 138C108 142 112 118 98 112C88 108 88 122 98 122")
    b = body_ellipse(62, 106, 27, 31)
    h = head(52, 58, 1.0, 10, "round")
    p = lanyard(46, 78, 60, 76, 40, 94)
    return (t + foot(48, 142, -4) + foot(76, 142, 4) + b + p + hand(56, 104, 0) + hand(70, 104, 0) + h)


def take_b():
    """B (refined): Night-shift mug. Sleepy lids, short snout, both hands on a mug.
    Layer order, back to front: tail, body, feet, lanyard, mug, arms, hands,
    head (covers the shoulder joins and the lanyard straps)."""
    tl = tail("M76 132C100 148 120 130 112 112C107 102 98 108 103 116")
    b = body_ellipse(60, 108, 28, 30)
    mug = ('<g>'
           '<path d="M86 104h8a3.6 3.6 0 0 1 0 8h-8" fill="none" stroke="#e8e2d6" stroke-width="2.4" stroke-linecap="round"/>'
           '<path d="M66 100h20v21a3 3 0 0 1 -3 3h-14a3 3 0 0 1 -3 -3Z" fill="#e8e2d6" stroke="#0b0b0c" stroke-width=".7" stroke-linejoin="round"/>'
           '<path d="M66 100h20v4h-20Z" fill="#b3261e"/>'
           '<path d="M72 111a3.4 3.4 0 1 0 4.2 4.8a2.8 2.8 0 0 1 -4.2 -4.8Z" fill="#24262f"/></g>')
    def arm(d):
        return (f'<path d="{d}" fill="none" stroke="url(#r-rim)" stroke-width="9" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="url(#r-fur)" stroke-width="6.6" stroke-linecap="round"/>')
    arms = arm("M54 82Q56 100 65 108") + arm("M78 82Q86 92 86 107")
    p = lanyard(44, 84, 58, 84, 34, 92, rot=-6, w=20, h=14)
    h = head(54, 56, 1.12, 3, "sleepy", tilt=-4, mouth="o")
    return (tl + b + foot(46, 140, -4) + foot(72, 140, 4) + p + mug + arms
            + hand(65, 109, 20) + hand(86, 108, -20) + h)


def take_c():
    """C: Worrywart. Big round head, tiny ball body, worried brows, sweat drop."""
    t = tail("M78 134C100 140 108 112 94 106C84 102 84 116 94 114")
    b = body_ellipse(60, 118, 22, 24, bw=.66)
    h = head(58, 66, 1.3, 0, "worried", tilt=3, mouth="flat")
    drop = f'<path d="M92 36C88 42 87 46 90 48C93 48 95 44 92 36Z" fill="#8e97ad" stroke="#e8e2d6" stroke-width=".7"/>'
    p = lanyard(52, 98, 66, 96, 46, 108, rot=-5, w=18, h=13)
    return (t + foot(50, 142, -4) + foot(72, 142, 4) + b + p + hand(54, 112, 10, .9) + hand(74, 112, -10, .9) + h + drop)


def take_d():
    """D: Bug breakfast. Standing, holds up a beetle, long cute snout, glint eyes."""
    t = tail("M80 134C98 146 118 126 108 108C102 98 90 106 96 114")
    b = (f'<path d="M44 74C36 92 38 116 44 134L82 134C88 116 88 92 78 74Z" fill="url(#r-fur)" {RIM}/>'
         '<path d="M50 80C45 96 46 116 50 132L72 132C76 116 76 96 70 80Z" fill="url(#r-belly)"/>')
    p = lanyard(52, 76, 68, 76, 52, 98, rot=-6, w=18, h=13)
    beetle = ('<g transform="translate(22 78) rotate(-20)"><ellipse rx="6" ry="4.6" fill="#2a2c3a" stroke="#e8e2d6" stroke-width=".8"/>'
              '<path d="M0 -4.4V4.4" stroke="#8e97ad" stroke-width=".8"/><circle cx="-6.4" cy="0" r="2.2" fill="#2a2c3a" stroke="#e8e2d6" stroke-width=".6"/>'
              '<path d="M-7.6 -1.6L-10 -4.2M-7.6 1.6L-10 4.2M-3 -4L-4 -7M3 -4L4 -7M-3 4L-4 7M3 4L4 7" stroke="#e8e2d6" stroke-width=".7" stroke-linecap="round"/>'
              '<circle cx="-6.8" cy="-.6" r=".5" fill="#fff"/></g>')
    arm = f'<path d="M46 92C38 92 32 88 28 82" fill="none" stroke="url(#r-fur)" stroke-width="7" stroke-linecap="round"/>'
    h = head(54, 50, .95, 14, "round", tilt=-6, mouth="smile")
    return (t + foot(52, 143, -4) + foot(76, 143, 4) + b + p + arm + hand(30, 80, -30, .9) + beetle + hand(64, 112, 0) + h)


TAKES = {
    "A": ("Pear", take_a, "Seated pear, long gentle snout, hands at his night-shift lanyard"),
    "B": ("Mug", take_b, "Sleepy lids, short snout, both hands round a night-shift mug"),
    "C": ("Worrywart", take_c, "Big round head, tiny body, worried brow, a sweat drop"),
    "D": ("Bug breakfast", take_d, "Standing, shyly offering a beetle, long snout, lanyard"),
}


def svg_one(key, label="Romero, an opossum on the night shift"):
    body = TAKES[key][1]()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 150" role="img" aria-label="{label}">'
            f'{DEFS}<circle id="romero-halo" cx="58" cy="78" r="66" fill="url(#r-glow)"/><g id="romero">{body}</g></svg>')


def sheet():
    cw, ch, pad, top = 120, 150, 14, 34
    W = pad + 4 * (cw + pad)
    H = top + ch + 56
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
           DEFS, f'<rect width="{W}" height="{H}" fill="#0b0b0c"/>',
           f'<text x="{pad}" y="20" fill="#e8e2d6" font-size="11" font-weight="700">ROMERO - concept takes (BAD-1197)</text>']
    for i, (k, (name, fn, blurb)) in enumerate(TAKES.items()):
        x = pad + i * (cw + pad)
        out.append(f'<g transform="translate({x} {top})"><rect width="{cw}" height="{ch}" rx="4" fill="#14141a" stroke="#2a2a32" stroke-width=".8"/>'
                   f'<circle cx="58" cy="78" r="66" fill="url(#r-glow)"/>{fn()}</g>')
        out.append(f'<text x="{x}" y="{top+ch+14}" fill="#e8e2d6" font-size="8.5" font-weight="700">{k}: {name}</text>')
        words, line, ln = blurb.split(), "", 0
        for w in words:
            if len(line) + len(w) > 30:
                out.append(f'<text x="{x}" y="{top+ch+25+ln*9}" fill="#a29d93" font-size="6.6">{line}</text>')
                line, ln = w, ln + 1
            else:
                line = (line + " " + w).strip()
        out.append(f'<text x="{x}" y="{top+ch+25+ln*9}" fill="#a29d93" font-size="6.6">{line}</text>')
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--sheet":
        open(a[1], "w").write(sheet())
    elif a[0] == "--take":
        open(a[2], "w").write(svg_one(a[1]))
