"""Shots for the 30 s Cake-Pop Demon Hunters trailer (BAD-931), after BIBLE.md.

Darker than the 2:04 cut: dark kitchen shadows, orange/red city-fire glow on the
heroes, neon purple backlight and smoke on the villains. Heroes stay stiff on
their sticks and stick-hop. Registers into shots.SHOTS; timing in timeline30.py.
"""

import math
import random

import bpy
from mathutils import Vector

import chars
import chars30 as K
import common as C
import fire as FX
import timeline30 as T
from common import COOL, FPS, Cam, area, ash, aim, empty, flicker, lin, mat, point, prim, spot
from chars import blink, eyes_state, hop, idle, squash, talk, shed
from shots import SHOTS, secs, shot

FIRE = (1.0, 0.27, 0.06)
PURPLE = (0.55, 0.15, 1.0)
EXPO = -0.9


def look(a, b, preview, **kw):
    kw.setdefault("exposure", EXPO)
    kw.setdefault("haze", 0.006)
    kw.setdefault("world", (0.002, 0.0015, 0.003))
    kw.setdefault("glare", 0.6)
    kw.setdefault("aniso", 0.55)
    return C.look((a, b), preview, **kw)


def talk_lines(shot_name, who):
    for lid, off in T.lines(shot_name):
        if lid in who:
            f0 = secs(off)
            talk(who[lid], f0, f0 + secs(T.line_dur(lid)), seed=hash(lid) % 50)


def hero(who, x, y=0.0, yaw=0.0, a=1, b=2, seed=1, scale=1.0, sway=0.0, breathe=False):
    p = K.make_hero(who, (x, y, 0), yaw, scale, seed)
    if breathe:
        idle(p, a, b, sway)
    return p


def candle_flicker(p, a, b, seed=1):
    if getattr(p, "flame_light", None):
        flicker(p.flame_light, a, b, 12, 0.35, 2, seed=seed)


# ------------------------------------------------------------ sets

def kitchen(a, b, wx=-6.0, edge_x=24.0, window=True, strength=2.6, splash=True, props=True):
    """A dark kitchen counter at night: glossy granite, a tiled backsplash and one window onto the burning city."""
    r = random.Random(3)
    granite = mat("Granite", (0.014, 0.014, 0.018), 0.62, coat=0.0, bump=0.05, bump_scale=140)
    cx = (edge_x - 24.0) / 2
    prim("cube", "Counter", (cx, 1.5, -0.3), ((edge_x + 24.0) / 2, 7.8, 0.3), granite, smooth=False)
    tile = mat("Tile", (0.02, 0.022, 0.028), 0.2, coat=0.3, bump=0.25, bump_scale=14)
    if splash:
        prim("plane", "Splash", (0, 9.4, 4.0), (30, 5.5, 1), tile, rot=(math.pi / 2, 0, 0), smooth=False)
    if window:
        win = C.backdrop(9.2, width=7.0, height=5.6, horizon=(1.0, 0.2, 0.035), strength=strength * 0.55, falloff=0.75)
        win.location = (wx, 9.2, 2.9)
        dark = mat("Frame", (0.004, 0.004, 0.005), 0.5)
        for x, z, sx, sz in ((wx, 0.1, 3.6, 0.1), (wx, 5.7, 3.6, 0.1), (wx - 3.5, 2.9, 0.1, 2.9), (wx + 3.5, 2.9, 0.1, 2.9),
                             (wx, 2.9, 0.06, 2.8), (wx, 3.2, 3.5, 0.06)):
            prim("cube", "WinBar", (x, 9.1, z), (sx, 0.12, sz), dark, smooth=False)
        for i in range(10):
            w, h = r.uniform(0.4, 1.0), r.uniform(0.8, 3.2)
            prim("cube", "Tower", (wx - 3.2 + i * 0.72, 9.12, 0.2 + h / 2), (w / 2, 0.05, h / 2), dark, smooth=False)
        area("WindowGlow", (wx, 6.5, 2.4), (0, 0, 0.6), 300, FIRE, 5.0, 4.0)
    # kitchen clutter in the dark: a pot, a kettle, a bottle
    if not props:
        return
    pot = mat("Pot", (0.02, 0.02, 0.024), 0.3, metal=0.9)
    prim("cyl", "Pot", (wx + 7.5, 7.4, 0.9), (0.9, 0.9, 0.9), pot, seg=24)
    prim("sphere", "Kettle", (wx + 10.5, 7.8, 0.8), (0.8, 0.8, 0.8), pot, seg=24)
    prim("cyl", "Bottle", (wx + 12.5, 7.2, 1.0), (0.25, 0.25, 1.0), pot, seg=16)


