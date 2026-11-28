"""Characters for the v3 trailer (BAD-957), after DIRECTION-v3.md.

Heroes: chibi cake-pops, clearly female (lashes, blush, hair, bows), with real
forged steel weapons floating beside them. Villains: the Sourdough Boys
(crusty golden loaves and burnt croissants, flour dust, glowing purple eyes)
and the Burnt Bundt (a charred bundt demon in a glowing oven, orange eyes
inside the hollow of the ring). Faces look at -Y.
"""

import math
import random

import bpy

import chars
import common as C
from chars import R, _feature, _torus
from common import empty, key, lava_mat, lin, mat, mesh_obj, point, prim

STEEL = (0.62, 0.64, 0.68)


# ------------------------------------------------------------ steel

def blade_mesh(name, m, parent, length, width, thick, tip=0.12, curve=0.0, edge="double", z0=0.0, n=12):
    """A forged blade along +Z from z0: diamond section (broadsword) or a flat-backed single edge
    (katana). Flat shaded so the bevels catch the light. curve bows the blade toward +X."""
    verts, faces = [], []
    per = 4 if edge == "double" else 3
    for i in range(n + 1):
        s = i / n
        z = z0 + length * s
        taper = 1.0
        if s > 1 - tip:
            taper = max(0.0, (1 - s) / tip) if edge == "double" else max(0.15, (1 - s) / tip)
        w = width * taper * (1.0 if edge == "double" else 1.0)
        t = thick * (0.35 + 0.65 * taper)
        x0 = curve * (s ** 2) * length
        if edge == "double":
            verts += [(x0 - w, 0, z), (x0, t, z), (x0 + w, 0, z), (x0, -t, z)]
        else:
            verts += [(x0 + w, 0, z), (x0 - w, t, z), (x0 - w, -t, z)]
    for i in range(n):
        for k in range(per):
            a, b = i * per + k, i * per + (k + 1) % per
            faces.append((a, b, b + per, a + per))
    if edge == "single":
        # kissaki: close the tip to a point
        tipv = len(verts)
        x0 = curve * length
        verts.append((x0 + width * 0.1, 0, z0 + length * 1.015))
        for k in range(per):
            faces.append((n * per + k, n * per + (k + 1) % per, tipv))
    else:
        tipv = len(verts)
        verts.append((curve * length, 0, z0 + length * 1.01))
        for k in range(per):
            faces.append((n * per + k, n * per + (k + 1) % per, tipv))
    faces.append(tuple(reversed(range(per))))
    ob = mesh_obj(name, verts, faces, m, False)
    ob.parent = parent
    return ob


def steel_mat(name, rough=0.22):
    return mat(name, STEEL, rough, metal=1.0)


def _weapon_root(p, name, loc, rot):
    w = empty(p.name + "_" + name, loc, p.pivot)
    w.rotation_euler = rot
    p.weapons = getattr(p, "weapons", []) + [w]
    return w


def broadsword(p, name, loc, rot, s=1.0):
    """A medieval broadsword: fullered double-edged blade, crossguard, wrapped grip, pommel."""
    w = _weapon_root(p, name, loc, rot)
    w.scale = (s,) * 3
    st = steel_mat(p.name + "_" + name + "_st")
    br = mat(p.name + "_" + name + "_br", (0.62, 0.45, 0.14), 0.3, metal=1.0)
    lt = mat(p.name + "_" + name + "_lt", (0.07, 0.035, 0.02), 0.6)
    blade_mesh(p.name + "_" + name + "_blade", st, w, 0.74, 0.052, 0.011, tip=0.16, z0=0.14)
    # fuller: a darker groove along the middle
    prim("cube", p.name + "_" + name + "_fuller", (0, 0.0105, 0.45), (0.009, 0.0035, 0.28),
         mat(p.name + "_" + name + "_fu", (0.3, 0.31, 0.34), 0.3, metal=1.0), w, smooth=False)
    prim("cube", p.name + "_" + name + "_guard", (0, 0, 0.13), (0.15, 0.02, 0.018), br, w, smooth=False)
    for sx in (-1, 1):
        prim("sphere", p.name + "_" + name + "_gk%d" % sx, (sx * 0.15, 0, 0.13), (0.026, 0.026, 0.026), br, w, seg=12)
    prim("cyl", p.name + "_" + name + "_grip", (0, 0, 0.04), (0.017, 0.017, 0.085), lt, w, seg=12)
    for i in range(5):
        prim("cyl", p.name + "_" + name + "_wr%d" % i, (0, 0, -0.03 + i * 0.03), (0.0185, 0.0185, 0.004), br, w, seg=12)
    prim("sphere", p.name + "_" + name + "_pom", (0, 0, -0.07), (0.03, 0.03, 0.03), br, w, seg=14)
    return w


