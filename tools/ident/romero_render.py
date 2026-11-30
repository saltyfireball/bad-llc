"""Romero renders (BAD-1197): turnaround, hero, poses, avatar.

Opens tools/ident/characters.blend (build it first with characters.py).

    blender -b --factory-startup -P tools/ident/romero_render.py -- --quick
    blender -b --factory-startup -P tools/ident/romero_render.py -- --all [--cycles]
    kif-render tools/ident/characters.blend tools/ident/romero_render.py -- all cycles

Writes to tools/ident/out/characters/ (or $BLENDER_JOB_OUT on kif).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(os.path.join(HERE, "characters.py")):   # kif runs a copy of this file
    HERE = os.path.dirname(os.path.abspath(bpy.data.filepath))
sys.path.insert(0, HERE)
import characters as C  # noqa: E402  (main() is guarded, importing only defines)

OUT = os.environ.get("BLENDER_JOB_OUT") or os.path.join(HERE, "out", "characters")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CYCLES = "--cycles" in argv or "cycles" in argv
SAMPLES = 96 if CYCLES else 32

if not bpy.data.objects.get("ROMERO_ROOT"):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "characters.blend"))
sc = bpy.context.scene
root = bpy.data.objects["ROMERO_ROOT"]
for n in ("RAVEN_ROOT", "CAT_ROOT"):
    if bpy.data.objects.get(n):
        bpy.data.objects[n].location = (0, 80, 0)
root.location = (0, 0, 0)
os.makedirs(OUT, exist_ok=True)

if CYCLES:
    sc.render.engine = "CYCLES"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
else:
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = SAMPLES
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"

# set: dark studio, like the raven's, with a soft floor disc
world = bpy.data.worlds.new("romero")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.020, 0.020, 0.028, 1)
bg.inputs["Strength"].default_value = 1.0
rc = bpy.data.collections.new("ROMERO_REVIEW")
sc.collection.children.link(rc)
floor = C.make_mesh("rr_floor", C.single(C.ellipsoid((0, 0, -0.01), (3, 3, 0.01), seg=48, rings=4)),
                    [C.material("rr_floor", (0.035, 0.035, 0.045, 1), rough=0.8)], rc, subsurf=0)


def light(name, kind, loc, energy, color, size=0.4, aim=(0, 0, 0.15)):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    lo = bpy.data.objects.new(name, ld)
    rc.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


light("key", "AREA", (-0.7, -0.9, 0.8), 38.0, (1.0, 0.86, 0.72), size=0.7)
light("rim", "AREA", (0.8, 0.7, 0.6), 30.0, (0.62, 0.72, 1.0), size=0.5)
light("fill", "AREA", (-0.8, 0.7, 0.35), 8.0, (0.8, 0.82, 0.95), size=1.0)

cam_d = bpy.data.cameras.new("rr_cam")
cam_d.lens = 70
cam = bpy.data.objects.new("rr_cam", cam_d)
rc.objects.link(cam)
sc.camera = cam


def aim(loc, target, lens=70):
    cam_d.lens = lens
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def shot(name, res=(900, 1125)):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    return sc.render.filepath


def pose(name):
    C.romero_pose(root, name)
    bpy.context.view_layer.update()


def orbit(deg, dist=0.95, h=0.17, tz=0.15):
    a = math.radians(deg)
    # 0 = side view from -Y; positive swings toward the front (-X)
    loc = Vector((-math.sin(a) * dist, -math.cos(a) * dist, h))
    aim(loc, (0.0, 0.0, tz))


if "--quick" in argv:
    pose("neutral")
    orbit(30)
    shot("romero_quick.png", (900, 1125))
    sys.exit(0)

exec(open(next((a.split("=", 1)[1] for a in argv if a.startswith("--script=")),
                os.path.join(HERE, "romero_shots.py"))).read())