def pastries(n, x0, x1, y0, y1, yaw, seed=5, glow=(0.6, 0.15, 1.0), burnt=True, scale=1.0):
    """A crowd of burnt pastries: cheap shared-material baguettes and croissants with glowing eyes."""
    r = random.Random(seed)
    crust = mat("SwBurnt", (0.045, 0.022, 0.013), 0.7, bump=0.5, bump_scale=40)
    crust2 = mat("SwBurnt2", (0.1, 0.05, 0.02), 0.7, bump=0.5, bump_scale=40)
    eye = mat("SwEye", (0.3, 0.05, 0.5), 0.3, emit=glow, estr=12.0)
    out = []
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        s = scale * r.uniform(0.8, 1.25)
        yw = yaw + r.uniform(-0.35, 0.35)
        root = empty("Sw%d" % i, (x, y, 0), None)
        root.rotation_euler[2] = yw
        root.scale = (s,) * 3
        if r.random() < 0.62:
            prim("sphere", "Sb", (0, 0, 0.55), (0.085, 0.085, 0.55), r.choice((crust, crust2)), root, seg=12)
            ez = 0.86
        else:
            for k in range(5):
                a = math.radians(-60 + k * 30)
                rr = 0.13 * (1 - 0.6 * (abs(a) / 1.05) ** 2) + 0.03
                prim("sphere", "Sc", (0.33 * math.sin(a), 0, 0.22 + 0.4 * (1 - math.cos(a))), (rr * 0.8, rr * 1.1, rr * 1.2), crust2, root, seg=10)
            ez = 0.27
        for sx in (-1, 1):
            prim("sphere", "Se", (sx * 0.035, -0.084, ez), (0.013, 0.006, 0.008), eye, root, seg=6)
        out.append(root)
    return out


def purple_back(a, b, pos=(12, 10, 3.5), tgt=(3, 2, 0.6), energy=2600):
    area("PurpleBack", pos, tgt, energy, PURPLE, 6.0, 4.0)
    area("PurpleLow", (pos[0] * 0.6, pos[1] * 0.4, 0.5), tgt, energy * 0.18, (0.7, 0.2, 1.0), 4.0)


# ------------------------------------------------------------ 2. the reveal

@shot("reveal")
def reveal(sc, preview):
    """0:03 straight: a burning city in silhouette, a slow push in on Sprinkles' dead-serious face.
    Silly: on 'sweet enough to stop it' a single sprinkle drops off her, tink."""
    a, b = 1, T.frames("reveal")
    look(a, b, preview, haze=0.008, world=(0.004, 0.0015, 0.0015), glare=0.7, exposure=-1.0)
    C.sky((1.0, 0.16, 0.03), (0.003, 0.002, 0.003), 0.7, 0.5)
    C.floor(300, (0.006, 0.005, 0.005), 0.92)
    C.backdrop(150, width=800, height=170, strength=1.5, falloff=0.3)
    C.skyline(3, 70, 45, 220, 60, 12, flick=(a, b), hmax=30)
    p = hero("sprinkles", 0.0, 0.0, a=a, b=b, seed=2, breathe=True)
    blink(p, secs(3.9))
    sc.frame_set(a)
    shed(p, sc, [secs(5.2)], per=1, fall_frames=24, seed=3)
    area("Horizon", (-4, 18, 3.0), (0, 0, 0.7), 320, FIRE, 16, 5)
    area("RimL", (-3.5, 3.0, 1.8), (0, 0, 0.7), 300, (1.0, 0.3, 0.07), 1.5, 3.0)
    area("RimR", (3.5, 3.5, 2.0), (0, 0, 0.7), 260, (1.0, 0.18, 0.04), 1.5, 3.0)
    area("Face", (-1.2, -3.5, 1.0), (0, 0, 0.7), 80, (1.0, 0.6, 0.35), 1.0)
    ash(a, b, n=300, box=(-9, 9, -3, 8, 0.0, 4.5), seed=2, drift=(-7.0, 0.5, 0.4), size=0.03, glow=3.0, step=3)
    cam = Cam(lens=40, fstop=2.2)
    cam.move([(a, (1.6, -7.0, 0.8), (0, 0, 1.0)), (b, (0.0, -1.45, 0.72), (0, 0, 0.72))])
    return (a, b)


# ------------------------------------------------------------ 3. the pep talk

def window_wall(x=-9.0, y=0.5, strength=2.2):
    """A tall window onto the burning city on the -X side, for the singles (heroes face +X, camera sees it behind them)."""
    win = C.backdrop(9.2, width=14.0, height=6.0, horizon=(1.0, 0.2, 0.035), strength=strength, falloff=0.8)
    win.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    win.location = (x, y, 3.0)
    r = random.Random(4)
    dark = mat("Tower", (0.004, 0.004, 0.005), 0.5)
    for i in range(18):
        w, h = r.uniform(0.6, 1.6), r.uniform(1.0, 4.5)
        prim("cube", "Tower", (x + 0.1, y - 6.5 + i * 0.75, 0.2 + h / 2), (0.06, w / 2, h / 2), dark, smooth=False)
    return win