def katana(p, name, loc, rot, s=1.0):
    """A Japanese katana drawn: curved single-edge blade with a hamon line, round tsuba, wrapped hilt."""
    w = _weapon_root(p, name, loc, rot)
    w.scale = (s,) * 3
    st = steel_mat(p.name + "_" + name + "_st", 0.18)
    ham = mat(p.name + "_" + name + "_ham", (0.92, 0.94, 0.98), 0.12, metal=1.0)
    blk = mat(p.name + "_" + name + "_bk", (0.012, 0.012, 0.016), 0.4, metal=0.6)
    wrap = mat(p.name + "_" + name + "_wr", (0.05, 0.012, 0.015), 0.6)
    gold = mat(p.name + "_" + name + "_gd", (0.7, 0.5, 0.15), 0.3, metal=1.0)
    blade_mesh(p.name + "_" + name + "_blade", st, w, 0.8, 0.026, 0.009, tip=0.1, curve=0.07, edge="single", z0=0.12)
    # hamon: the bright edge line along the cutting side
    blade_mesh(p.name + "_" + name + "_hamon", ham, w, 0.78, 0.0095, 0.0095, tip=0.1, curve=0.07, edge="single", z0=0.125)
    prim("cyl", p.name + "_" + name + "_tsuba", (0, 0, 0.11), (0.05, 0.05, 0.006), blk, w, seg=24)
    prim("cyl", p.name + "_" + name + "_habaki", (0, 0, 0.135), (0.017, 0.012, 0.018), gold, w, seg=12)
    prim("cyl", p.name + "_" + name + "_tsuka", (0, 0, -0.04), (0.017, 0.013, 0.145), wrap, w, seg=14)
    for i in range(6):
        prim("cube", p.name + "_" + name + "_dia%d" % i, (0, -0.0125, -0.14 + i * 0.045), (0.011, 0.003, 0.011), gold, w,
             rot=(0, math.pi / 4, 0), smooth=False)
    prim("sphere", p.name + "_" + name + "_kashira", (0, 0, -0.19), (0.02, 0.016, 0.014), gold, w, seg=12)
    return w


def warhammer(p, name, loc, rot, s=1.0):
    """A real steel-and-oak war hammer, head bigger than the pop's own: oak shaft with leather grip,
    flanged steel head, striking face on one side and a spike on the other."""
    w = _weapon_root(p, name, loc, rot)
    w.scale = (s,) * 3
    st = steel_mat(p.name + "_" + name + "_st", 0.3)
    oak = mat(p.name + "_" + name + "_oak", (0.28, 0.15, 0.06), 0.55, bump=0.2, bump_scale=60)
    lt = mat(p.name + "_" + name + "_lt", (0.06, 0.03, 0.02), 0.6)
    prim("cyl", p.name + "_" + name + "_shaft", (0, 0, 0.33), (0.026, 0.026, 0.55), oak, w, seg=14)
    prim("cyl", p.name + "_" + name + "_grip", (0, 0, 0.0), (0.03, 0.03, 0.13), lt, w, seg=14)
    prim("sphere", p.name + "_" + name + "_cap", (0, 0, -0.14), (0.04, 0.04, 0.03), st, w, seg=12)
    # head
    hz = 0.9
    prim("cube", p.name + "_" + name + "_head", (0, 0, hz), (0.22, 0.09, 0.1), st, w, smooth=False)
    prim("cube", p.name + "_" + name + "_face", (-0.25, 0, hz), (0.04, 0.115, 0.115), st, w, smooth=False)
    prim("cone", p.name + "_" + name + "_spike", (0.4, 0, hz), (0.08, 0.08, 0.18), st, w, seg=8, rot=(0, -math.pi / 2, 0))
    for sx in (-0.07, 0.07):
        prim("cyl", p.name + "_" + name + "_band", (sx, 0, hz), (0.045, 0.045, 0.092), steel_mat(p.name + "_" + name + "_bd", 0.35),
             w, seg=14, rot=(math.pi / 2, 0, 0))
    prim("cone", p.name + "_" + name + "_top", (0, 0, hz + 0.19), (0.05, 0.05, 0.1), st, w, seg=8)
    return w


