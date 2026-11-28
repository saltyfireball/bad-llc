"""Shots for the v3 trailer (BAD-957), after DIRECTION-v3.md. Registers into shots.SHOTS.

Character-sheet shots (v3s_*) are single frames: front 3/4, neutral stage.
"""

import math

import bpy

import common as C
import v3_chars as V
from common import COOL, WARM, Cam, area, mat, point, prim
from shots import SHOTS, shot

FIRE = (1.0, 0.27, 0.06)
PURPLE = (0.55, 0.15, 1.0)


def _stage(preview, expo=-0.2, rough=0.45):
    C.look((1, 1), preview, haze=0.0, world=(0.012, 0.012, 0.016), glare=0.25, exposure=expo)
    C.floor(40, (0.05, 0.05, 0.058), rough)
    prim("plane", "Back", (0, 3.5, 4), (45, 1, 12), mat("BackWall", (0.03, 0.03, 0.04), 0.9), rot=(math.pi / 2, 0, 0), smooth=False)


def _hero_sheet(who, preview, yaw=-0.5, scale=1.0):
    _stage(preview)
    p = V.make_hero(who, (0, 0, 0), yaw, scale, seed=2)
    area("Key", (-2.2, -3.2, 2.4), (0, 0, 0.6), 260, WARM, 2.0)
    area("Rim", (3.0, 2.2, 2.5), (0, 0, 0.6), 380, (0.6, 0.7, 1.0), 1.5, 2.5)
    area("Fill", (2.6, -3.5, 1.2), (0, 0, 0.6), 110, (1.0, 0.85, 0.8), 3.0)
    cam = Cam(lens=50, fstop=6.0)
    cam.move([(1, (1.3, -3.7, 0.85), (0.0, 0, 0.6))])
    return (1, 1)


@shot("v3s_sprinkles")
def s_sprinkles(sc, preview):
    return _hero_sheet("sprinkles", preview)


@shot("v3s_velvet")
def s_velvet(sc, preview):
    return _hero_sheet("velvet", preview)


@shot("v3s_funfetti")
def s_funfetti(sc, preview):
    return _hero_sheet("funfetti", preview)


@shot("v3s_band")
def s_band(sc, preview):
    _stage(preview, -0.1, 0.9)
    V.make_band((0, 0, 0), 0.0, 1.0)
    area("Key", (-2.5, -3.5, 2.0), (0, 0.5, 0.6), 420, (1.0, 0.85, 0.7), 2.5)
    area("PurpleRimL", (-4.0, 3.5, 2.0), (0, 0.6, 0.5), 260, PURPLE, 1.5, 3.0)
    area("PurpleRimR", (4.0, 3.5, 2.0), (0, 0.6, 0.5), 260, PURPLE, 1.5, 3.0)
    cam = Cam(lens=30, fstop=6.0)
    cam.move([(1, (0.0, -4.4, 0.55), (0.0, 0.5, 0.55))])
    return (1, 1)


@shot("v3s_bundt")
def s_bundt(sc, preview):
    C.look((1, 1), preview, haze=0.004, world=(0.002, 0.001, 0.001), glare=0.6, exposure=-1.9, aniso=0.5)
    C.floor(40, (0.02, 0.016, 0.016), 0.7)
    V.make_oven((0, 0.4, 0))
    V.make_bundt("Bundt", (0, 0.4, 0.95), 1.0, tilt=1.15)
    V.smoke_bank("OSmoke", (0, 0.6, 1.9), (1.4, 0.6, 0.5), color=(1.0, 0.3, 0.05), emit=0.9, density=0.25)
    cam = Cam(lens=38, fstop=5.0)
    cam.move([(1, (0.3, -4.3, 1.5), (0.0, 0.4, 1.5))])
    return (1, 1)