@shot("pep")
def pep(sc, preview):
    """0:08 straight: three heroes dead still facing a swarm of burnt pastries; music gone.
    Silly: the swarm's leader tips over on his own."""
    a, b = 1, T.frames("pep")
    look(a, b, preview, haze=0.01, world=(0.0015, 0.001, 0.003), exposure=-0.4)
    kitchen(a, b, wx=-5.0, window=False)
    window_wall()
    yaw = math.pi / 2
    sp = hero("sprinkles", -1.0, 0.0, yaw, a, b, 2, breathe=True)
    ve = hero("velvet", -1.0, -1.35, yaw, a, b, 3, breathe=True)
    fu = hero("funfetti", -1.0, 1.35, yaw, a, b, 4, breathe=True)
    for p in (sp, ve, fu):
        eyes_state(p, a, 1.0)
    candle_flicker(fu, a, b)
    blink(sp, secs(2.9)); blink(fu, secs(4.2)); blink(ve, secs(5.6))
    talk_lines("pep", {"s01": sp, "v01": ve, "s02": sp})
    sw = pastries(1300, 3.2, 15.0, -3.5, 8.5, -math.pi / 2, seed=5, scale=1.2)
    # the leader: a big burnt baguette out front that tips over by itself
    ld = K.make_baguette("Leader", (4.2, -0.2, 0.0), yaw=-math.pi / 2, scale=1.5, burnt=True, glow=(0.7, 0.2, 1.0), seed=1)
    tip = secs(6.22)
    for f, ry in ((a, 0.0), (tip, 0.0), (tip + 5, 0.12), (tip + 16, 0.9), (tip + 20, 1.5), (tip + 22, 1.45), (tip + 24, 1.5)):
        ld.rotation_euler = (0, ry, -math.pi / 2)
        ld.keyframe_insert("rotation_euler", frame=f)
    ld.location = (4.2, -0.2, 0.0)
    for f, z in ((tip + 18, 0.0), (tip + 20, 0.05)):
        ld.location.z = z
        ld.keyframe_insert("location", frame=f)
    for i, (x, y, sx, sz) in enumerate(((8, 5.5, 7, 1.0), (7, 8.5, 5, 1.6), (11, 3.0, 5, 1.2))):
        K.smoke_bank("PSmoke%d" % i, (x, y, sz * 0.9), (sx, 3.0, sz), emit=0.8, density=0.5)
    purple_back(a, b, (14, 9.5, 3.6), (6, 3, 0.6), 3400)
    area("SwarmKey", (8, -6, 5.0), (10, 2, 0.8), 5200, (0.75, 0.4, 1.0), 12, 6)
    area("SwarmRim", (16, 12, 3.0), (10, 2, 0.8), 3000, (1.0, 0.3, 0.1), 10, 3)
    # the heroes: orange fire from the window behind them, a warm key from the camera side
    area("Fire", (-8, 0.0, 2.4), (-1, 0, 0.7), 900, FIRE, 5, 4)
    area("Key", (2.0, -2.0, 1.6), (-1, 0, 0.7), 70, (1.0, 0.6, 0.32), 1.5)
    ash(a, b, n=120, box=(-8, 12, -4, 9, 0.1, 4), seed=4, drift=(0.8, 0.2, 0.5), size=0.02, glow=3.0, step=4)
    cam = Cam(lens=34, fstop=4.0)
    c1, c2, c3, c4 = [secs(x) for x in T.PEP_CUTS]
    cam.shots([
        (a, c1, (-4.6, -3.4, 0.95), (3.0, 0.5, 0.75), (-4.2, -3.2, 0.95), (3.0, 0.5, 0.75)),                  # wide, silent
        (c1 + 1, c2, (1.1, -0.9, 0.78), (-1.0, 0.0, 0.62), (0.9, -0.8, 0.78), (-1.0, 0.0, 0.62)),            # Sprinkles
        (c2 + 1, c3, (1.1, -2.25, 0.78), (-1.0, -1.35, 0.62), (0.9, -2.15, 0.78), (-1.0, -1.35, 0.62)),        # Velvet
        (c3 + 1, c4, (-2.8, 1.6, 0.55), (4.2, -0.2, 0.8), (-2.5, 1.5, 0.55), (4.2, -0.2, 0.8)),               # the beat: the leader
        (c4 + 1, b, (1.1, -0.9, 0.78), (-1.0, 0.0, 0.62), (0.9, -0.8, 0.78), (-1.0, 0.0, 0.62)),              # Sprinkles
    ])
    return (a, b)


# ------------------------------------------------------------ 4. the action montage

def _mont(a, b, preview, wx=-4.0, expo=EXPO, edge=24.0):
    look(a, b, preview, haze=0.009, exposure=-0.5)
    kitchen(a, b, wx=wx, edge_x=edge)


def mont_lights(strong=1.0):
    """Motivated light: the burning window behind (rim), a warm under-cabinet strip over the counter (key), neon purple kick."""
    area("Fire", (-4, 7, 2.5), (0, 0, 0.5), 700 * strong, FIRE, 4, 3)
    area("RimB", (2, 7.5, 1.8), (0, 0, 0.6), 650 * strong, (1.0, 0.25, 0.06), 4, 2)
    area("UnderCab", (-1.5, -1.5, 2.4), (0, 0, 0.5), 160 * strong, (1.0, 0.62, 0.32), 3.0, 0.6)
    area("Kick", (3, -3, 0.5), (0, 0, 0.5), 60 * strong, (0.7, 0.3, 1.0), 2)


@shot("m_hop")
def m_hop(sc, preview):
    """The trio stick-hops in perfect, stiff unison across the counter. Silly: one sprinkle falls off, boing, boing, boing."""
    a, b = 1, T.frames("m_hop")
    _mont(a, b, preview, wx=-1.0)
    ps = []
    for who, x, y, sd in (("velvet", -1.1, 0.5, 3), ("sprinkles", -0.5, 0.0, 2), ("funfetti", 0.1, 0.5, 4)):
        p = hero(who, x, y, 0.0, a, b, sd)
        eyes_state(p, a, 1.0)
        hop(p, a, [(x + 0.8, y), (x + 1.6, y)], air=5, rest=1, height=0.22, lean=0.0)
        ps.append(p)
    candle_flicker(ps[2], a, b)
    sc.frame_set(a)
    shed(ps[1], sc, [secs(0.5)], per=1, fall_frames=16, seed=3)
    mont_lights()
    cam = Cam(lens=42, fstop=3.2)
    cam.move([(a, (-0.6, -3.1, 0.38), (0.0, 0, 0.62)), (b, (0.4, -3.1, 0.4), (0.9, 0, 0.62))])
    return (a, b)