def hover(p, f0, f1, amp=0.015, seed=1):
    """The floating weapons bob slowly (keyframed on Z)."""
    r = random.Random(seed)
    for i, w in enumerate(p.weapons):
        z0 = w.location.z
        ph = r.uniform(0, 6.28)
        for f in range(f0, f1 + 1, 6):
            w.location.z = z0 + amp * math.sin(f / 14.0 + ph)
            w.keyframe_insert("location", index=2, frame=f)


# ------------------------------------------------------------ the heroes

def _pink(p, name, az, el, scale):
    m = mat(p.name + "_" + name + "_m", (1.0, 0.45, 0.55), 0.6, emit=(1.0, 0.3, 0.4), estr=0.25)
    _feature(p, name, az, el, 0.975, scale, m, seg=12)


def _lashes(p, thick=1.0, n=3, length=1.0, droop=0.0):
    dk = mat(p.name + "_lash", (0.005, 0.004, 0.006), 0.3)
    for s in (-1, 1):
        for i in range(n):
            az = s * (21 + 4.6 + i * 1.8)
            el = 8 + 4.5 * i - droop
            pv, ob = _feature(p, "lash%d_%d" % (s, i), az, el, 0.99, (0.0045 * thick, 0.004, 0.026 * length), dk, seg=4, kind="cone")
            ob.rotation_euler = (0, -s * (0.55 + 0.35 * i) * 1.0, 0)


def _eyes_big(p, k=1.25, lid=1.0):
    for s in (-1, 1):
        e = bpy.data.objects.get(p.name + "_eye%d" % s)
        if e:
            e.scale = (e.scale[0] * k, e.scale[1], e.scale[2] * k * lid)


def _brow(p, thin=0.55, tilt=None):
    for s in (-1, 1):
        b = bpy.data.objects.get(p.name + "_brow%d" % s)
        if b:
            b.scale = (b.scale[0] * 0.85, b.scale[1], b.scale[2] * thin)
            if tilt is not None:
                b.rotation_euler = (0, -tilt * s, 0)


def _mouth_pink(p):
    m = mat(p.name + "_lip", (0.9, 0.18, 0.3), 0.3, coat=0.5)
    _feature(p, "lip", 0, -14, 0.992, (0.026, 0.009, 0.0075), m, seg=12)


def _matte(p, rough=0.62):
    m = bpy.data.materials.get(p.name + "_glaze")
    if m:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = rough
        try:
            b.inputs["Coat Weight"].default_value = 0.0
        except Exception:
            pass


def _bow(p, parent, loc, rot, color, size=1.0):
    m = mat(p.name + "_bowm", color, 0.35, coat=0.5, emit=color, estr=0.25)
    root = empty(p.name + "_bow", loc, parent)
    root.rotation_euler = rot
    for s in (-1, 1):
        prim("sphere", p.name + "_bl%d" % s, (s * 0.045 * size, 0, 0), (0.05 * size, 0.016 * size, 0.034 * size), m, root, seg=14,
             rot=(0, s * 0.35, 0))
    prim("sphere", p.name + "_bk", (0, -0.006 * size, 0), (0.02 * size, 0.016 * size, 0.02 * size), m, root, seg=10)
    return root