def _close(who, preview, yaw=-0.45):
    _stage(preview)
    p = V.make_hero(who, (0, 0, 0), yaw, 1.0, seed=2)
    area("Key", (-1.6, -2.4, 1.8), (0, 0, 0.66), 150, WARM, 1.5)
    area("Rim", (2.4, 1.6, 1.8), (0, 0, 0.66), 250, (0.6, 0.7, 1.0), 1.0, 2.0)
    cam = Cam(lens=85, fstop=4.0)
    cam.move([(1, (0.95, -2.5, 0.78), (0.0, 0, 0.66))])
    return (1, 1)


for _w in ("sprinkles", "velvet", "funfetti"):
    SHOTS["v3c_" + _w] = (lambda w: (lambda sc, preview: _close(w, preview)))(_w)


# =====================================================================================================
# the trailer shots (BAD-957), after DIRECTION-v3.md
# =====================================================================================================

import random

from mathutils import Vector

import fire as FX
import shots30 as S30
import v3_timeline as T
from chars import blink, eyes_state, hop, idle, shed, squash, talk
from common import aim, ash, empty, flicker, lin, spot
from shots import secs

COLDMOON = (0.35, 0.5, 1.0)


def look(a, b, preview, **kw):
    return S30.look(a, b, preview, **kw)


def hero(who, x, y=0.0, yaw=0.0, a=1, b=2, seed=1, breathe=False):
    p = V.make_hero(who, (x, y, 0), yaw, 1.0, seed)
    eyes_state(p, 1, 1.0)
    if breathe:
        idle(p, a, b, 0.0)
    V.hover(p, a, b, seed=seed)
    return p


def lens_key(cam, keys):
    for f, v in keys:
        cam.ob.data.lens = v
        cam.ob.data.keyframe_insert("lens", frame=f)


def talk_lines(shot_name, who):
    for lid, off in T.lines(shot_name):
        if lid in who:
            f0 = secs(off)
            talk(who[lid], f0, f0 + secs(T.line_dur(lid)), seed=hash(lid) % 50)


def candle(p, a, b, seed=1):
    if getattr(p, "flame_light", None):
        flicker(p.flame_light, a, b, 14, 0.35, 2, seed=seed)


# ------------------------------------------------------------ 2. the reveal

@shot("v3_reveal")
def v3_reveal(sc, preview):
    """0:03 Sprinkles, rigid, backlit by an apocalyptic skyline and rising embers; the camera dollies in slowly
    (lens pulls wider as it comes, so the city behind her swells)."""
    a, b = 1, T.frames("reveal")
    look(a, b, preview, haze=0.008, world=(0.004, 0.0015, 0.0015), glare=0.7, exposure=-0.8)
    C.sky((1.0, 0.16, 0.03), (0.003, 0.002, 0.003), 0.8, 0.5)
    C.floor(300, (0.006, 0.005, 0.005), 0.92)
    C.backdrop(150, width=800, height=170, strength=1.8, falloff=0.3)
    C.skyline(3, 70, 45, 220, 60, 12, flick=(a, b), hmax=30)
    p = hero("sprinkles", 0.0, 0.0, 0.0, a, b, 2, breathe=True)
    blink(p, secs(3.0))
    area("Horizon", (-4, 18, 3.0), (0, 0, 0.7), 420, FIRE, 16, 5)
    area("RimL", (-3.5, 3.0, 1.8), (0, 0, 0.7), 420, (1.0, 0.3, 0.07), 1.5, 3.0)
    area("RimR", (3.5, 3.5, 2.0), (0, 0, 0.7), 360, (1.0, 0.18, 0.04), 1.5, 3.0)
    area("Face", (-1.2, -3.5, 1.0), (0, 0, 0.7), 140, (1.0, 0.6, 0.35), 1.0)
    ash(a, b, n=300, box=(-9, 9, -3, 8, 0.0, 4.5), seed=2, drift=(-7.0, 0.5, 0.6), size=0.03, glow=3.0, step=3)
    cam = Cam(lens=50, fstop=2.8)
    cam.move([(a, (0.9, -4.4, 0.95), (0.35, 0, 0.78)), (b, (0.35, -2.0, 0.82), (0.25, 0, 0.74))])
    lens_key(cam, [(a, 50), (b, 34)])
    return (a, b)