def _fork(x, z, tilt=0.0):
    steel = mat("ForkSteel", (0.55, 0.57, 0.62), 0.18, metal=1.0)
    root = empty("Fork", (x, 0.0, z))
    prim("cube", "Handle", (0, 0, 3.3), (0.12, 0.05, 2.0), steel, root, smooth=False)
    prim("cube", "Neck", (0, 0, 1.2), (0.36, 0.05, 0.12), steel, root, smooth=False)
    for i, tx in enumerate((-0.33, -0.11, 0.11, 0.33)):
        prim("cube", "Tine%d" % i, (tx, 0, 0.5), (0.045, 0.045, 0.7), steel, root, smooth=False)
        prim("cone", "Tip%d" % i, (tx, 0, -0.25), (0.045, 0.045, 0.1), steel, root, seg=6, rot=(math.pi, 0, 0))
    root.rotation_euler[1] = tilt
    return root


@shot("m_fork")
def m_fork(sc, preview):
    """A giant fork stabs down where Sprinkles was; she hops aside, unbothered. Silly: the fork wobbles, boiiing."""
    a, b = 1, T.frames("m_fork")
    _mont(a, b, preview, wx=-1.0)
    p = hero("sprinkles", 0.2, 0.2, 0.0, a, b, 2)
    eyes_state(p, a, 1.0)
    hop(p, secs(0.1), [(-0.5, 0.2)], air=5, rest=1, height=0.3)
    fk = _fork(0.2, 7.0)
    st = secs(0.34)
    for f, z in ((a, 7.0), (secs(0.18), 6.6), (st, 0.0)):
        fk.location.z = z
        fk.keyframe_insert("location", frame=f)
    lin(fk)
    # it sticks: the handle wobbles and settles
    for k in range(10):
        fk.rotation_euler[1] = 0.12 * math.exp(-k * 0.28) * math.cos(k * 1.9)
        fk.keyframe_insert("rotation_euler", frame=st + 1 + k * 2)
    FX.embers(st, Vector((0.2, 0.0, 0.1)), 20, 1.2, seed=3, life=22)
    L = point("Spark", (0.2, -1.0, 0.8), 0.0, (1.0, 0.55, 0.2), radius=0.2, shadow=False)
    for f, e in ((a, 0), (st, 0), (st + 1, 900), (st + 7, 0)):
        L.data.energy = e
        L.data.keyframe_insert("energy", frame=f)
    mont_lights()
    cam = Cam(lens=30, fstop=3.5)
    cam.move([(a, (-0.1, -3.4, 0.7), (0.0, 0.2, 1.0)), (b, (0.0, -3.3, 0.7), (0.0, 0.2, 0.95))])
    FX.shake(cam, st, st + 10, 0.1, seed=2)
    return (a, b)


@shot("m_slice")
def m_slice(sc, preview):
    """Velvet, deadpan, slices a marshmallow with a Pocky katana. Silly: the cut half just stays on, then slides off, squeak."""
    a, b = 1, T.frames("m_slice")
    _mont(a, b, preview, wx=-1.0)
    p = hero("velvet", -1.2, 0.0, 0.0, a, b, 3)
    eyes_state(p, a, 1.0)
    marsh = mat("Marsh", (0.22, 0.2, 0.19), 0.6, sss=0.2, bump=0.15, bump_scale=80)
    cut_z = 0.62
    prim("cyl", "MarshLow", (0.45, 0.0, cut_z / 2), (0.42, 0.42, cut_z / 2), marsh, seg=32)
    top = prim("cyl", "MarshTop", (0.45, 0.0, cut_z + 0.25), (0.42, 0.42, 0.25), marsh, seg=32)
    tf = secs(0.4)
    for f, loc, rz in ((a, (0.45, 0, cut_z + 0.25), 0.0), (tf + 4, (0.45, 0, cut_z + 0.25), 0.0), (tf + 10, (0.55, 0, cut_z + 0.23), 0.04),
                       (tf + 15, (0.8, -0.1, cut_z + 0.05), 0.5), (b, (1.2, -0.2, 0.1), 1.2)):
        top.location = loc
        top.rotation_euler[1] = rz
        top.keyframe_insert("location", frame=f)
        top.keyframe_insert("rotation_euler", frame=f)
    lin(top)
    hop(p, a, [(-0.45, 0.0)], air=5, rest=1, height=0.22)
    kat = p.weapons[1]
    for f, v in ((a, 0.75), (tf - 5, 0.75), (tf, 1.55), (tf + 5, 1.55), (b, 0.75)):
        kat.rotation_euler[1] = v
        kat.keyframe_insert("rotation_euler", frame=f)
    L = point("Glint", (0.0, -0.9, cut_z), 0.0, (1.0, 0.85, 0.7), radius=0.1, shadow=False)
    for f, e in ((tf - 2, 0), (tf, 700), (tf + 5, 0)):
        L.data.energy = e
        L.data.keyframe_insert("energy", frame=f)
    mont_lights()
    cam = Cam(lens=36, fstop=3.0)
    cam.move([(a, (-0.3, -3.3, 0.55), (-0.1, 0, 0.62)), (b, (0.1, -3.0, 0.58), (0.2, 0, 0.62))])
    return (a, b)