def _sprinkles(p):
    blk = mat(p.name + "_hb", (0.008, 0.008, 0.01), 0.45)
    hb = _torus(p.name + "_headband", R * 0.862, 0.0115, blk)
    hb.parent = p.pivot
    hb.location = (0, 0, R * 0.5)
    hb.rotation_euler = (-0.08, 0, 0)
    # the knot at the back and two cloth tails
    for i, s in enumerate((-1, 1)):
        prim("cube", p.name + "_hbt%d" % i, (s * 0.04, R * 0.84, R * 0.5 - 0.07), (0.016, 0.004, 0.075), blk, p.pivot,
             rot=(0.15, 0, s * 0.28), seg=4, smooth=False)
    # a pink bow on the headband, off to one side: she is the lead and she is a girl
    _bow(p, p.pivot, (-0.17, -R * 0.82, R * 0.58), (0.35, 0.1, 0.5), (1.0, 0.25, 0.5), 1.15)
    # a short ponytail of cream frosting swirl behind
    cream = mat(p.name + "_pony", (0.95, 0.9, 0.78), 0.55, sss=0.2)
    for i, (z, r_) in enumerate(((0.9, 0.06), (0.78, 0.052), (0.66, 0.044), (0.54, 0.034))):
        prim("sphere", p.name + "_pn%d" % i, (0.0, R * (0.5 + i * 0.16), R * z), (r_, r_, r_ * 1.15), cream, p.pivot, seg=14)
    _matte(p, 0.65)
    _eyes_big(p, 1.18)
    _brow(p, 0.5, 0.2)
    _lashes(p, 1.0, 3, 1.0)
    _pink(p, "blush1", -37, -8, (0.045, 0.009, 0.026))
    _pink(p, "blush2", 37, -8, (0.045, 0.009, 0.026))
    _mouth_pink(p)
    broadsword(p, "sword", (R * 2.0, -0.06, -0.5), (0, 0.22, 0.0), 0.9)


def _velvet(p):
    ch = mat(p.name + "_drizzle", (0.1, 0.045, 0.025), 0.12, coat=1.0)
    # long asymmetric ganache bangs: thick glossy strands swept to one side, the left hanging low over one eye
    for i, az in enumerate((-52, -40, -28, -16, -4, 8, 20, 32, 44)):
        ln = 0.07 + 0.015 * ((i * 5) % 3) + (0.07 if az < -25 else 0.0)
        _feature(p, "bang%d" % i, az, 52 - abs(az) * 0.1 - (8 if az < -25 else 0), 1.0, (0.032, 0.018, ln), ch, seg=10)
    _feature(p, "lock", -66, 2, 1.0, (0.034, 0.02, 0.2), ch, seg=10)
    clip = mat(p.name + "_clip", (0.85, 0.85, 0.9), 0.2, metal=1.0)
    _feature(p, "clip", 40, 46, 1.0, (0.06, 0.008, 0.01), clip, seg=4, kind="cube")
    _matte(p, 0.2)
    _eyes_big(p, 1.15, 0.62)     # half-lidded: wide but low
    _brow(p, 0.45, 0.04)
    _lashes(p, 1.3, 4, 1.15, droop=3)
    _pink(p, "blush1", -36, -9, (0.04, 0.009, 0.022))
    _pink(p, "blush2", 36, -9, (0.04, 0.009, 0.022))
    _mouth_pink(p)
    for s in (-1, 1):
        katana(p, "kat%d" % s, (s * R * 1.9, -0.04 * s, -0.44), (0, s * 0.5, s * 0.06), 0.85)


