#!/usr/bin/env python3
"""Placeholder art for Projects and Bad News (BAD-1399): one flat 320x180 SVG per project and story.

Simple, friendly drawings in the site palette, standing in until real art arrives. The crow, the
cat and the opossum are drawn cute on purpose. Writes public/projects/SLUG/art.svg,
public/news/SLUG/art.svg and a placeholder.svg for each section (used when an item has no art).

    python3 tools/placeholder_art.py

A slug with no scene here gets no file and the page falls back to the placeholder. Real art
replaces a file in place. Stdlib only, ASCII only.
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"

INK, INK2, LINE = "#0b0b0c", "#121213", "#2a2926"
BONE, BONE2, ASH, ASHLT = "#e8e2d6", "#c9c3b7", "#6b6760", "#a29d93"
RED, MANILA, MANILA_MID = "#b3261e", "#cbb88c", "#4a4234"
CROW, CROW2 = "#2a2d3a", "#3a3f52"
FUR, FUR2, FACE = "#9a9cab", "#6e7080", "#f4efe4"
PINK = "#d99a9a"
MONO = "font-family=\"Geist Mono, ui-monospace, Menlo, monospace\""


def svg(label, *parts):
    body = "".join(parts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 180" role="img" aria-label="{label}">'
        f'<rect width="320" height="180" fill="{INK2}"/>'
        f'<circle cx="160" cy="95" r="120" fill="{BONE}" opacity=".035"/>'
        f'<path d="M0 150H320" stroke="{LINE}" stroke-width="2"/>'
        f"{body}</svg>\n"
    )


def g(x, y, s=1, inner="", flip=False, rot=0):
    sx = -s if flip else s
    r = f" rotate({rot})" if rot else ""
    return f'<g transform="translate({x} {y}) scale({sx} {s}){r}">{inner}</g>'


def text(x, y, t, size=12, fill=BONE, anchor="middle", extra=""):
    return f'<text x="{x}" y="{y}" {MONO} font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{t}</text>'


def eye(x, y, r=4.6):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}"/>'
            f'<circle cx="{x + r * .35}" cy="{y - r * .4}" r="{r * .38}" fill="#fff"/>')


# ---------- the cast ----------

def crow(x, y, s=1, flip=False, holding=""):
    """A round little crow facing right, standing on y."""
    inner = (
        f'<path d="M-20 -14L-36 -6L-34 -2L-22 -6Z" fill="{CROW}" stroke="{ASH}" stroke-width="1.2" stroke-linejoin="round"/>'
        f'<path d="M-4 -2L-6 6M6 -2L8 6M-9 6H-2M4 6H12" stroke="{MANILA}" stroke-width="2" stroke-linecap="round"/>'
        f'<ellipse cx="0" cy="-20" rx="22" ry="19" fill="{CROW}" stroke="{ASH}" stroke-width="1.2"/>'
        f'<ellipse cx="-4" cy="-18" rx="13" ry="10" fill="{CROW2}" transform="rotate(-18 -4 -18)"/>'
        f'<circle cx="8" cy="-42" r="15" fill="{CROW}" stroke="{ASH}" stroke-width="1.2"/>'
        f'<path d="M4 -57Q8 -64 12 -56" fill="none" stroke="{CROW}" stroke-width="3" stroke-linecap="round"/>'
        f'<circle cx="12" cy="-44" r="5.6" fill="#fbf8f0"/>' + eye(13.2, -44, 3)
        + f'<path d="M20 -42L31 -38L20 -34Z" fill="{MANILA}" stroke="{MANILA_MID}" stroke-width=".8" stroke-linejoin="round"/>'
        f'<circle cx="8" cy="-35" r="3" fill="{RED}" opacity=".45"/>' + holding
    )
    return g(x, y, s, inner, flip)


def cat(x, y, s=1, flip=False, closed=False):
    """A sitting cat, front on, standing on y."""
    eyes = (
        f'<path d="M-11 -46q4 3 8 0M3 -46q4 3 8 0" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>'
        if closed else eye(-7, -46, 4.4) + eye(7, -46, 4.4)
    )
    inner = (
        f'<path d="M16 -6C34 -6 38 -26 28 -30" fill="none" stroke="{MANILA}" stroke-width="7" stroke-linecap="round"/>'
        f'<ellipse cx="0" cy="-16" rx="20" ry="17" fill="{MANILA}"/>'
        f'<ellipse cx="0" cy="-12" rx="11" ry="11" fill="#e6d7b0"/>'
        f'<path d="M-8 -2v-6M8 -2v-6" stroke="{MANILA_MID}" stroke-width="1.4" stroke-linecap="round"/>'
        f'<path d="M-19 -52L-16 -70L-4 -60ZM19 -52L16 -70L4 -60Z" fill="{MANILA}" stroke="{MANILA}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M-15 -56L-14 -65L-8 -60ZM15 -56L14 -65L8 -60Z" fill="{PINK}"/>'
        f'<ellipse cx="0" cy="-44" rx="21" ry="17" fill="{MANILA}"/>'
        f'<path d="M-6 -59l2 5M0 -60v5M6 -59l-2 5" stroke="#a8946a" stroke-width="2" stroke-linecap="round"/>'
        + eyes
        + f'<path d="M-2 -40h4l-2 2.4Z" fill="{PINK}"/>'
        f'<path d="M-4 -36q2 2 4 0q2 2 4 0" fill="none" stroke="{MANILA_MID}" stroke-width="1.2" stroke-linecap="round"/>'
        f'<path d="M-10 -39h-12M-10 -37l-11 3M10 -39h12M10 -37l11 3" stroke="{MANILA_MID}" stroke-width=".8"/>'
        f'<circle cx="-12" cy="-38" r="3" fill="{RED}" opacity=".3"/><circle cx="12" cy="-38" r="3" fill="{RED}" opacity=".3"/>'
    )
    return g(x, y, s, inner, flip)


def opossum(x, y, s=1, flip=False, dead=False):
    """An opossum facing right on y. dead=True: on its back, feet up, x eyes, tongue out."""
    if dead:
        inner = (
            f'<path d="M-26 -8C-44 -6 -48 -22 -38 -24" fill="none" stroke="{PINK}" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M-14 -20l-3 -10M-2 -22v-11M10 -22l2 -10" stroke="{FUR2}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M-17 -30l-2 -3M-2 -33v-3M12 -32l1 -3" stroke="{PINK}" stroke-width="3" stroke-linecap="round"/>'
            f'<ellipse cx="-4" cy="-12" rx="26" ry="12" fill="{FUR}"/>'
            f'<ellipse cx="-4" cy="-17" rx="17" ry="6" fill="{FACE}" opacity=".8"/>'
            f'<circle cx="25" cy="-10" r="5" fill="{FUR2}"/><circle cx="25" cy="-10" r="2.6" fill="{PINK}"/>'
            f'<path d="M22 -16C30 -22 44 -16 48 -8C40 -2 26 -2 22 -6Z" fill="{FACE}"/>'
            f'<circle cx="48.5" cy="-8" r="2.4" fill="{PINK}"/>'
            f'<path d="M30 -14l4 4M34 -14l-4 4M38 -15l4 4M42 -15l-4 4" stroke="{INK}" stroke-width="1.5" stroke-linecap="round"/>'
            f'<path d="M38 -5q2 6 5 1" fill="{PINK}" stroke="{RED}" stroke-width=".6"/>'
        )
    else:
        inner = (
            f'<path d="M-24 -10C-44 -8 -50 -26 -38 -30C-32 -32 -30 -24 -35 -22" fill="none" stroke="{PINK}" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M-14 -6v7M-4 -6v7M8 -6v7M16 -6v7" stroke="{FUR2}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M-16 1h4M-6 1h4M6 1h4M14 1h4" stroke="{PINK}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="-18" rx="26" ry="16" fill="{FUR}"/>'
            f'<path d="M-18 -26q6 -6 14 -2M-12 -14q6 -5 12 -1" fill="none" stroke="{FUR2}" stroke-width="1.4" stroke-linecap="round"/>'
            f'<circle cx="18" cy="-42" r="6" fill="{FUR2}"/><circle cx="18" cy="-42" r="3.2" fill="{PINK}"/>'
            f'<path d="M14 -36C18 -46 32 -44 46 -30C40 -24 22 -20 16 -24C12 -28 12 -32 14 -36Z" fill="{FACE}"/>'
            f'<circle cx="46" cy="-30" r="2.8" fill="{PINK}"/>'
            + eye(28, -34, 3)
            + f'<circle cx="26" cy="-27" r="2.6" fill="{RED}" opacity=".3"/>'
        )
    return g(x, y, s, inner, flip)


def snake(x, y, s=1, full=False):
    """A round friendly python in coils, head up and to the right."""
    belly = (f'<ellipse cx="-6" cy="-26" rx="26" ry="20" fill="{MANILA}" stroke="{MANILA_MID}" stroke-width="1.4"/>'
             f'<path d="M-24 -30h36M-26 -22h40" stroke="#a8946a" stroke-width="2" stroke-dasharray="4 5"/>'
             if full else "")
    inner = (
        f'<ellipse cx="-4" cy="-8" rx="34" ry="10" fill="{MANILA}" stroke="{MANILA_MID}" stroke-width="1.4"/>'
        + belly
        + f'<path d="M20 -12C30 -30 18 -46 30 -58" fill="none" stroke="{MANILA_MID}" stroke-width="13" stroke-linecap="round"/>'
        f'<path d="M20 -12C30 -30 18 -46 30 -58" fill="none" stroke="{MANILA}" stroke-width="10.4" stroke-linecap="round"/>'
        f'<ellipse cx="36" cy="-62" rx="14" ry="11" fill="{MANILA}" stroke="{MANILA_MID}" stroke-width="1.4"/>'
        + eye(39, -66, 3.4)
        + f'<circle cx="44" cy="-59" r="2.4" fill="{RED}" opacity=".35"/>'
        f'<path d="M48 -60l8 1l-3 3M56 -59l-2 3" fill="none" stroke="{RED}" stroke-width="1.4" stroke-linecap="round"/>'
    )
    return g(x, y, s, inner)


# ---------- props ----------

def ram(x, y, w=56, label=""):
    chips = "".join(f'<rect x="{x + 5 + i * 12}" y="{y + 4}" width="9" height="9" fill="{INK}"/>' for i in range(int((w - 6) // 12)))
    pins = f'<path d="M{x + 3} {y + 18}H{x + w - 3}" stroke="{MANILA}" stroke-width="3" stroke-dasharray="2 2"/>'
    t = text(x + w / 2, y - 5, label, 10, ASHLT) if label else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="18" rx="2" fill="#3f6b4f"/>{chips}{pins}{t}'


def laptop(x, y, face="x"):
    faces = {
        "x": f'<path d="M{x + 18} {y + 12}l6 6M{x + 24} {y + 12}l-6 6M{x + 36} {y + 12}l6 6M{x + 42} {y + 12}l-6 6" stroke="{BONE}" stroke-width="2" stroke-linecap="round"/>'
             f'<path d="M{x + 24} {y + 28}q6 -4 12 0" fill="none" stroke="{BONE}" stroke-width="2" stroke-linecap="round"/>',
    }
    return (f'<rect x="{x}" y="{y}" width="60" height="40" rx="3" fill="{INK}" stroke="{ASH}" stroke-width="2"/>'
            + faces[face]
            + f'<path d="M{x - 8} {y + 44}H{x + 68}L{x + 62} {y + 40}H{x - 2}Z" fill="{ASH}"/>')


def bubble(x, y, w, t, size=11, tail="left"):
    tx = x + 14 if tail == "left" else x + w - 14
    return (f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" fill="{BONE}"/>'
            f'<path d="M{tx - 5} {y + 22}L{tx - 2 if tail == "left" else tx + 2} {y + 32}L{tx + 5} {y + 22}Z" fill="{BONE}"/>'
            + text(x + w / 2, y + 16, t, size, INK))


def ticket(x, y, rot=0, stamp=""):
    st = (f'<g transform="rotate(-12 {x + 22} {y + 16})"><rect x="{x + 4}" y="{y + 9}" width="38" height="13" fill="none" stroke="{RED}" stroke-width="1.6"/>'
          + text(x + 23, y + 19, stamp, 7, RED) + "</g>") if stamp else ""
    return (f'<g transform="rotate({rot} {x + 22} {y + 15})"><rect x="{x}" y="{y}" width="44" height="30" rx="2" fill="{MANILA}"/>'
            f'<path d="M{x + 6} {y + 8}h24M{x + 6} {y + 14}h30M{x + 6} {y + 20}h18" stroke="{MANILA_MID}" stroke-width="2" stroke-linecap="round"/>{st}</g>')


def peanut(x, y, rot=0, s=1):
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path d="M-9 -4C-14 -4 -14 6 -9 6C-6 6 -4 3 0 3C4 3 6 6 9 6C14 6 14 -4 9 -4C6 -4 4 -1 0 -1C-4 -1 -6 -4 -9 -4Z" fill="#c9a36b" stroke="#8a6e45" stroke-width="1"/>'
            f'<path d="M-10 0h3M8 0h3" stroke="#8a6e45" stroke-width="1"/></g>')


def cap(x, y, r=7):
    teeth = "".join(f'<circle cx="{x + r * math.cos(a / 8 * 6.283):.1f}" cy="{y + r * math.sin(a / 8 * 6.283):.1f}" r="1.8" fill="{RED}"/>' for a in range(8))
    return f'{teeth}<circle cx="{x}" cy="{y}" r="{r}" fill="{RED}"/><circle cx="{x}" cy="{y}" r="{r * .6}" fill="none" stroke="{BONE}" stroke-width="1" opacity=".6"/>'


def key(x, y, rot=0):
    return (f'<g transform="rotate({rot} {x} {y})"><circle cx="{x}" cy="{y}" r="6" fill="none" stroke="{MANILA}" stroke-width="3"/>'
            f'<path d="M{x + 6} {y}h18M{x + 18} {y}v5M{x + 22} {y}v4" stroke="{MANILA}" stroke-width="3" stroke-linecap="round"/></g>')


def chart_up(x, y, w=70, h=44, color=BONE):
    pts = f"M{x} {y + h}L{x + w * .3} {y + h * .6}L{x + w * .5} {y + h * .72}L{x + w} {y}"
    return (f'<path d="M{x} {y - 4}V{y + h}H{x + w + 6}" fill="none" stroke="{ASH}" stroke-width="1.5"/>'
            f'<path d="{pts}" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="M{x + w - 10} {y - 1}L{x + w + 1} {y - 1}L{x + w} {y + 10}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


def frame(x, y, w, h, inner=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{MANILA}"/>'
            f'<rect x="{x + 5}" y="{y + 5}" width="{w - 10}" height="{h - 10}" fill="{INK}"/>{inner}')


def house(x, y, lit=True):
    win = MANILA if lit else "#1c1c22"
    return (f'<path d="M{x} {y}L{x + 45} {y - 34}L{x + 90} {y}Z" fill="{ASH}"/>'
            f'<rect x="{x + 8}" y="{y}" width="74" height="50" fill="#26262b"/>'
            f'<rect x="{x + 16}" y="{y + 10}" width="18" height="16" fill="{win}"/><rect x="{x + 56}" y="{y + 10}" width="18" height="16" fill="{win}"/>'
            f'<rect x="{x + 38}" y="{y + 26}" width="14" height="24" fill="{INK}"/>')


def kettle(x, y, steam=True):
    st = (f'<path d="M{x + 2} {y - 22}q-4 -6 0 -12q4 -6 0 -12M{x + 10} {y - 22}q-4 -6 0 -12" fill="none" stroke="{BONE2}" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>' if steam else "")
    return (st + f'<path d="M{x - 14} {y}L{x - 10} {y - 20}H{x + 18}L{x + 22} {y}Z" fill="{BONE2}"/>'
            f'<path d="M{x + 18} {y - 14}l12 -8" stroke="{BONE2}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M{x - 6} {y - 20}q10 -12 20 0" fill="none" stroke="{ASH}" stroke-width="3"/>'
            f'<circle cx="{x + 4}" cy="{y - 8}" r="2" fill="{RED}"/>')


def ghost(x, y, s=1):
    inner = (f'<path d="M-14 6V-10C-14 -20 14 -20 14 -10V6L9 2L4 6L0 2L-4 6L-9 2Z" fill="{BONE}" opacity=".92"/>'
             + eye(-5, -8, 2.4) + eye(5, -8, 2.4)
             + f'<ellipse cx="0" cy="-1" rx="2.4" ry="3" fill="{INK}"/>')
    return g(x, y, s, inner)


def trophy(x, y):
    return (f'<path d="M{x - 16} {y - 48}H{x + 16}V{y - 36}C{x + 16} {y - 24} {x + 6} {y - 18} {x} {y - 18}C{x - 6} {y - 18} {x - 16} {y - 24} {x - 16} {y - 36}Z" fill="{MANILA}"/>'
            f'<path d="M{x - 16} {y - 44}h-6q0 12 8 12M{x + 16} {y - 44}h6q0 12 -8 12" fill="none" stroke="{MANILA}" stroke-width="3"/>'
            f'<rect x="{x - 3}" y="{y - 18}" width="6" height="10" fill="{MANILA}"/><rect x="{x - 12}" y="{y - 8}" width="24" height="8" fill="{MANILA_MID}"/>'
            + text(x, y - 30, "1st", 9, MANILA_MID))


def camera(x, y):
    return (f'<rect x="{x}" y="{y}" width="40" height="26" rx="3" fill="{ASH}"/>'
            f'<path d="M{x + 40} {y + 6}l14 -6v26l-14 -6Z" fill="{ASH}"/>'
            f'<path d="M{x + 14} {y + 26}l-8 30M{x + 26} {y + 26}l8 30M{x + 20} {y + 26}v30" stroke="{ASH}" stroke-width="2.4"/>'
            f'<circle cx="{x + 8}" cy="{y + 8}" r="3" fill="{RED}"/>')


def live_tag(x, y):
    return (f'<rect x="{x}" y="{y}" width="42" height="16" fill="{RED}"/><circle cx="{x + 8}" cy="{y + 8}" r="3" fill="#fff"/>'
            + text(x + 26, y + 12, "LIVE", 9, "#fff"))


def desk(x, y, w):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="34" fill="{INK}" stroke="{ASH}" stroke-width="1.5"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="6" fill="{RED}"/>')


def server(x, y, happy=True):
    mouth = (f'<path d="M{x + 12} {y + 30}q6 5 12 0" fill="none" stroke="{BONE}" stroke-width="1.8" stroke-linecap="round"/>')
    return (f'<rect x="{x}" y="{y}" width="36" height="48" rx="4" fill="#26262b" stroke="{ASH}" stroke-width="1.5"/>'
            f'<circle cx="{x + 12}" cy="{y + 20}" r="2.6" fill="{BONE}"/><circle cx="{x + 24}" cy="{y + 20}" r="2.6" fill="{BONE}"/>'
            + mouth + f'<path d="M{x + 6} {y + 8}h24M{x + 6} {y + 40}h24" stroke="{ASH}" stroke-width="2"/>'
            f'<circle cx="{x + 30}" cy="{y + 40}" r="2" fill="#6fcf8f"/>')


def money_bag(x, y, label):
    return (f'<path d="M{x - 8} {y - 50}L{x - 4} {y - 42}C{x - 26} {y - 34} {x - 28} {y} {x} {y}C{x + 28} {y} {x + 26} {y - 34} {x + 4} {y - 42}L{x + 8} {y - 50}Z" fill="{MANILA}" stroke="{MANILA_MID}" stroke-width="1.4"/>'
            f'<path d="M{x - 6} {y - 42}h12" stroke="{MANILA_MID}" stroke-width="2"/>' + text(x, y - 14, label, 12, MANILA_MID, extra='font-weight="700"'))


def duck(x, y, s=1):
    inner = (f'<path d="M-24 -10C-26 6 22 8 24 -6C26 -16 10 -14 4 -12C-4 -10 -18 -22 -24 -10Z" fill="#e8c25a"/>'
             f'<circle cx="8" cy="-26" r="13" fill="#e8c25a"/>' + eye(12, -29, 2.6)
             + f'<path d="M19 -25q10 0 10 4q-6 2 -10 0Z" fill="#e08a3c"/>'
             f'<circle cx="6" cy="-21" r="2.6" fill="{RED}" opacity=".35"/>'
             f'<path d="M-6 -30a14 14 0 0 1 28 0" fill="none" stroke="{INK}" stroke-width="2.4"/>'
             f'<rect x="-9" y="-32" width="5" height="9" rx="2" fill="{INK}"/><path d="M-6 -24q2 8 14 6" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    return g(x, y, s, inner)


def cloud(x, y, s=1, fill=ASH):
    return g(x, y, s, f'<path d="M-30 8H30C40 8 40 -8 28 -8C28 -20 10 -24 4 -14C-2 -22 -20 -20 -18 -6C-30 -8 -38 8 -30 8Z" fill="{fill}"/>')


def sun(x, y, r=12):
    rays = "".join(f'<path d="M{x} {y - r - 4}v-6" stroke="{MANILA}" stroke-width="2.4" stroke-linecap="round" transform="rotate({a} {x} {y})"/>' for a in range(0, 360, 45))
    return rays + f'<circle cx="{x}" cy="{y}" r="{r}" fill="{MANILA}"/>'


def rain(x, y, n=6):
    return "".join(f'<path d="M{x + i * 9} {y + (i % 2) * 6}l-3 8" stroke="{ASHLT}" stroke-width="2" stroke-linecap="round"/>' for i in range(n))


def cake_pop(x, y, s=1):
    sprinkles = "".join(f'<rect x="{dx}" y="{dy}" width="4" height="1.6" rx=".8" fill="{c}" transform="rotate({r} {dx} {dy})"/>'
                        for dx, dy, c, r in ((-8, -32, BONE, 30), (2, -36, MANILA, -20), (6, -26, BONE, 70), (-4, -24, MANILA, 10), (-11, -22, "#a9b6e8", -40)))
    inner = (f'<path d="M0 -12V30" stroke="{BONE2}" stroke-width="3" stroke-linecap="round"/>'
             f'<circle cx="0" cy="-26" r="17" fill="#e88aa0"/><path d="M-17 -24q8 8 17 2q9 6 17 -2" fill="none" stroke="#c96a80" stroke-width="2"/>'
             + sprinkles)
    return g(x, y, s, inner)


def demon(x, y, s=1):
    inner = (f'<path d="M-8 -26l-4 -10l9 6M8 -26l4 -10l-9 6" fill="{RED}"/>'
             f'<ellipse cx="0" cy="-12" rx="14" ry="15" fill="{RED}"/>'
             + eye(-5, -16, 2.6) + eye(5, -16, 2.6)
             + f'<path d="M-4 -6q4 -4 8 0" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>'
             f'<path d="M12 -8q12 4 6 14l4 -1" fill="none" stroke="{RED}" stroke-width="2.4" stroke-linecap="round"/>'
             f'<path d="M14 -26q3 -5 4 0q0 4 -4 4Z" fill="#a9b6e8"/>')
    return g(x, y, s, inner)


def phone(x, y, label="", ring=True):
    rings = (f'<path d="M{x - 8} {y + 10}q-6 14 0 28M{x - 16} {y + 4}q-9 20 0 40M{x + 40} {y + 10}q6 14 0 28M{x + 48} {y + 4}q9 20 0 40" fill="none" stroke="{RED}" stroke-width="2" stroke-linecap="round"/>' if ring else "")
    return (rings + f'<rect x="{x}" y="{y}" width="32" height="56" rx="6" fill="{INK}" stroke="{BONE2}" stroke-width="2"/>'
            f'<rect x="{x + 4}" y="{y + 8}" width="24" height="38" fill="{RED}"/>' + text(x + 16, y + 31, label, 10, "#fff", extra='font-weight="700"'))


def door(x, y):
    return (f'<rect x="{x}" y="{y}" width="46" height="78" fill="#26262b" stroke="{ASH}" stroke-width="2"/>'
            f'<circle cx="{x + 38}" cy="{y + 42}" r="2.6" fill="{MANILA}"/>'
            f'<rect x="{x + 6}" y="{y - 18}" width="34" height="13" fill="#3f6b4f"/>' + text(x + 23, y - 8, "EXIT", 9, "#fff"))


def fridge(x, y):
    return (f'<rect x="{x}" y="{y}" width="70" height="102" rx="6" fill="{BONE2}"/>'
            f'<path d="M{x} {y + 34}h70" stroke="{ASH}" stroke-width="2"/>'
            f'<path d="M{x + 60} {y + 10}v16M{x + 60} {y + 44}v24" stroke="{ASH}" stroke-width="3" stroke-linecap="round"/>')


def yogurt(x, y, c=BONE):
    return (f'<path d="M{x} {y}h18l-3 20h-12Z" fill="{c}"/><rect x="{x - 1}" y="{y - 3}" width="20" height="4" fill="{RED}"/>')


def chain(x1, y, x2):
    links = "".join(f'<ellipse cx="{x}" cy="{y}" rx="6" ry="3.6" fill="none" stroke="{ASHLT}" stroke-width="2"/>' for x in range(x1, x2, 9))
    return links


def calendar(x, y, label="FRI"):
    return (f'<rect x="{x}" y="{y}" width="42" height="44" rx="3" fill="{BONE}"/><rect x="{x}" y="{y}" width="42" height="12" fill="{RED}"/>'
            + text(x + 21, y + 9.5, label, 8, "#fff") + text(x + 21, y + 34, "!", 16, INK)
            + f'<path d="M{x + 10} {y - 3}v6M{x + 32} {y - 3}v6" stroke="{ASH}" stroke-width="2.4" stroke-linecap="round"/>')


def chip(x, y, label):
    pins = "".join(f'<path d="M{x + 10 + i * 12} {y - 6}v6M{x + 10 + i * 12} {y + 50}v6" stroke="{ASHLT}" stroke-width="2.4"/>' for i in range(4))
    return (pins + f'<rect x="{x}" y="{y}" width="56" height="50" rx="4" fill="#26262b" stroke="{ASH}" stroke-width="2"/>'
            + text(x + 28, y + 30, label, 13, BONE)
            + f'<path d="M{x + 22} {y + 50}l6 8l6 -8l-4 16h-4Z" fill="{RED}"/>')


def bars(x, y, vals, labels, h=60):
    top = max(vals)
    out = []
    for i, (v, l) in enumerate(zip(vals, labels)):
        bh = h * v / top
        out.append(f'<rect x="{x + i * 34}" y="{y - bh}" width="24" height="{bh}" fill="{(BONE2, RED)[i % 2]}"/>'
                   + text(x + i * 34 + 12, y - bh - 5, v, 10, BONE) + text(x + i * 34 + 12, y + 12, l, 7, ASHLT))
    return "".join(out)


def memo(x, y, rot):
    return (f'<g transform="rotate({rot} {x + 20} {y + 14})"><rect x="{x}" y="{y}" width="40" height="28" fill="{BONE}"/>'
            + text(x + 20, y + 18, "STOP", 9, RED, extra='font-weight="700"') + "</g>")


def railing(y):
    posts = "".join(f'<rect x="{x}" y="{y}" width="5" height="{150 - y}" fill="{ASH}"/>' for x in range(20, 320, 60))
    return f'<rect x="0" y="{y - 6}" width="320" height="7" fill="{ASH}"/>{posts}'


def moon(x, y):
    return f'<circle cx="{x}" cy="{y}" r="12" fill="{BONE}"/><circle cx="{x + 6}" cy="{y - 4}" r="11" fill="{INK2}"/>'


# ---------- scenes ----------

PROJECTS = {
    "python-that-ate-37-gigabytes": ("A round python with a very full belly next to a fainted laptop",
        ram(32, 120, 44) + ram(30, 96, 44, "") + snake(150, 150, 1.25, full=True) + laptop(232, 102)
        + text(150, 26, "37.5 GB / 36 GB", 11, RED)),
    "cake-pops-vs-demons": ("A cake pop bravely facing a small worried demon",
        cake_pop(120, 112, 1.5) + demon(220, 150, 1.6) + text(170, 30, "ACT II", 10, ASHLT)),
    "escape-hatch": ("A phone ringing with an emergency next to an exit door",
        phone(92, 62, "SOS") + door(196, 72) + text(160, 30, "41 MIN SAVED", 10, ASHLT)),
    "cassandra": ("Two stacks of tickets, one a little taller, stamped in review",
        "".join(ticket(70 + (i % 2) * 3, 116 - i * 7, (-4, 3)[i % 2]) for i in range(7)) + "".join(ticket(190 + (i % 2) * 3, 116 - i * 7, (3, -4)[i % 2]) for i in range(8))
        + ticket(192, 60, -6, "IN REVIEW") + text(92, 164, "CLOSED 20", 9, ASHLT) + text(212, 164, "OPENED 21", 9, ASHLT)),
    "corvid-exchange": ("A crow on a fence with a peanut and a bottle cap, chart going up",
        railing(112) + crow(98, 106, 1.05, holding=peanut(30, -36, 10, .8)) + cap(150, 100) + peanut(170, 102, -20)
        + chart_up(206, 36, 76, 50) + text(244, 108, "PEANUT +12%", 9, MANILA)),
    "rubber-duck-as-a-service": ("A rubber duck with a headset sitting under a cloud",
        cloud(160, 44, 1.2, "#26262b") + text(160, 50, "99.9%", 11, BONE2) + duck(160, 140, 2)),
    "leftoverchain": ("An open fridge where yogurt cups are joined by a chain",
        fridge(60, 46) + yogurt(140, 108) + yogurt(186, 108, MANILA) + yogurt(232, 108) + chain(160, 118, 186) + chain(206, 118, 232)
        + text(196, 52, "BLOCK #1204", 10, ASHLT)),
    "itdepends-7b": ("A chip with a red tie saying it depends",
        chip(90, 76, "7B") + bubble(160, 46, 112, "it depends") + text(216, 116, "$480/hr", 11, MANILA)),
    "procrastinator-pro": ("A calendar being gently pushed to the right by an arrow",
        calendar(70, 70, "FRI") + f'<path d="M126 92H210" stroke="{RED}" stroke-width="4" stroke-dasharray="8 6"/><path d="M208 82l14 10l-14 10Z" fill="{RED}"/>'
        + calendar(232, 70, "NEXT") + text(170, 136, "we'll circle back", 10, ASHLT)),
    "haunted-home-assistant": ("A dark house at night with a friendly ghost and a steaming kettle",
        moon(270, 34) + text(60, 34, "3:00 AM", 12, RED) + house(110, 100, lit=False) + ghost(232, 92, 1.3) + kettle(62, 150)),
    "404-museum": ("A gallery wall of empty frames that all say 404",
        frame(44, 46, 70, 54, text(79, 79, "404", 14, ASHLT)) + frame(126, 36, 68, 74, text(160, 78, "404", 14, ASHLT))
        + frame(206, 46, 70, 54, text(241, 79, "404", 14, ASHLT))
        + f'<path d="M60 134q50 18 100 0q50 18 100 0" fill="none" stroke="{RED}" stroke-width="3"/>'
        + "".join(f'<rect x="{x - 2}" y="118" width="4" height="32" fill="{MANILA}"/>' for x in (60, 160, 260))),
}

NEWS = {
    "python-process-eats-37-gb": ("A full python with a napkin, RAM sticks on a plate",
        f'<ellipse cx="240" cy="140" rx="46" ry="8" fill="{BONE2}"/>' + ram(212, 120, 32) + ram(232, 112, 32)
        + snake(130, 150, 1.3, full=True) + text(130, 28, "STILL HUNGRY", 11, RED)),
    "two-workers-miss-stop-memo": ("Two cheerful servers keep working while a stop memo floats away",
        server(84, 96) + server(140, 96) + memo(220, 40, 16) + text(130, 80, "working...", 9, ASHLT)
        + f'<path d="M206 66q-10 10 -20 6" fill="none" stroke="{ASH}" stroke-width="1.4" stroke-dasharray="3 3"/>'),
    "ai-assistant-closes-20-opens-21": ("A bar chart, closed 20, opened 21",
        bars(118, 134, [20, 21], ["CLOSED", "OPENED"], 80) + text(250, 96, "GROWTH", 11, MANILA) + f'<path d="M226 72l26 -26" stroke="{MANILA}" stroke-width="3" stroke-linecap="round"/>'),
    "peanut-index-up-12": ("The Crow anchoring at a news desk with a peanut chart behind",
        chart_up(170, 36, 96, 48, MANILA) + text(220, 104, "PEANUT +12%", 9, MANILA) + crow(96, 118, 1.1) + desk(40, 116, 120)
        + peanut(132, 112, -10, .9)),
    "weather-merge-conflicts": ("The Cat presenting a sunny forecast while it rains",
        f'<rect x="150" y="26" width="140" height="92" fill="#1a1a1e" stroke="{ASH}" stroke-width="1.5"/>' + sun(220, 62, 14)
        + text(220, 108, "FRI: SUNNY", 9, MANILA) + cloud(96, 32, .9) + rain(72, 46, 6) + cat(96, 150, 1.35)),
    "opossum-plays-dead-live": ("The Opossum lying still on its back in front of a live camera",
        camera(40, 80) + live_tag(38, 52) + opossum(196, 148, 1.6, dead=True)
        + f'<path d="M118 146l14 -6" stroke="{ASH}" stroke-width="5" stroke-linecap="round"/><circle cx="136" cy="138" r="6" fill="{ASH}"/>'),
    "crows-leave-shiny-things-back": ("Crows on a railing, with a key, a screw and a button left behind",
        railing(100) + crow(70, 94, .9) + crow(150, 94, .9, flip=True) + crow(220, 94, .9)
        + key(104, 136, -8) + f'<circle cx="190" cy="138" r="6" fill="{BONE2}"/><circle cx="188" cy="137" r="1" fill="{INK}"/><circle cx="192" cy="139" r="1" fill="{INK}"/>'
        + f'<path d="M250 140l14 -6" stroke="{ASHLT}" stroke-width="3" stroke-linecap="round"/>'),
    "smart-home-lights-off-3am": ("A dark house at 3 AM with one kettle still on",
        moon(260, 32) + house(70, 100, lit=False) + kettle(232, 150) + text(116, 40, "3:00 AM", 12, RED)),
    "startup-pivots-to-it-depends": ("A money bag saying it depends",
        money_bag(120, 146, "$40M") + bubble(150, 42, 112, "it depends")),
    "error-page-wins-design-award": ("A trophy next to an empty frame that says 404",
        frame(70, 40, 96, 74, text(118, 84, "404", 18, ASHLT)) + trophy(232, 146) + text(232, 40, "?", 22, RED)),
}


def placeholder(kind):
    if kind == "news":
        cast = crow(110, 146, 1) + cat(170, 146, 1) + opossum(244, 146, 1)
        return svg("Bad News", cast + text(160, 34, "BAD NEWS", 14, BONE))
    return svg("A Bad Omen project", crow(160, 146, 1.2) + text(160, 34, "ART PENDING", 11, ASHLT))


def main():
    for kind, scenes in (("projects", PROJECTS), ("news", NEWS)):
        (PUBLIC / kind).mkdir(parents=True, exist_ok=True)
        (PUBLIC / kind / "placeholder.svg").write_text(placeholder(kind), encoding="ascii")
        for slug, (label, body) in scenes.items():
            out = PUBLIC / kind / slug / "art.svg"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(svg(label, body), encoding="ascii")
    print(f"wrote {len(PROJECTS) + len(NEWS) + 2} svgs")


if __name__ == "__main__":
    main()