@shot("m_hammer")
def m_hammer(sc, preview):
    """Funfetti brings her lollipop hammer down on a burnt croissant. Silly: it goes flat like a cartoon, BONK."""
    a, b = 1, T.frames("m_hammer")
    _mont(a, b, preview, wx=-1.0)
    p = hero("funfetti", -1.1, 0.0, 0.0, a, b, 4)
    eyes_state(p, a, 1.0)
    candle_flicker(p, a, b)
    hop(p, a, [(-0.4, 0.0)], air=5, rest=1, height=0.22)
    hit = secs(0.46)
    w = p.weapons[0]
    for f, v in ((a, -0.4), (hit - 8, -1.1), (hit, 2.2), (hit + 3, 2.15), (b, 1.7)):
        w.rotation_euler[1] = v
        w.keyframe_insert("rotation_euler", frame=f)
    cr = K.make_croissant("Enemy", (0.35, 0.0, 0.0), yaw=0.0, scale=1.0, burnt=True, glow=(0.7, 0.2, 1.0), seed=2)
    for f, s_ in ((a, (1, 1, 1)), (hit - 1, (1, 1, 1)), (hit + 1, (1.7, 1.2, 0.12)), (hit + 9, (1.7, 1.2, 0.12)), (hit + 11, (0.001, 0.001, 0.001))):
        cr.scale = s_
        cr.keyframe_insert("scale", frame=f)
    crumb = mat("Crumbs", (0.07, 0.035, 0.015), 0.8)
    r = random.Random(9)
    for i in range(46):
        sz = r.uniform(0.012, 0.04)
        o = prim("sphere", "Crumb%d" % i, (0.35, 0.0, 0.1), (0.001,) * 3, crumb, seg=6)
        v = Vector((r.uniform(-1.5, 2.5), r.uniform(-1.4, 0.4), r.uniform(1.0, 3.2)))
        for k in range(0, 18, 2):
            t = k / FPS
            pos = Vector((0.35, 0.0, 0.15)) + v * t + Vector((0, 0, -4.9 * t * t))
            pos.z = max(pos.z, sz)
            o.location = pos
            o.scale = (sz,) * 3 if k else (0.001,) * 3
            for prop in ("location", "scale"):
                o.keyframe_insert(prop, frame=hit + 1 + k)
        lin(o)
    L = point("Smash", (0.2, -1.0, 0.7), 0.0, (1.0, 0.6, 0.3), radius=0.2, shadow=False)
    for f, e in ((a, 0), (hit, 0), (hit + 1, 1200), (hit + 7, 0)):
        L.data.energy = e
        L.data.keyframe_insert("energy", frame=f)
    mont_lights()
    cam = Cam(lens=34, fstop=3.0)
    cam.move([(a, (0.5, -3.3, 0.5), (-0.3, 0, 0.65)), (b, (0.35, -3.0, 0.5), (-0.1, 0, 0.65))])
    FX.shake(cam, hit, hit + 10, 0.1, seed=4)
    return (a, b)


@shot("m_band")
def m_band(sc, preview):
    """The Sourdough Boys slide into a silent boy-band pose in purple smoke. Silly: one baguette leans too far and tips over."""
    a, b = 1, T.frames("m_band")
    look(a, b, preview, haze=0.014, world=(0.002, 0.0008, 0.004), exposure=-0.45)
    kitchen(a, b, wx=-3.0, window=False)
    cols = (0.7, 0.2, 1.0)
    crew = (
        ("Bag1", "b", -2.0, 1.4, 0.5, 0.25, 1.0),
        ("Cro1", "c", -1.0, 0.5, 0.3, 0.1, 1.0),
        ("Bag2", "b", 0.0, 0.0, 0.0, 0.0, 1.25),
        ("Cro2", "c", 1.0, 0.5, -0.3, -0.1, 1.0),
        ("Bag3", "b", 2.0, 1.4, -0.5, -0.25, 1.0),
    )
    snap = secs(0.4)
    for nm, kind, x, y, yaw, lean, sc_ in crew:
        mk = K.make_baguette if kind == "b" else K.make_croissant
        o = mk(nm, (x * 3.0, y, 0.0), yaw=0.0, scale=sc_, burnt=(nm in ("Bag3", "Cro2")), glow=cols, seed=hash(nm) % 9)
        for f, lx in ((a, x * 3.0), (snap, x * 0.8), (b, x * 0.8 + 0.03 * x)):
            o.location = (lx, y, 0.0)
            o.keyframe_insert("location", frame=f)
        keys = [(a, 0.0, 0.0), (snap - 3, 0.0, 0.0), (snap, yaw, lean), (secs(0.75), yaw, lean)]
        if nm == "Bag3":      # leans too far into the pose
            keys += [(secs(0.75) + 6, yaw, lean + 0.5), (b, yaw, 1.45)]
        else:
            keys += [(b, yaw * 1.05, lean * 1.1)]
        for f, rz, ry in keys:
            o.rotation_euler = (0, ry, rz)
            o.keyframe_insert("rotation_euler", frame=f)
    for i, (x, y, sx, sz) in enumerate(((-3, 3.5, 6, 1.0), (3, 4, 6, 1.4), (0, 1.0, 9, 0.5), (0, 6.5, 12, 2.0))):
        K.smoke_bank("BSmoke%d" % i, (x, y, sz * 0.8), (sx, 2.6, sz), emit=0.5, density=0.6)
    for i, x in enumerate((-4.0, 0.0, 4.0)):
        spot("Neon%d" % i, (x, 6.0, 3.2), (x * 0.3, 0.5, 0.6), 3500, PURPLE if i != 1 else (1.0, 0.2, 0.6), 34, 0.5, 0.2)
    area("Top", (0, -1.5, 3.2), (0, 0.5, 0.8), 38, (0.6, 0.4, 1.0), 2)
    L = point("Flash", (0, -2.5, 1.5), 0.0, (0.9, 0.5, 1.0), radius=0.4, shadow=False)
    for f, e in ((a, 0), (snap - 1, 0), (snap, 4000), (snap + 3, 0)):
        L.data.energy = e
        L.data.keyframe_insert("energy", frame=f)
    cam = Cam(lens=40, fstop=3.0)
    cam.move([(a, (0.0, -6.0, 0.4), (0, 0.5, 0.95)), (b, (0.0, -4.7, 0.45), (0, 0.5, 1.0))])
    return (a, b)