def _funfetti(p):
    # candle: crooked, striped, a live flame
    c = empty(p.name + "_candle", (0.02, 0, R * 0.97), p.pivot)
    c.rotation_euler = (0.1, 0.42, 0)
    prim("cyl", p.name + "_cdl", (0, 0, 0.07), (0.013, 0.013, 0.07),
         mat(p.name + "_candle_m", (0.97, 0.93, 0.97), 0.4, emit=(0.4, 0.3, 0.4), estr=0.2), c, seg=10)
    for k in range(3):
        prim("cyl", p.name + "_cst%d" % k, (0, 0, 0.03 + 0.045 * k), (0.0135, 0.0135, 0.012), mat(p.name + "_cst", (1.0, 0.2, 0.4), 0.4), c, seg=10)
    flame = prim("sphere", p.name + "_flame", (0, 0, 0.17), (0.012, 0.012, 0.032), mat(p.name + "_flame_m", (1, 0.7, 0.2), 0.5, emit=(1.0, 0.55, 0.12), estr=25.0), c, seg=10)
    p.flame = flame
    p.flame_light = point(p.name + "_cl", (0, 0, 0), 14, (1.0, 0.55, 0.2), radius=0.02)
    p.flame_light.parent = flame
    # swirled frosting: blue ribbon rings tilted around the pink ball
    blue = mat(p.name + "_blue", (0.35, 0.65, 1.0), 0.3, coat=0.7, sss=0.2)
    for i, (tilt, z) in enumerate(((0.5, 0.35), (-0.45, 0.05), (0.2, -0.25))):
        t = _torus(p.name + "_ribbon%d" % i, R * math.sqrt(1 - z * z) * 1.003, 0.018, blue)
        t.parent = p.pivot
        t.location = (0, 0, R * z)
        t.rotation_euler = (tilt, 0.3 * i, 0.4 * i)
    # twin round buns of pastel swirl with yellow bows
    for s, col in ((-1, (0.4, 0.7, 1.0)), (1, (1.0, 0.45, 0.75))):
        sw = mat(p.name + "_pt%d" % s, col, 0.3, coat=0.5, sss=0.25)
        prim("sphere", p.name + "_bun%d" % s, (s * R * 0.78, R * 0.1, R * 0.82), (0.085, 0.085, 0.085), sw, p.pivot, seg=20)
        prim("sphere", p.name + "_bun2%d" % s, (s * R * 0.78, R * 0.1, R * 1.0), (0.05, 0.05, 0.05), sw, p.pivot, seg=16)
        _bow(p, p.pivot, (s * R * 0.9, -R * 0.2, R * 0.72), (0, 0.2 * s, 0.3 * s), (1.0, 0.9, 0.2), 0.8)
    _eyes_big(p, 1.4)
    _brow(p, 0.5, -0.16)
    _lashes(p, 1.1, 3, 1.1)
    _pink(p, "blush1", -37, -8, (0.05, 0.009, 0.03))
    _pink(p, "blush2", 37, -8, (0.05, 0.009, 0.03))
    _mouth_pink(p)
    warhammer(p, "hammer", (-R * 2.4, -0.05, -0.66), (0, -0.2, 0.0), 0.9)


chars.GLAZE.update({
    "sprinkles": (0.92, 0.86, 0.7),          # matte cream
    "velvet30": (0.5, 0.012, 0.03),          # crimson
    "funfetti30": (0.98, 0.62, 0.78),        # pastel pink
})
chars.SPRINKLE_COLORS.update({
    "sprinkles": [(0.95, 0.15, 0.25), (0.15, 0.55, 0.95), (0.98, 0.8, 0.1), (0.2, 0.8, 0.4), (0.7, 0.2, 0.85), (0.98, 0.45, 0.1)],
    "velvet30": [(0.9, 0.85, 0.8), (0.95, 0.9, 0.88)],
    "funfetti30": [(1.0, 0.2, 0.55), (1.0, 0.9, 0.2), (0.3, 1.0, 0.9), (0.6, 0.3, 1.0), (0.4, 0.9, 0.2)],
})
chars.ACCESSORIES.update({"sprinkles": _sprinkles, "velvet30": _velvet, "funfetti30": _funfetti})


def make_hero(who, loc=(0, 0, 0), yaw=0.0, scale=1.0, seed=1):
    kind = {"sprinkles": "sprinkles", "velvet": "velvet30", "funfetti": "funfetti30"}[who]
    n = {"sprinkles": 70, "velvet": 30, "funfetti": 170}[who]
    p = chars.make_pop(who, kind, loc, yaw=yaw, scale=scale, sprinkles=n, seed=seed)
    chars.eyes_state(p, 1, 1.0)
    return p


# ------------------------------------------------------------ the Sourdough Boys

def _purple_eyes(root, y, z, s=1.0, glow=(0.62, 0.2, 1.0), mean=1.0, spread=0.05):
    dk = mat("vdk", (0.008, 0.006, 0.01), 0.3, coat=0.4)
    eye = mat("veye", (0.35, 0.1, 0.8), 0.3, emit=(0.55, 0.12, 1.0), estr=5.0)
    for sx in (-1, 1):
        prim("sphere", "vEye", (sx * spread * s, y, z), (0.022 * s, 0.01 * s, 0.014 * s), eye, root, seg=10)
        prim("cube", "vBrow", (sx * (spread + 0.004) * s, y - 0.002, z + 0.034 * s), (0.032 * s, 0.008 * s, 0.006 * s), dk, root,
             rot=(0, -0.4 * sx * mean, 0), smooth=False, seg=4)
    prim("sphere", "vMouth", (0.012 * s, y, z - 0.052 * s), (0.02 * s, 0.008 * s, 0.006 * s), dk, root, seg=8, rot=(0, 0.2, 0))


