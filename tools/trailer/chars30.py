"""Characters for the 30 s trailer, per BIBLE.md (BAD-931).

Heroes are chars.make_pop cake-pops with new kinds: "sprinkles", "velvet30",
"funfetti30" (each carries its weapon as an empty on the ball: p.weapons).
Villains: the Sourdough Boys (baguettes and croissants) and the Burnt Bundt.
Faces look at -Y. Pivot at the foot.
"""

import math
import random

import bpy
from mathutils import Vector

import chars
import common as C
from chars import R, _feature, _torus
from common import empty, key, lava_mat, lin, mat, mesh_obj, point, prim, set_interp, tube

chars.GLAZE.update({
    "sprinkles": (0.9, 0.86, 0.72),          # vanilla frosting
    "velvet30": (0.42, 0.012, 0.03),         # deep red velvet
    "funfetti30": (0.04, 0.8, 0.78),         # neon
})
chars.SPRINKLE_COLORS.update({
    "sprinkles": [(0.95, 0.15, 0.25), (0.15, 0.55, 0.95), (0.98, 0.8, 0.1), (0.2, 0.8, 0.4), (0.7, 0.2, 0.85), (0.98, 0.45, 0.1)],
    "velvet30": [(0.9, 0.85, 0.8), (0.95, 0.9, 0.88), (0.6, 0.1, 0.12)],
    "funfetti30": [(1.0, 0.2, 0.55), (1.0, 0.9, 0.2), (0.95, 0.95, 1.0), (0.6, 0.3, 1.0)],
})

CHOC = (0.05, 0.022, 0.012)
WOOD = (0.78, 0.62, 0.4)


def _weapon_root(p, name, loc, rot):
    w = empty(p.name + "_" + name, loc, p.pivot)
    w.rotation_euler = rot
    p.weapons = getattr(p, "weapons", []) + [w]
    return w


def _sprinkles(p):
    blk = mat("hb", (0.008, 0.008, 0.01), 0.35, coat=0.4)
    hb = _torus(p.name + "_headband", R * 0.862, 0.011, blk)
    hb.parent = p.pivot
    hb.location = (0, 0, R * 0.5)
    hb.rotation_euler = (-0.08, 0, 0)
    for i, s in enumerate((-1, 1)):
        prim("cube", p.name + "_hbt%d" % i, (s * 0.02, R * 0.84, R * 0.5 - 0.05), (0.012, 0.004, 0.06), blk, p.pivot,
             rot=(0.15, 0, s * 0.2), seg=4)
    # the toothpick broadsword: a toothpick as long as she is tall, jammed into her side like a party snack,
    # red cellophane frill on top (it reads as a toothpick before it reads as a sword)
    w = _weapon_root(p, "sword", (R * 0.8, 0.0, R * 0.1), (0, 0.5, 0))
    wood = mat("toothpick", (0.9, 0.62, 0.22), 0.4)
    prim("cyl", p.name + "_blade", (0, 0, 0.55), (0.024, 0.024, 0.5), wood, w, seg=12)
    prim("cone", p.name + "_tip", (0, 0, -0.1), (0.024, 0.024, 0.1), wood, w, seg=12, rot=(math.pi, 0, 0))
    prim("sphere", p.name + "_knob", (0, 0, 1.06), (0.035, 0.035, 0.035), wood, w, seg=12)
    cols = [(1.0, 0.1, 0.25), (0.15, 0.6, 1.0), (1.0, 0.85, 0.1), (0.25, 0.95, 0.4), (0.9, 0.2, 0.9), (1.0, 0.45, 0.1)]
    for i in range(12):
        a = i * math.pi / 6
        prim("cone", p.name + "_frill%d" % i, (math.cos(a) * 0.04, math.sin(a) * 0.04, 1.14),
             (0.03, 0.008, 0.2), mat("frill%d" % (i % 6), cols[i % 6], 0.25, emit=cols[i % 6], estr=0.5), w, seg=4,
             rot=(math.sin(a) * 0.7, -math.cos(a) * 0.7, 0))