@shot("m_sword")
def m_sword(sc, preview):
    """Sprinkles' toothpick broadsword cuts a baguette in half. Silly: the top half lands upright and keeps posing."""
    a, b = 1, T.frames("m_sword")
    _mont(a, b, preview, wx=-1.0)
    p = hero("sprinkles", -1.4, 0.0, 0.0, a, b, 2)
    eyes_state(p, a, 1.0)
    hit = secs(0.36)
    hop(p, a, [(-0.55, 0.0)], air=5, rest=1, height=0.22)
    w = p.weapons[0]
    for f, v in ((a, 0.5), (hit - 5, -0.45), (hit, 1.7), (b, 1.3)):
        w.rotation_euler[1] = v
        w.keyframe_insert("rotation_euler", frame=f)
    crust = mat("EBurnt", (0.09, 0.045, 0.026), 0.7, bump=0.5, bump_scale=40)
    cz = 0.58
    prim("sphere", "BagLow", (0.35, 0.0, cz / 2), (0.085, 0.085, cz / 2), crust, seg=20)
    hi = prim("sphere", "BagHigh", (0.35, 0.0, cz + 0.27), (0.085, 0.085, 0.27), crust, seg=20)
    for f, loc, ry in ((a, (0.35, 0, cz + 0.27), 0.0), (hit, (0.35, 0, cz + 0.27), 0.0), (hit + 5, (0.6, -0.05, cz + 0.1), 0.5),
                       (hit + 9, (0.85, -0.1, 0.28), 0.1), (hit + 12, (0.9, -0.1, 0.27), 0.0)):
        hi.location = loc
        hi.rotation_euler[1] = ry
        hi.keyframe_insert("location", frame=f)
        hi.keyframe_insert("rotation_euler", frame=f)
    lin(hi)
    L = point("Slash", (0.0, -0.9, 0.7), 0.0, (1.0, 0.85, 0.6), radius=0.1, shadow=False)
    for f, e in ((hit - 1, 0), (hit, 800), (hit + 5, 0)):
        L.data.energy = e
        L.data.keyframe_insert("energy", frame=f)
    mont_lights()
    cam = Cam(lens=34, fstop=3.0)
    cam.move([(a, (0.7, -3.3, 0.55), (-0.2, 0, 0.62)), (b, (0.5, -3.0, 0.58), (0.0, 0, 0.62))])
    FX.shake(cam, hit, hit + 8, 0.08, seed=6)
    return (a, b)


# ------------------------------------------------------------ 5. the climax