def _flour(root, rnd, pts, size=1.0):
    """Flour dust: pale flattened specks over the crust and a little cloud around the feet."""
    fl = mat("flour", (0.95, 0.93, 0.88), 0.9)
    for (x, y, z) in pts:
        r_ = rnd.uniform(0.006, 0.016) * size
        prim("sphere", "fl", (x, y, z), (r_ * 1.4, r_ * 0.6, r_), fl, root, seg=6)


def make_loaf(name, loc=(0, 0, 0), yaw=0.0, scale=1.0, shape="batard", lean=0.0, seed=1):
    """A crusty sourdough loaf standing upright: golden crust, cream scoring ears, white flour dust,
    glowing purple eyes. shape: batard (tall oval) or boule (round and squat). Root at its foot."""
    rnd = random.Random(seed)
    root = empty(name, loc)
    root.rotation_euler = (lean, 0, yaw)
    root.scale = (scale,) * 3
    crust = mat(name + "_cr", (0.62, 0.3, 0.085), 0.6, bump=0.9, bump_scale=26, sss=0.15)
    dark = mat(name + "_dk", (0.22, 0.09, 0.03), 0.7, bump=0.8, bump_scale=34)
    ear = mat(name + "_ear", (0.92, 0.72, 0.42), 0.5, bump=0.4, bump_scale=60)
    if shape == "boule":
        rx, ry, rz, cz = 0.2, 0.17, 0.26, 0.28
    else:
        rx, ry, rz, cz = 0.14, 0.12, 0.5, 0.52
    prim("sphere", name + "_body", (0, 0, cz), (rx, ry, rz), crust, root, seg=28)
    # a darker baked band at the bottom and a pale scored top
    # scoring: raised cream slashes down the front-right, the classic sourdough ear
    for i in range(4):
        z = cz + rz * (0.1 + 0.2 * i) - rz * 0.4
        a = 0.5
        prim("sphere", name + "_sc%d" % i, (rx * 0.35 + 0.01, -ry * (0.88 - 0.04 * i), z), (0.012, 0.016, rz * 0.22), ear, root,
             seg=8, rot=(0, a, 0))
    # a quiff of crust on the forehead
    prim("sphere", name + "_quiff", (-0.025, -ry * 0.55, cz + rz * 0.96), (rx * 0.65, ry * 0.5, rz * 0.12), dark, root, seg=12, rot=(0.3, -0.35, 0))
    ez = cz + rz * 0.34
    _purple_eyes(root, -ry * 0.93, ez, 1.35 if shape == "boule" else 1.15, mean=1.0, spread=0.052 * (rx / 0.14))
    pts = []
    for _ in range(46):
        th = rnd.uniform(0, 6.28)
        zf = rnd.uniform(-0.2, 0.95)
        rr = math.sqrt(max(0.0, 1 - zf * zf))
        if math.sin(th) < -0.45 and 0.1 < zf < 0.55 and abs(math.cos(th)) < 0.5:
            continue    # keep the face clear
        pts.append((rx * rr * math.cos(th) * 0.99, ry * rr * math.sin(th) * 0.99, cz + rz * zf))
    _flour(root, rnd, pts)
    return root


def make_croissant(name, loc=(0, 0, 0), yaw=0.0, scale=1.0, lean=0.0, seed=1):
    """A dark burnt croissant standing like a crescent: layered ridges, scorched tips, purple glowing eyes."""
    rnd = random.Random(seed)
    root = empty(name, loc)
    root.rotation_euler = (lean, 0, yaw)
    root.scale = (scale,) * 3
    cols = ((0.15, 0.07, 0.025), (0.3, 0.15, 0.05), (0.07, 0.03, 0.015))
    ms = [mat(name + "_c%d" % i, c, 0.55, bump=0.8, bump_scale=40, sss=0.1) for i, c in enumerate(cols)]
    n = 9
    for i in range(n):
        a = math.radians(-60 + i * 120 / (n - 1))
        t = abs(a) / math.radians(60)
        rr = 0.17 * (1 - 0.62 * t * t) + 0.035
        x = 0.5 * math.sin(a)
        z = 0.1 + 0.6 * (math.cos(a) - 0.5) / 0.5
        prim("sphere", name + "_lobe%d" % i, (x, 0, z), (rr * 1.25, rr * 1.2, rr * 1.35), ms[i % 2 if t < 0.8 else 2], root, rot=(0, -a * 0.85, 0), seg=18)
        prim("sphere", name + "_rg%d" % i, (x, -rr * 1.1, z + rr * 0.1), (rr * 0.9, rr * 0.1, rr * 0.2), ms[1], root, rot=(0, -a * 0.85, 0), seg=10)
    _purple_eyes(root, -0.3, 0.7, 2.1, spread=0.062)
    pts = [(rnd.uniform(-0.3, 0.3), -0.17, rnd.uniform(0.35, 0.78)) for _ in range(26)]
    _flour(root, rnd, pts, 0.8)
    return root


