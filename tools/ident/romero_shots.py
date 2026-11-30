# Executed by romero_render.py (shares its globals). Shots for BAD-1197:
# turnaround sheet, hero, poses (neutral / wave / faint) and the avatar;
# "close" (BAD-1278) adds three head close-ups for review only.
W, H = 720, 900
what = [a for a in argv if a in ("turn", "hero", "poses", "avatar", "close")] or ["turn", "hero", "poses", "avatar"]

if "turn" in what:
    pose("neutral")
    tiles = []
    # BAD-1278: the model turns under a fixed camera and lights, so every
    # panel is lit alike (the camera used to orbit, leaving the front and
    # the back 3/4 in shadow). Same views as before.
    aim(Vector((0.0, -1.0, 0.17)), (0.0, 0.0, 0.15), 70)
    for i, deg in enumerate((0, 45, 90, 180, 270, 315)):
        # 0 side (faces left), 45 front 3/4, 90 front, 180 other side, 270 back, 315 back 3/4
        root.rotation_euler = (0.0, 0.0, math.radians(deg))
        tiles.append(shot("turn_%d.png" % i, (W, H)))
    root.rotation_euler = (0.0, 0.0, 0.0)
    C.sheet(tiles, 3, os.path.join(OUT, "romero_turnaround_raw.png"))

if "hero" in what:
    pose("neutral")
    aim((-0.80, -0.72, 0.24), (-0.01, 0.0, 0.14), 75)
    shot("romero_hero.png", (1600, 1200))

if "poses" in what:
    tiles = []
    for nm in ("neutral", "wave", "faint"):
        pose(nm)
        if nm == "faint":
            aim((-0.70, -0.80, 0.36), (0.03, 0.0, 0.05), 70)
        else:
            aim((-0.55, -0.72, 0.21), (0.0, 0.0, 0.15), 70)
        tiles.append(shot("romero_pose_%s.png" % nm, (W, H)))
    C.sheet(tiles, 3, os.path.join(OUT, "romero_poses_raw.png"))

if "avatar" in what:
    pose("neutral")
    # square face crop: head fills the frame, looking a little toward camera
    aim((-0.55, -0.17, 0.226), (-0.045, 0.0, 0.216), 105)
    shot("romero_avatar.png", (1024, 1024))

if "close" in what:
    # BAD-1278 review close-ups (not for the site; only on request):
    # back of the head, the neck from the side, the eyes from the front.
    # Like the turnaround, the model turns under the fixed camera side.
    pose("neutral")
    for name, deg, eye, tgt, lens in (
            ("back", 250, (0.16, -0.50, 0.27), (0.0, 0.0, 0.19), 100),
            ("neck", 0, (0.03, -0.60, 0.175), (0.005, 0.0, 0.168), 120),
            ("eyes", 90, (0.0, -0.60, 0.215), (0.0, -0.04, 0.207), 150)):
        root.rotation_euler = (0.0, 0.0, math.radians(deg))
        aim(eye, tgt, lens)
        shot("romero_close_%s.png" % name, (1200, 1200))
    root.rotation_euler = (0.0, 0.0, 0.0)