def _velvet30(p):
    ch = mat("drizzle", CHOC, 0.15, coat=1.0)
    for i, az in enumerate((-48, -30, -14, 0, 14, 30, 48)):
        ln = 0.06 + 0.02 * ((i * 5) % 3)
        _feature(p, "bang%d" % i, az, 56 - abs(az) * 0.15, 0.992, (0.011, 0.007, ln), ch, seg=8)
    # dual Pocky-stick katanas: long chocolate-dipped sticks with a bare biscuit grip, one stuck in each side
    # and angled out like a V. Pocky is thin, so they are thick enough to read at a distance.
    pocky = mat("pocky", (0.09, 0.035, 0.018), 0.2, coat=0.7)
    biscuit = mat("biscuit", (0.9, 0.74, 0.46), 0.7)
    for s in (-1, 1):
        w = _weapon_root(p, "kat%d" % s, (s * R * 0.78, 0.0, R * 0.05), (0, s * 0.75, 0))
        prim("cyl", p.name + "_kb%d" % s, (0, 0, 0.62), (0.02, 0.02, 0.5), pocky, w, seg=12)
        prim("cone", p.name + "_kt%d" % s, (0, 0, 1.17), (0.02, 0.02, 0.06), pocky, w, seg=12)
        prim("cyl", p.name + "_kh%d" % s, (0, 0, -0.04), (0.017, 0.017, 0.14), biscuit, w, seg=12)
        # the dip line, a blob of extra chocolate and a few sprinkles stuck in it
        prim("sphere", p.name + "_kd%d" % s, (0, 0, 0.14), (0.034, 0.034, 0.028), pocky, w, seg=10)


def _funfetti30(p):
    # a crooked birthday candle, lit
    c = empty(p.name + "_candle", (0.02, 0, R * 0.97), p.pivot)
    c.rotation_euler = (0.1, 0.42, 0)
    prim("cyl", p.name + "_cdl", (0, 0, 0.07), (0.012, 0.012, 0.07), mat("candle", (0.95, 0.9, 0.95), 0.4, emit=(0.4, 0.3, 0.4), estr=0.2), c, seg=10)
    for k in range(3):
        prim("cyl", p.name + "_cst%d" % k, (0, 0, 0.03 + 0.045 * k), (0.0125, 0.0125, 0.012), mat("cst", (1.0, 0.2, 0.4), 0.4), c, seg=10)
    flame = prim("sphere", p.name + "_flame", (0, 0, 0.17), (0.011, 0.011, 0.03), mat("flame", (1, 0.7, 0.2), 0.5, emit=(1.0, 0.55, 0.12), estr=25.0), c, seg=10)
    p.flame = flame
    p.flame_light = point(p.name + "_cl", (0, 0, 0), 12, (1.0, 0.55, 0.2), radius=0.02)
    p.flame_light.parent = flame
    # the lollipop hammer: a lollipop with a head bigger than her own, rainbow swirl, white paper stick
    w = _weapon_root(p, "hammer", (-R * 0.8, 0.0, R * 0.0), (0, -0.4, 0))
    prim("cyl", p.name + "_hs", (0, 0, 0.4), (0.02, 0.02, 0.4), mat("lstick", (0.95, 0.94, 0.9), 0.5), w, seg=12)
    cols = [(1.0, 0.1, 0.4), (0.97, 0.95, 0.95), (0.1, 0.85, 1.0), (1.0, 0.85, 0.15), (0.6, 0.25, 1.0), (1.0, 0.1, 0.4), (0.97, 0.95, 0.95)]
    for i, (r_, col) in enumerate(zip((0.36, 0.31, 0.26, 0.21, 0.16, 0.11, 0.06), cols)):
        prim("cyl", p.name + "_hd%d" % i, (0, -0.002 * i, 0.86), (r_, 0.05 + 0.004 * i, r_), mat("lol%d" % i, col, 0.1, coat=1.0, sss=0.1, emit=col, estr=0.15), w, seg=40,
             rot=(math.pi / 2, 0, 0))


chars.ACCESSORIES.update({"sprinkles": _sprinkles, "velvet30": _velvet30, "funfetti30": _funfetti30})


def make_hero(who, loc=(0, 0, 0), yaw=0.0, scale=1.0, seed=1):
    kind = {"sprinkles": "sprinkles", "velvet": "velvet30", "funfetti": "funfetti30"}[who]
    p = chars.make_pop(who, kind, loc, yaw=yaw, scale=scale, sprinkles=70, seed=seed)
    chars.eyes_state(p, 1, 1.0)
    return p