# ------------------------------------------------------------ 3. the pep talk

def window_blue(x=-9.0, y=0.5, strength=2.4):
    win = C.backdrop(9.2, width=14.0, height=6.0, horizon=(0.22, 0.38, 1.0), strength=strength, falloff=0.8)
    win.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    win.location = (x, y, 3.0)
    r = random.Random(4)
    dark = mat("Tower", (0.004, 0.004, 0.005), 0.5)
    for i in range(18):
        w, h = r.uniform(0.6, 1.6), r.uniform(1.0, 4.5)
        prim("cube", "Tower", (x + 0.1, y - 6.5 + i * 0.75, 0.2 + h / 2), (0.06, w / 2, h / 2), dark, smooth=False)


@shot("v3_pep")
def v3_pep(sc, preview):
    """0:08 Dead silence. The trio on a moonlit counter, motionless, facing an off-screen horde. Wide from a low
    angle, then quick static cuts on each speaker."""
    a, b = 1, T.frames("pep")
    look(a, b, preview, haze=0.012, world=(0.0015, 0.001, 0.004), exposure=-0.5)
    S30.kitchen(a, b, wx=-5.0, window=False)
    window_blue()
    yaw = math.pi / 2
    sp = hero("sprinkles", -1.0, 0.0, yaw, a, b, 2, breathe=True)
    ve = hero("velvet", -1.0, -1.35, yaw, a, b, 3, breathe=True)
    fu = hero("funfetti", -1.0, 1.35, yaw, a, b, 4, breathe=True)
    candle(fu, a, b)
    blink(sp, secs(1.4)); blink(fu, secs(3.2)); blink(ve, secs(4.8))
    talk_lines("pep", {"s01": sp, "v01": ve, "s02": sp})
    S30.pastries(420, 3.4, 14.0, -3.5, 8.5, -math.pi / 2, seed=5, scale=1.2)
    for i, (x, y, sx, sz) in enumerate(((8, 5.5, 7, 1.0), (7, 8.5, 5, 1.6), (11, 3.0, 5, 1.2))):
        V.smoke_bank("PSmoke%d" % i, (x, y, sz * 0.9), (sx, 3.0, sz), emit=0.6, density=0.5)
    S30.purple_back(a, b, (14, 9.5, 3.6), (6, 3, 0.6), 3000)
    area("Moon", (-8, 0.0, 3.0), (-1, 0, 0.7), 1400, COLDMOON, 5, 4)
    area("MoonFront", (2.6, -2.4, 1.8), (-1, 0, 0.7), 160, (0.6, 0.72, 1.0), 2.0)
    ash(a, b, n=80, box=(-8, 12, -4, 9, 0.1, 4), seed=4, drift=(0.8, 0.2, 0.5), size=0.02, glow=1.5, step=4)
    cam = Cam(lens=30, fstop=4.0)
    c = [secs(x) for x in T.PEP_CUTS]
    cam.shots([
        (a, c[0], (-3.4, -3.0, 0.22), (-1.0, 0.0, 0.75), (-3.3, -2.9, 0.25), (-1.0, 0.0, 0.75)),            # wide, low, looking up
        (c[0] + 1, c[1], (1.15, -0.95, 0.78), (-1.0, 0.0, 0.62), (1.1, -0.9, 0.78), (-1.0, 0.0, 0.62)),     # Sprinkles
        (c[1] + 1, c[2], (-3.4, -3.0, 0.22), (-1.0, 0.0, 0.75), (-3.35, -2.95, 0.23), (-1.0, 0.0, 0.75)),    # wide, the silent beat
        (c[2] + 1, c[3], (1.15, -2.3, 0.78), (-1.0, -1.35, 0.62), (1.1, -2.25, 0.78), (-1.0, -1.35, 0.62)),  # Velvet
        (c[3] + 1, c[4], (1.15, 2.3, 0.8), (-1.0, 1.35, 0.62), (1.1, 2.25, 0.8), (-1.0, 1.35, 0.62)),        # Funfetti, the reaction
        (c[4] + 1, b, (1.15, -0.95, 0.78), (-1.0, 0.0, 0.62), (1.05, -0.85, 0.78), (-1.0, 0.0, 0.62)),       # Sprinkles
    ])
    return (a, b)