@shot("climax")
def climax(sc, preview):
    """0:21 slow motion: the trio leaps at the roaring convection oven; the Burnt Bundt looms inside."""
    a, b = 1, T.frames("climax")
    look(a, b, preview, haze=0.012, world=(0.002, 0.001, 0.002), glare=0.9, exposure=-1.2)
    kitchen(a, b, wx=-9.0, window=False, splash=False, props=False)
    # the oven: a black steel front with a square mouth, the door folded down onto the counter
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
    door = prim("cube", "Door", (0, oy - 3.2, 0.3), (3.2, 3.0, 0.15), steel, rot=(0.08, 0, 0), smooth=False)
    # rack and coils
    coil = mat("Coil", (1.0, 0.2, 0.03), 0.5, emit=(1.0, 0.18, 0.02), estr=7.0)
    for i in range(6):
        prim("cyl", "Coil", (0, oy + 1.0 + i * 1.0, 1.1), (0.04, 0.04, 2.8), coil, seg=8, rot=(0, math.pi / 2, 0))
        prim("cyl", "CoilT", (0, oy + 1.0 + i * 1.0, 5.6), (0.04, 0.04, 2.8), coil, seg=8, rot=(0, math.pi / 2, 0))
    bd = K.make_bundt("Bundt", (0, oy + 3.4, 1.0), 4.2)
    bd.rotation_euler[2] = 0.0
    # the Bundt rises: it looms
    for f, z in ((a, 0.7), (b, 1.3)):
        bd.location.z = z
        bd.keyframe_insert("location", frame=f)
    K.smoke_bank("OvenHaze", (0, oy + 2.0, 3.0), (3.0, 4.0, 2.8), color=(1.0, 0.3, 0.06), emit=0.9, density=0.5, scale=1.0)
    FX.flame((-1.5, oy + 1.5, 1.0), 2.5, 1.4, seed=11, lamp_energy=500, name="OvenF")
    FX.flame((1.6, oy + 1.8, 1.0), 2.2, 1.2, seed=12, lamp_energy=500, name="OvenF")
    L = point("OvenGlow", (0, oy + 0.5, 3.0), 5000, (1.0, 0.3, 0.07), radius=0.8)
    flicker(L, a, b, 5000, 0.2, 3, seed=2)
    area("OvenSpill", (0, oy - 2.0, 3.0), (0, 0, 0.5), 1400, (1.0, 0.3, 0.06), 6.0, 5.0)
    # the heroes in slow motion
    ps = []
    for who, x, sd in (("velvet", -1.2, 3), ("sprinkles", 0.0, 2), ("funfetti", 1.2, 4)):
        p = hero(who, x, 0.0, math.pi, a, b, sd)
        eyes_state(p, a, 1.0)
        ps.append(p)
    candle_flicker(ps[2], a, b)
    T0, T1 = secs(0.2), b - 2
    for i, p in enumerate(ps):
        dly = i * 2
        sx = p.root.location.x
        N = 7
        for k in range(N + 1):
            f = T0 + dly + int(round((T1 - T0 - 4) * k / N))
            t = k / N
            e = t * t * (3 - 2 * t)
            p.root.location = (sx * (1 - 0.2 * e), 0.0 + 5.8 * e, 0.0 + 2.1 * 4 * t * (1 - t) * 0.6 + 0.05)
            p.root.keyframe_insert("location", frame=f)
            p.pivot.rotation_euler[0] = 0.5 * math.sin(math.pi * t) * -1
            p.pivot.keyframe_insert("rotation_euler", frame=f)
        squash(p, T0 + dly - 1, 1.0, 1.0)
        squash(p, T0 + dly + 2, 1.15, 0.78)
        squash(p, T0 + dly + 6, 0.93, 1.12)
        squash(p, T1, 1.0, 1.0)
    sc.frame_set(a)
    shed(ps[1], sc, range(T0 + 6, b - 4, 5), per=3, fall_frames=40, seed=3)
    ash(a, b, n=240, box=(-6, 6, 0, 10, 0.2, 6), seed=6, drift=(0, -1.8, 0.7), size=0.025, glow=4.0, step=3)
    cam = Cam(lens=30, fstop=4.0)
    cam.move([(a, (0.0, -3.4, 0.4), (0, 6.0, 1.7)), (b, (0.0, -0.6, 0.7), (0, 7.0, 2.1))])
    FX.shake(cam, a, b, 0.04, seed=8)
    return (a, b)


# ------------------------------------------------------------ 6. the title

@shot("title")
def title(sc, preview):
    """0:24 black. Bold metallic letters slam on: CAKE-POP DEMON HUNTERS."""
    a, b = 1, T.frames("title")
    look(a, b, preview, haze=0.0, world=(0, 0, 0), glare=0.5, exposure=-0.2)
    font = None
    for pth in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Impact.ttf"):
        try:
            font = bpy.data.fonts.load(pth)
            break
        except Exception:
            pass
    chrome = mat("Chrome", (0.8, 0.8, 0.84), 0.2, metal=1.0, coat=0.6)
    hot = mat("Hot", (1.0, 0.45, 0.15), 0.3, metal=1.0, emit=(1.0, 0.25, 0.04), estr=0.5)
    texts = []
    for txt, z, size, sx in (("CAKE-POP", 1.7, 1.3, 1.0), ("DEMON HUNTERS", 0.35, 0.86, 1.0)):
        cu = bpy.data.curves.new(txt, "FONT")
        cu.body = txt
        cu.size = size
        cu.align_x = "CENTER"
        cu.extrude = 0.1
        cu.bevel_depth = 0.022
        cu.bevel_resolution = 4
        if font:
            cu.font = font
        ob = C.link(bpy.data.objects.new(txt, cu))
        ob.location = (0, 6.0, z)
        ob.rotation_euler = (math.pi / 2, 0, 0)
        cu.materials.append(chrome)
        cu.materials.append(hot)
        texts.append(ob)
    for ob in texts:
        for f, s in ((a, 1.5), (a + 4, 0.96), (a + 8, 1.0), (b, 1.04)):
            ob.scale = (s, s, s)
            ob.keyframe_insert("scale", frame=f)
        ob.keyframe_insert("location", frame=a)
    # light sweeps across the letters: orange from the left, hot purple from the right
    sw = area("Sweep", (-6, 1.0, 3.0), (0, 6, 1.5), 4000, (1.0, 0.5, 0.2), 1.5, 6)
    for f, x in ((a, -6.0), (b, 6.0)):
        sw.location.x = x
        sw.keyframe_insert("location", frame=f)
        aim(sw, (0, 6, 1.5))
        sw.keyframe_insert("rotation_euler", frame=f)
    area("Top", (0, 2.0, 6), (0, 6, 1.5), 1800, (0.9, 0.9, 1.0), 6, 2)
    area("Purple", (6, 1.0, 1.0), (0, 6, 1.0), 2200, PURPLE, 2, 4)
    area("Floor", (0, 3.0, -2.5), (0, 6, 1.0), 1200, (1.0, 0.35, 0.1), 6, 2)
    flash = point("SlamFlash", (0, 2, 1.5), 0.0, (1.0, 0.8, 0.6), radius=0.5, shadow=False)
    for f, e in ((a, 60000), (a + 5, 4000), (a + 12, 0)):
        flash.data.energy = e
        flash.data.keyframe_insert("energy", frame=f)
    ash(a, b, n=80, box=(-5, 5, 2, 8, -1.0, 4), seed=2, drift=(0.3, 0, 0.5), size=0.02, glow=5.0, step=4)
    cam = Cam(lens=38, fstop=8.0, dof=False)
    cam.move([(a, (0, -1.0, 1.4), (0, 6, 1.4)), (b, (0, 0.8, 1.4), (0, 6, 1.4))])
    FX.shake(cam, a, a + 10, 0.1, seed=1)
    return (a, b)


