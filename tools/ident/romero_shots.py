# Executed by romero_render.py (shares its globals). Shots for BAD-1197:
# turnaround sheet, hero, poses (neutral / wave / faint) and the avatar.
W, H = 720, 900
what = [a for a in argv if a in ("turn", "hero", "poses", "avatar")] or ["turn", "hero", "poses", "avatar"]

if "turn" in what:
    pose("neutral")
    tiles = []
    for i, deg in enumerate((0, 45, 90, 180, 270, 315)):
        # 0 side (faces left), 45 front 3/4, 90 front, 180 other side, 270 back, 315 back 3/4
        a = math.radians(deg)
        loc = Vector((-math.sin(a) * 1.0, -math.cos(a) * 1.0, 0.17))
        aim(loc, (0.0, 0.0, 0.15), 70)
        tiles.append(shot("turn_%d.png" % i, (W, H)))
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