# ------------------------------------------------------------ 4. the action montage

def _mont(a, b, preview, wx=-1.0):
    S30._mont(a, b, preview, wx=wx)


@shot("v3_hop")
def v3_hop(sc, preview):
    """4A: the three hop stiffly and fast across a counter, sticks bouncing; the camera tracks them, handheld."""
    a, b = 1, T.frames("m_hop")
    _mont(a, b, preview, wx=-1.0)
    ps = []
    for who, x, y, sd in (("velvet", -1.2, 0.45, 3), ("sprinkles", -0.7, 0.0, 2), ("funfetti", -0.2, 0.5, 4)):
        p = hero(who, x, y, 0.0, a, b, sd)
        hop(p, a, [(x + 0.75 * k, y) for k in range(1, 6)], air=4, rest=0, height=0.2, lean=0.0)
        ps.append(p)
    candle(ps[2], a, b)
    S30.mont_lights()
    cam = Cam(lens=38, fstop=3.2)
    cam.move([(a, (-1.0, -3.0, 0.4), (0.2, 0, 0.6)), (b, (2.4, -3.0, 0.42), (3.2, 0, 0.6))])
    FX.shake(cam, a, b, 0.05, freq=1.8, seed=3)
    return (a, b)


@shot("v3_slice")
def v3_slice(sc, preview):
    """4B: low-angle, Velvet spins and her two katanas slice an incoming storm of burnt croutons clean in half."""
    a, b = 1, T.frames("m_slice")
    _mont(a, b, preview, wx=-1.0)
    p = hero("velvet", 0.0, 0.0, 0.0, a, b, 3)
    for f, z in ((a, 0.0), (b, 4 * math.pi)):
        p.root.rotation_euler[2] = z
        p.root.keyframe_insert("rotation_euler", index=2, frame=f)
    lin(p.root)
    crust = mat("Crouton", (0.12, 0.055, 0.02), 0.7, bump=0.8, bump_scale=60)
    inner = mat("CroutonIn", (0.55, 0.38, 0.18), 0.7)
    r = random.Random(12)
    for i in range(16):
        th = r.uniform(0, 2 * math.pi)
        hit = a + 3 + int(i * 1.7)
        s = r.uniform(0.045, 0.07)
        p0 = Vector((math.cos(th) * 2.0, math.sin(th) * 2.0, r.uniform(0.35, 0.8)))
        p1 = Vector((math.cos(th) * 0.62, math.sin(th) * 0.62, p0.z - 0.1))
        whole = prim("cube", "Crou%d" % i, p0, (0.001,) * 3, crust, rot=(r.random(), r.random(), r.random()), smooth=False)
        for f, loc, sc_ in ((a, p0, 0.001), (max(a, hit - 7), p0, s), (hit, p1, s), (hit + 1, p1, 0.001)):
            whole.location = loc
            whole.scale = (sc_,) * 3
            whole.keyframe_insert("location", frame=f)
            whole.keyframe_insert("scale", frame=f)
        lin(whole)
        t = Vector((-math.sin(th), math.cos(th), 0))
        for sgn in (-1, 1):
            half = prim("cube", "CrouH%d_%d" % (i, sgn), p1, (0.001,) * 3, inner, rot=(r.random(), r.random(), r.random()), smooth=False)
            for k in range(0, 9, 2):
                tt_ = k / FPS_
                pos = p1 + t * sgn * 0.9 * tt_ + Vector((0, 0, 1.3 * tt_ - 4.9 * tt_ * tt_)) + Vector((math.cos(th), math.sin(th), 0)) * (-0.2 * tt_)
                half.location = pos
                half.scale = (s * 0.75, s * 0.75, s * 0.4) if k else (0.001,) * 3
                half.keyframe_insert("location", frame=hit + 1 + k)
                half.keyframe_insert("scale", frame=hit + 1 + k)
            half.scale = (0.001,) * 3
            half.keyframe_insert("scale", frame=hit + 10)
            lin(half)
    S30.mont_lights()
    cam = Cam(lens=28, fstop=3.2)
    cam.move([(a, (0.5, -1.9, 0.1), (0.0, 0, 0.78)), (b, (-0.5, -1.7, 0.28), (0.0, 0, 0.7))])
    FX.shake(cam, a, b, 0.06, freq=1.6, seed=5)
    return (a, b)