# ------------------------------------------------------------ 7. the stinger

@shot("stinger")
def stinger(sc, preview):
    """0:27 Funfetti, tearful, close on Sprinkles; then she hops off toward the edge of the counter."""
    a, b = 1, T.frames("stinger")
    look(a, b, preview, haze=0.01, world=(0.002, 0.0015, 0.004), exposure=-0.45)
    kitchen(a, b, wx=-1.0, edge_x=5.6)
    sp = hero("sprinkles", 0.9, -0.1, 0.0, a, b, 2, breathe=True)
    fu = hero("funfetti", -0.5, 0.0, 0.0, a, b, 4)
    for p in (sp, fu):
        eyes_state(p, a, 1.0)
    # she looks at him: yaw toward +X
    fu.root.rotation_euler[2] = 0.5
    sp.root.rotation_euler[2] = -0.4
    candle_flicker(fu, a, b)
    blink(sp, secs(2.0))
    talk_lines("stinger", {"f01": fu, "s03": sp})
    # tears down her cheek
    wm = mat("Tear", (0.8, 0.9, 1.0), 0.02, alpha=0.7, spec=1.0, coat=1.0)
    for k, st in enumerate((secs(0.8), secs(1.7))):
        pv = empty("TearPv%d" % k, (0, 0, 0), fu.pivot)
        tr = prim("sphere", "Tear%d" % k, (0, -chars.R * 0.99, 0), (0.014, 0.01, 0.022), wm, pv, seg=12)
        for f, el, az, s in ((a, 0.0, 0.0, 0.0), (st - 1, -2.0, -23, 0.0), (st, -2.0, -23, 1.0), (st + 22, -42.0, -25, 1.0), (st + 24, -44.0, -25, 0.0)):
            pv.rotation_euler = (-math.radians(el), 0, math.radians(az))
            pv.keyframe_insert("rotation_euler", frame=f)
            tr.scale = (0.014 * s + 0.0001, 0.01 * s + 0.0001, 0.022 * s + 0.0001)
            tr.keyframe_insert("scale", frame=f)
        lin(pv)
    # in the last shot she hops, stiffly, toward the edge of the counter and off it
    h0 = secs(T.STING_CUTS[1]) + 4
    fu.root.rotation_euler[2] = 0.5
    fu.root.keyframe_insert("rotation_euler", frame=h0 - 3)
    fu.root.rotation_euler[2] = 1.45
    fu.root.keyframe_insert("rotation_euler", frame=h0)
    fu.root.location = (-0.5, 0.0, 0.0)
    end = hop(fu, h0, [(0.8, 0.9), (2.2, 0.9), (3.6, 0.9), (4.9, 0.9)], air=8, rest=3, height=0.26, lean=0.0)
    for k in range(1, 10):
        fu.root.location = (4.9 + 0.12 * k, 0.9, -0.05 * k * k)
        fu.root.keyframe_insert("location", frame=end + k)
    lin(fu.root)
    area("Moon", (-3, -4, 3.0), (0, 0, 0.7), 110, (0.6, 0.72, 1.0), 3.0, 3)
    area("Warm", (0.5, -3.0, 1.0), (0.3, 0, 0.7), 60, (1.0, 0.62, 0.35), 1.5)
    area("Fire", (-5, 7, 2.2), (0, 0, 0.6), 600, FIRE, 4, 3)
    area("RimB", (3, 7.5, 1.5), (0, 0, 0.7), 400, (1.0, 0.25, 0.06), 4, 2)
    ash(a, b, n=90, box=(-4, 6, -2, 7, 0.1, 3), seed=7, drift=(-0.3, 0.1, 0.5), size=0.015, glow=3.0, step=4)
    cam = Cam(lens=45, fstop=2.4)
    s1, s2 = [secs(x) for x in T.STING_CUTS]
    cam.shots([
        (a, s1, (-1.5, -2.2, 0.78), (-0.5, 0, 0.66), (-1.3, -1.9, 0.76), (-0.5, 0, 0.66)),
        (s1 + 1, s2, (1.8, -2.3, 0.76), (0.9, -0.1, 0.66), (1.7, -2.0, 0.76), (0.9, -0.1, 0.66)),
        (s2 + 1, b, (0.5, -7.2, 0.7), (2.4, 0.9, 0.6), (1.2, -7.0, 0.7), (3.0, 0.9, 0.6)),
    ])
    return (a, b)