def swing(w, f0, f1, ax, a0, a1, hold=0, back=0, axis=1):
    """Key a weapon swing: rotate about `axis` from a0 to a1 over f0..f1, then back."""
    for f, v in ((f0 - 1, a0), (f1, a1), (f1 + hold, a1), (f1 + hold + back, a0)):
        e = list(w.rotation_euler)
        e[axis] = v
        w.rotation_euler = e
        w.keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------ the villains

CRUST = (0.38, 0.17, 0.05)
BURNT = (0.07, 0.035, 0.02)


def _face(parent, y, z, mean=1.0, glow=None, s=1.0):
    dk = mat("vfeat", (0.01, 0.008, 0.01), 0.3, coat=0.5)
    for sx in (-1, 1):
        e = prim("sphere", "vEye", (sx * 0.035 * s, y, z), (0.014 * s, 0.007 * s, 0.009 * s), dk if not glow else mat("vglow", (0.2, 0.05, 0.3), 0.3, emit=glow, estr=6.0), parent, seg=10)
        prim("cube", "vBrow", (sx * 0.038 * s, y, z + 0.02 * s), (0.02 * s, 0.006 * s, 0.004 * s), dk, parent, rot=(0, -0.35 * sx * mean, 0), seg=4, smooth=False)
    prim("sphere", "vMouth", (0, y, z - 0.035 * s), (0.016 * s, 0.006 * s, 0.005 * s), dk, parent, seg=8)


def make_baguette(name, loc=(0, 0, 0), yaw=0.0, scale=1.0, burnt=False, face=True, glow=None, seed=1):
    """A brooding baguette: an upright pointed loaf with scoring slashes. Root at its foot."""
    r = random.Random(seed)
    root = empty(name, loc)
    root.rotation_euler[2] = yaw
    root.scale = (scale,) * 3
    col = BURNT if burnt else CRUST
    m = mat(name + "_crust", col, 0.75, bump=0.5, bump_scale=40, sss=0.1)
    body = prim("sphere", name + "_body", (0, 0, 0.55), (0.085, 0.085, 0.55), m, root, seg=24)
    score = mat(name + "_score", (0.16, 0.05, 0.02) if burnt else (0.72, 0.5, 0.26), 0.7)
    for i in range(5):
        z = 0.2 + i * 0.17
        prim("sphere", name + "_sl%d" % i, (0.015, -0.074, z), (0.014, 0.01, 0.055), score, root, rot=(0, 0.0, 0.55), seg=8)
    if face:
        _face(root, -0.082, 0.88, glow=glow)
    return root


def make_croissant(name, loc=(0, 0, 0), yaw=0.0, scale=1.0, burnt=False, face=True, glow=None, seed=1):
    """A crescent croissant standing on its tips' mid: layered lobes. Root at its foot."""
    root = empty(name, loc)
    root.rotation_euler[2] = yaw
    root.scale = (scale,) * 3
    cols = (BURNT, (0.12, 0.06, 0.03)) if burnt else (CRUST, (0.55, 0.3, 0.1))
    ms = [mat(name + "_c%d" % i, c, 0.7, bump=0.4, bump_scale=30, sss=0.1) for i, c in enumerate(cols)]
    n = 9
    for i in range(n):
        a = math.radians(-72 + i * 144 / (n - 1))
        t = abs(a) / math.radians(72)
        rr = 0.14 * (1 - 0.72 * t * t) + 0.02
        x = 0.36 * math.sin(a) * 1.25
        z = 0.24 + 0.2 * (1 - math.cos(a)) * 2.2
        prim("sphere", name + "_lobe%d" % i, (x, 0, z), (rr * 0.8, rr * 1.15, rr * 1.25), ms[i % 2], root, rot=(0, a * 0.8, 0), seg=16)
    if face:
        _face(root, -0.158, 0.27, glow=glow, s=1.0)
    return root


def smoke_bank(name, loc, size, color=(0.18, 0.05, 0.3), emit=0.5, density=0.35, scale=1.4):
    m = C.volume_smoke(name, density, (0.12, 0.08, 0.16), scale, emit=emit, ecolor=color)
    ob = prim("cube", name, loc, size, m, smooth=False)
    ob.visible_shadow = False
    return ob