FPS_ = 24.0


@shot("v3_hammer")
def v3_hammer(sc, preview):
    """4C: slow motion. Funfetti slams her giant steel war hammer into a pastry; crumbs fly toward the lens."""
    a, b = 1, T.frames("m_hammer")
    _mont(a, b, preview, wx=-1.0)
    p = hero("funfetti", -0.55, 0.0, 0.0, a, b, 4)
    candle(p, a, b)
    w = p.weapons[0]
    base = tuple(w.location)
    hit = secs(0.85)
    keys = [(a, base, -0.2), (secs(0.45), (-0.45, -0.12, -0.12), -1.35), (hit - 2, (-0.3, -0.12, -0.3), 0.6), (hit, (-0.12, -0.1, -0.52), 1.5), (b, (-0.12, -0.1, -0.52), 1.5)]
    w.animation_data_clear()
    for f, loc, ry in keys:
        w.location = loc
        w.rotation_euler = (0, ry, 0)
        w.keyframe_insert("location", frame=f)
        w.keyframe_insert("rotation_euler", frame=f)
    cr = V.make_croissant("Enemy", (0.3, 0.0, 0.0), yaw=0.0, scale=0.8, seed=2)
    for f, s_ in ((a, (0.8, 0.8, 0.8)), (hit - 1, (0.8, 0.8, 0.8)), (hit + 1, (1.4, 1.0, 0.1)), (hit + 6, (1.4, 1.0, 0.1)), (hit + 7, (0.001, 0.001, 0.001))):
        cr.scale = s_
        cr.keyframe_insert("scale", frame=f)
    crumb = mat("Crumbs", (0.12, 0.06, 0.025), 0.8)
    r = random.Random(9)
    for i in range(70):
        sz = r.uniform(0.012, 0.045)
        o = prim("sphere", "Crumb%d" % i, (0.55, 0.0, 0.1), (0.001,) * 3, crumb, seg=6)
        v = Vector((r.uniform(-0.8, 1.2), r.uniform(-2.2, -0.5), r.uniform(0.4, 1.6)))
        for k in range(0, 16, 2):
            t = k / 24.0 * 1.0
            pos = Vector((0.55, 0.0, 0.15)) + v * t + Vector((0, 0, -3.0 * t * t))
            pos.z = max(pos.z, sz)
            o.location = pos
            o.scale = (sz,) * 3 if k else (0.001,) * 3
            for prop in ("location", "scale"):
                o.keyframe_insert(prop, frame=hit + 1 + k * 2)
        lin(o)
    L = point("Smash", (0.3, -1.0, 0.6), 0.0, (1.0, 0.6, 0.3), radius=0.2, shadow=False)
    for f, e in ((a, 0), (hit, 0), (hit + 1, 250), (hit + 9, 0)):
        L.data.energy = e
        L.data.keyframe_insert("energy", frame=f)
    S30.mont_lights()
    cam = Cam(lens=34, fstop=3.0)
    cam.move([(a, (0.3, -2.9, 0.4), (-0.1, 0, 0.55)), (b, (0.25, -2.0, 0.34), (0.2, 0, 0.45))])
    FX.shake(cam, hit, hit + 12, 0.08, seed=4)
    return (a, b)