def make_band(loc=(0, 0, 0), yaw=0.0, scale=1.0, seed=1):
    """Five Sourdough Boys in a V formation: a boule front-man, batards and burnt croissants."""
    out = []
    spec = (("boule", 0.0, 0.0, 1.5), ("batard", -1.0, 0.6, 1.2), ("croissant", 1.05, 0.6, 0.85),
            ("batard", -2.0, 1.2, 1.1), ("croissant", 2.0, 1.2, 0.8))
    for i, (k, dx, dy, sc) in enumerate(spec):
        pos = (loc[0] + dx * scale, loc[1] + dy * scale, loc[2])
        if k == "croissant":
            r = make_croissant("Band%d" % i, pos, yaw, sc * scale, lean=0.0, seed=seed + i)
        else:
            r = make_loaf("Band%d" % i, pos, yaw, sc * scale, shape=k, lean=0.05 * (i % 2 * 2 - 1), seed=seed + i)
        out.append(r)
    return out


def smoke_bank(name, loc, size, color=(0.3, 0.08, 0.5), emit=0.5, density=0.35, scale=1.4):
    m = C.volume_smoke(name, density, (0.12, 0.08, 0.16), scale, emit=emit, ecolor=color)
    ob = prim("cube", name, loc, size, m, smooth=False)
    ob.visible_shadow = False
    return ob


# ------------------------------------------------------------ the Burnt Bundt in its oven

ORANGE = (1.0, 0.33, 0.04)


def make_oven(loc=(0, 0, 0), scale=1.0):
    """A convection oven seen from the front, door swung open: a steel box with a roaring orange cavity,
    glowing heating elements, a wire rack. Returns the root. Cavity floor at root z=0.9, opening faces -Y."""
    root = empty("Oven", loc)
    root.scale = (scale,) * 3
    steel = mat("OvenSteel", (0.28, 0.29, 0.32), 0.35, metal=1.0)
    inner = mat("OvenInner", (0.05, 0.03, 0.025), 0.6, emit=(1.0, 0.25, 0.04), estr=0.2)
    wall = mat("OvenBack", (0.2, 0.06, 0.02), 0.5, emit=ORANGE, estr=0.7)
    coil = mat("OvenCoil", (1.0, 0.4, 0.1), 0.4, emit=(1.0, 0.45, 0.08), estr=7.0)
    wire = mat("OvenRack", (0.12, 0.1, 0.1), 0.35, metal=1.0)
    W, H, D = 1.7, 1.45, 1.3
    cz = 0.9 + H / 2
    # shell around the cavity: four slabs plus the back wall
    prim("cube", "OvTop", (0, 0, 0.9 + H + 0.1), (W + 0.2, D, 0.1), steel, root, smooth=False)
    prim("cube", "OvBot", (0, 0, 0.8), (W + 0.2, D, 0.1), steel, root, smooth=False)
    for sx in (-1, 1):
        prim("cube", "OvSide", (sx * (W + 0.1), 0, cz), (0.1, D, H / 2 + 0.2), steel, root, smooth=False)
        prim("cube", "OvIn", (sx * (W - 0.01), 0, cz), (0.02, D - 0.05, H / 2), inner, root, smooth=False)
    prim("cube", "OvBack", (0, D - 0.05, cz), (W, 0.05, H / 2), wall, root, smooth=False)
    prim("cube", "OvFloor", (0, 0, 0.91), (W, D - 0.05, 0.02), inner, root, smooth=False)
    # heating elements, top and bottom
    for z in (0.95, 0.9 + H - 0.06):
        for k in range(4):
            prim("cyl", "Coil", (0, -0.7 + k * 0.45, z), (0.022, 0.022, W - 0.05), coil, root, seg=8, rot=(0, math.pi / 2, 0))
    # rack
    for k in range(9):
        prim("cyl", "Rack", (-W + 0.15 + k * (2 * W - 0.3) / 8, 0, 1.18), (0.008, 0.008, D - 0.1), wire, root, seg=6, rot=(math.pi / 2, 0, 0))
    for y in (-0.8, -0.2, 0.4, 1.0):
        prim("cyl", "RackX", (0, y, 1.175), (0.008, 0.008, W), wire, root, seg=6, rot=(0, math.pi / 2, 0))
    # the door, swung down below the opening, a hot orange line on its inside
    prim("cube", "OvDoor", (0, -D - 0.5, 0.55), (W + 0.2, 0.55, 0.05), steel, root, rot=(0.3, 0, 0), smooth=False)
    # light spilling out of the cavity
    L = C.point("OvenLight", (0, -0.4, 1.7), 250 * scale, (1.0, 0.4, 0.08), radius=0.3)
    L.parent = root
    return root