def make_bundt(name="Bundt", loc=(0, 0, 0), scale=1.0, glow=(1.0, 0.25, 0.04)):
    """The Burnt Bundt: a huge charred ring cake with molten dark-chocolate lava oozing down it,
    angry glowing eyes and a jagged mouth. Faces -Y. Root at the base of the cake; about 1 unit wide x 0.7 tall."""
    root = empty(name, loc)
    root.scale = (scale,) * 3
    # the fluted ring: a torus whose tube radius ripples with 18 flutes
    seg, ring = 72, 24
    major, minor = 0.5, 0.3
    verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        fl = 1 + 0.09 * math.cos(18 * a)
        for j in range(ring):
            b = 2 * math.pi * j / ring
            rr = minor * fl
            x = (major + rr * math.cos(b) * 1.0) * math.cos(a)
            y = (major + rr * math.cos(b) * 1.0) * math.sin(a)
            z = rr * math.sin(b) * 1.15 + 0.3
            verts.append((x, y, z))
    for i in range(seg):
        for j in range(ring):
            a, b = i * ring + j, i * ring + (j + 1) % ring
            c, d = ((i + 1) % seg) * ring + (j + 1) % ring, ((i + 1) % seg) * ring + j
            faces.append((a, b, c, d))
    skin = lava_mat(name + "_skin", (0.012, 0.007, 0.006), glow, scale=3.0, strength=3.0, rough=0.55)
    cake = mesh_obj(name + "_cake", verts, faces, skin, True)
    cake.parent = root
    # molten dark chocolate oozing over the top and down the front
    lav = mat(name + "_lava", (0.035, 0.012, 0.006), 0.12, emit=(1.0, 0.22, 0.03), estr=1.4, coat=1.0)
    cap = prim("sphere", name + "_pool", (0, 0, 0.58), (0.52, 0.52, 0.12), lav, root, seg=32)
    rnd = random.Random(7)
    for i in range(22):
        a = rnd.uniform(0, 2 * math.pi)
        ln = rnd.uniform(0.08, 0.3)
        rad = 0.52 + rnd.uniform(-0.03, 0.05)
        prim("sphere", name + "_dr%d" % i, (math.cos(a) * rad * 1.02, math.sin(a) * rad * 1.02, 0.5 - ln * 0.6),
             (0.028, 0.028, ln), lav, root, seg=10)
    # face on the front of the ring (-Y side)
    eye = mat(name + "_eye", (1, 0.5, 0.1), 0.3, emit=(1.0, 0.5, 0.1), estr=40.0)
    for s in (-1, 1):
        prim("sphere", name + "_e%d" % s, (s * 0.2, -0.76, 0.42), (0.085, 0.03, 0.04), eye, root, seg=12, rot=(0, -0.45 * s, 0))
        prim("cube", name + "_bw%d" % s, (s * 0.21, -0.78, 0.5), (0.12, 0.03, 0.025), skin, root, rot=(0, -0.45 * s, 0), smooth=False)
    mouth = mat(name + "_mouth", (0.02, 0.005, 0.0), 0.5, emit=(1.0, 0.25, 0.04), estr=4.0)
    prim("sphere", name + "_m", (0, -0.78, 0.27), (0.24, 0.03, 0.06), mouth, root, seg=16)
    tooth = mat(name + "_tooth", (0.5, 0.4, 0.3), 0.5)
    for i in range(7):
        x = -0.2 + i * 0.067
        prim("cone", name + "_t%d" % i, (x, -0.8, 0.31 if i % 2 == 0 else 0.23), (0.015, 0.015, 0.045), tooth, root, seg=6,
             rot=(math.pi if i % 2 == 0 else 0.0, 0, 0))
    # charred horns
    horn = mat(name + "_horn", (0.01, 0.008, 0.008), 0.35, coat=0.3)
    for i in range(9):
        a = i * 2 * math.pi / 9
        prim("cone", name + "_h%d" % i, (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.64), (0.035, 0.035, 0.16), horn, root, seg=6,
             rot=(math.sin(a) * 0.35, -math.cos(a) * 0.35, 0))
    lt = point(name + "_eyelight", (0, -0.85, 0.42), 120 * scale, (1.0, 0.45, 0.1), radius=0.1, shadow=False)
    lt.parent = root
    return root