@shot("v3_band")
def v3_band(sc, preview):
    """4D: a Dutch-angle push-in on the Sourdough Boys in a V, neon purple smoke, harsh rim light. (The roll is in the edit.)"""
    a, b = 1, T.frames("m_band")
    look(a, b, preview, haze=0.014, world=(0.002, 0.0008, 0.004), exposure=-0.5)
    S30.kitchen(a, b, wx=-3.0, window=False)
    V.make_band((0, 0.2, 0.0), 0.0, 1.3, seed=3)
    for i, (x, y, sx, sz) in enumerate(((-3, 3.5, 6, 1.0), (3, 4, 6, 1.4), (0, 1.0, 9, 0.35), (0, 6.5, 12, 2.0))):
        V.smoke_bank("BSmoke%d" % i, (x, y, sz * 0.8), (sx, 2.6, sz), emit=0.6, density=0.6)
    for i, x in enumerate((-4.0, 0.0, 4.0)):
        spot("Neon%d" % i, (x, 6.0, 3.2), (x * 0.3, 0.5, 0.6), 4200, PURPLE if i != 1 else (1.0, 0.2, 0.6), 34, 0.5, 0.2)
    area("Top", (0, -1.5, 3.2), (0, 0.5, 0.8), 140, (0.6, 0.4, 1.0), 2)
    area("Key", (-2.0, -3.5, 1.8), (0, 0.5, 0.7), 260, (0.8, 0.6, 1.0), 2)
    cam = Cam(lens=40, fstop=3.0)
    cam.move([(a, (0.3, -6.4, 0.55), (0, 0.6, 0.8)), (b, (0.1, -4.3, 0.5), (0, 0.6, 0.85))])
    return (a, b)


# ------------------------------------------------------------ 5. the climax