def make_bundt(name="Bundt", loc=(0, 0, 0), scale=1.0, tilt=1.1):
    """The Burnt Bundt: a charred black ring cake with deep flutes and cracks glowing orange, molten dark
    chocolate dripping, two jagged glowing orange eyes inside the hollow of the ring. The ring is tilted
    toward the camera by `tilt` radians so the hollow faces us. Root at the base of the cake."""
    root = empty(name, loc)
    root.scale = (scale,) * 3
    pv = empty(name + "_tilt", (0, 0, 0.32), root)
    pv.rotation_euler = (tilt, 0, 0)
    seg, ring = 72, 24
    major, minor = 0.56, 0.26
    verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        fl = 1 + 0.1 * math.cos(16 * a)
        for j in range(ring):
            b = 2 * math.pi * j / ring
            rr = minor * fl
            x = (major + rr * math.cos(b)) * math.cos(a)
            y = (major + rr * math.cos(b)) * math.sin(a)
            z = rr * math.sin(b) * 1.1
            verts.append((x, y, z))
    for i in range(seg):
        for j in range(ring):
            a, b = i * ring + j, i * ring + (j + 1) % ring
            c, d = ((i + 1) % seg) * ring + (j + 1) % ring, ((i + 1) % seg) * ring + j
            faces.append((a, b, c, d))
    skin = lava_mat(name + "_skin", (0.012, 0.008, 0.007), ORANGE, scale=4.0, strength=3.5, rough=0.55)
    cake = mesh_obj(name + "_cake", verts, faces, skin, True)
    cake.parent = pv
    # molten chocolate magma pooled on the crown and dripping
    lav = mat(name + "_lava", (0.05, 0.016, 0.007), 0.1, emit=(1.0, 0.2, 0.03), estr=0.9, coat=1.0)
    rnd = random.Random(11)
    cr = _torus(name + "_crown", major, 0.09, lav, seg=48, ring=10)
    cr.parent = pv
    cr.location = (0, 0, minor * 1.1 * 0.8)
    for i in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        ln = rnd.uniform(0.08, 0.22)
        rad = rnd.choice((major + 0.28, major - 0.26))
        prim("sphere", name + "_dr%d" % i, (math.cos(a) * rad, math.sin(a) * rad, 0.2 - ln * 0.55),
             (0.03, 0.03, ln), lav, pv, seg=10)
    # the hollow: a dark core with two glowing eyes looking out of it
    void = mat(name + "_void", (0.004, 0.003, 0.003), 0.8)
    prim("cyl", name + "_core", (0, 0, -0.12), (0.31, 0.31, 0.16), void, pv, seg=32)
    eye = mat(name + "_eye", (1, 0.5, 0.1), 0.3, emit=(1.0, 0.45, 0.06), estr=60.0)
    for s in (-1, 1):
        prim("sphere", name + "_e%d" % s, (s * 0.13, 0.03, 0.06), (0.09, 0.034, 0.022), eye, pv, seg=12, rot=(0, 0, s * 0.55))
    lt = point(name + "_eyelight", (0, -0.5, 0.9), 160 * scale, (1.0, 0.45, 0.1), radius=0.1, shadow=False)
    lt.parent = root
    # smoke curling out of the hole
    return root