@shot("v3_climax")
def v3_climax(sc, preview):
    """0:21 from behind the trio, tilting up at the glowing oven door; the trio leaps toward the flames, weapons raised;
    the Burnt Bundt looms inside."""
    a, b = 1, T.frames("climax")
    look(a, b, preview, haze=0.012, world=(0.002, 0.001, 0.002), glare=0.9, exposure=-1.2)
    S30.kitchen(a, b, wx=-9.0, window=False, splash=False, props=False)
    steel = mat("OvenSteel", (0.02, 0.02, 0.024), 0.3, metal=0.9)
    inner = mat("OvenInner", (0.5, 0.12, 0.03), 0.6, emit=(1.0, 0.25, 0.04), estr=0.7)
    oy = 8.0
    for nm, loc, sz in (("OL", (-4.6, oy, 3.0), (1.6, 1.5, 3.2)), ("OR", (4.6, oy, 3.0), (1.6, 1.5, 3.2)),
                        ("OT", (0, oy, 6.0), (6.2, 1.5, 0.9)), ("OB", (0, oy, 0.4), (6.2, 1.5, 0.4))):
        prim("cube", nm, loc, sz, steel, smooth=False)
    prim("plane", "Back", (0, oy + 6.5, 3.2), (3.0, 3.0, 1), inner, rot=(math.pi / 2, 0, 0), smooth=False)
    prim("cube", "SideL", (-3.0, oy + 3.0, 3.0), (0.1, 3.5, 3.0), inner, smooth=False)
    prim("cube", "SideR", (3.0, oy + 3.0, 3.0), (0.1, 3.5, 3.0), inner, smooth=False)
    prim("cube", "Roof", (0, oy + 3.0, 6.0), (3.0, 3.5, 0.1), inner, smooth=False)
    prim("cube", "Hearth", (0, oy + 3.0, 0.9), (3.0, 3.5, 0.1), inner, smooth=False)
    prim("cube", "Door", (0, oy - 3.2, 0.3), (3.2, 3.0, 0.15), steel, rot=(0.08, 0, 0), smooth=False)
    coil = mat("Coil", (1.0, 0.2, 0.03), 0.5, emit=(1.0, 0.18, 0.02), estr=7.0)
    for i in range(6):
        prim("cyl", "Coil", (0, oy + 1.0 + i * 1.0, 1.1), (0.04, 0.04, 2.8), coil, seg=8, rot=(0, math.pi / 2, 0))
        prim("cyl", "CoilT", (0, oy + 1.0 + i * 1.0, 5.6), (0.04, 0.04, 2.8), coil, seg=8, rot=(0, math.pi / 2, 0))
    bd = V.make_bundt("Bundt", (0, oy + 3.4, 1.0), 3.6, tilt=1.2)
    for f, z in ((a, 0.7), (b, 1.3)):
        bd.location.z = z
        bd.keyframe_insert("location", frame=f)
    V.smoke_bank("OvenHaze", (0, oy + 2.0, 3.0), (3.0, 4.0, 2.8), color=(1.0, 0.3, 0.06), emit=0.9, density=0.5, scale=1.0)
    FX.flame((-1.5, oy + 1.5, 1.0), 2.5, 1.4, seed=11, lamp_energy=500, name="OvenF")
    FX.flame((1.6, oy + 1.8, 1.0), 2.2, 1.2, seed=12, lamp_energy=500, name="OvenF")
    L = point("OvenGlow", (0, oy + 0.5, 3.0), 5000, (1.0, 0.3, 0.07), radius=0.8)
    flicker(L, a, b, 5000, 0.2, 3, seed=2)
    area("OvenSpill", (0, oy - 2.0, 3.0), (0, 0, 0.5), 1600, (1.0, 0.3, 0.06), 6.0, 5.0)
    ps = []
    for who, x, sd in (("velvet", -1.2, 3), ("sprinkles", 0.0, 2), ("funfetti", 1.2, 4)):
        p = hero(who, x, 0.0, math.pi, a, b, sd)
        ps.append(p)
        for w in p.weapons:             # weapons raised toward the flames as they leap
            w.animation_data_clear()
            for f, rx in ((a, 0.0), (secs(0.6), -0.2), (b, -0.9)):
                e = list(w.rotation_euler)
                e[0] = rx
                w.rotation_euler = e
                w.keyframe_insert("rotation_euler", index=0, frame=f)
    candle(ps[2], a, b)
    T0, T1 = secs(0.3), b - 2
    for p in ps:
        sx = p.root.location.x
        N = 7
        for k in range(N + 1):
            f = T0 + int(round((T1 - T0 - 2) * k / N))
            t = k / N
            e = t * t * (3 - 2 * t)
            p.root.location = (sx * (1 - 0.2 * e), 5.8 * e, 2.1 * 4 * t * (1 - t) * 0.6 + 0.05)
            p.root.keyframe_insert("location", frame=f)
            p.pivot.rotation_euler[0] = -0.5 * math.sin(math.pi * t)
            p.pivot.keyframe_insert("rotation_euler", frame=f)
    ash(a, b, n=240, box=(-6, 6, 0, 10, 0.2, 6), seed=6, drift=(0, -1.8, 0.7), size=0.025, glow=4.0, step=3)
    cam = Cam(lens=26, fstop=4.0)
    cam.move([(a, (0.0, -3.8, 0.35), (0, 6.5, 1.0)), (b, (0.0, -1.6, 0.55), (0, 7.5, 2.6))])
    FX.shake(cam, a, b, 0.04, seed=8)
    return (a, b)


# ------------------------------------------------------------ 6. the title

def _title(sc, preview):
    S30.T.DUR["title"] = T.DUR["title"]
    return S30.title(sc, preview)


SHOTS["v3_title"] = _title


# ------------------------------------------------------------ 7. the stinger

@shot("v3_stinger")
def v3_stinger(sc, preview):
    """0:27 Soft golden-hour rim light on a quiet counter, dust motes. Funfetti, tearful, close; then the reverse
    on Sprinkles, flat. Cut to black on 'back' (the edit)."""
    a, b = 1, T.frames("stinger")
    look(a, b, preview, haze=0.012, world=(0.004, 0.003, 0.002), exposure=-0.35)
    S30.kitchen(a, b, wx=-1.0, edge_x=5.6, window=False, props=False)
    # a low sun through a window behind them
    win = C.backdrop(9.2, width=9.0, height=5.0, horizon=(1.0, 0.62, 0.25), strength=3.0, falloff=0.7)
    win.location = (-1.0, 9.2, 2.6)
    sp = hero("sprinkles", 0.9, -0.1, -0.4, a, b, 2, breathe=True)
    fu = hero("funfetti", -0.5, 0.0, 0.5, a, b, 4, breathe=True)
    candle(fu, a, b)
    for w_ in fu.weapons + sp.weapons:
        w_.animation_data_clear()
        w_.scale = (0.001,) * 3
    blink(sp, secs(3.1))
    talk_lines("stinger", {"f01": fu, "s03": sp})
    wm = mat("Tear", (0.8, 0.9, 1.0), 0.02, alpha=0.7, spec=1.0, coat=1.0)
    for k, st in enumerate((secs(0.9), secs(1.5))):
        pv = empty("TearPv%d" % k, (0, 0, 0), fu.pivot)
        tr = prim("sphere", "Tear%d" % k, (0, -chars_R * 0.99, 0), (0.014, 0.01, 0.022), wm, pv, seg=12)
        for f, el, az, s in ((a, 0.0, 0.0, 0.0), (st - 1, -2.0, -23, 0.0), (st, -2.0, -23, 1.0), (st + 22, -42.0, -25, 1.0), (st + 24, -44.0, -25, 0.0)):
            pv.rotation_euler = (-math.radians(el), 0, math.radians(az))
            pv.keyframe_insert("rotation_euler", frame=f)
            tr.scale = (0.014 * s + 0.0001, 0.01 * s + 0.0001, 0.022 * s + 0.0001)
            tr.keyframe_insert("scale", frame=f)
        lin(pv)
    area("Golden", (-4, 8, 2.6), (0, 0, 0.7), 1500, (1.0, 0.62, 0.25), 3, 3)
    area("RimR", (4, 7.5, 2.2), (0, 0, 0.7), 900, (1.0, 0.55, 0.2), 3, 2)
    area("FaceFill", (0.2, -3.0, 1.2), (0.2, 0, 0.7), 90, (1.0, 0.72, 0.45), 2.0)
    ash(a, b, n=160, box=(-3, 4, -2, 6, 0.2, 2.6), seed=7, drift=(0.05, 0.02, 0.04), size=0.008, glow=4.0, step=6)
    cam = Cam(lens=70, fstop=4.0)
    s1 = secs(T.STING_CUTS[0])
    cam.shots([
        (a, s1, (-0.9, -2.9, 0.78), (-0.5, 0, 0.7), (-0.85, -2.6, 0.78), (-0.5, 0, 0.7)),
        (s1 + 1, b, (1.2, -2.9, 0.78), (0.9, -0.1, 0.7), (1.15, -2.6, 0.78), (0.9, -0.1, 0.7)),
    ])
    return (a, b)


import chars as _chars  # noqa: E402
chars_R = _chars.R
