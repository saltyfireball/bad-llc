"""The 30 s cut (BAD-931): shot order, durations and where each voice line starts.

Seconds at 24 fps, chained from the durations. Shared by the Blender shot
builders (lip flaps), edit30.py and the audio (score30.py, mix30.py). Follows
the scene-by-scene script in BIBLE.md.
"""

FPS = 24

# (name, seconds). "m_*" are the 1 s action-montage cuts; "t_*" are cards built in edit30.py.
SEQ = [
    ("t_summer", 2.6),                    # 1 the hook: black, COMING SUMMER 2029
    ("reveal", 6.5),                      # 2 burning city, push in on Sprinkles
    ("pep", 6.2),                         # 3 the pep talk, music dead
    ("m_hop", 1.0), ("m_fork", 1.1), ("t_mercy", 0.6),
    ("m_slice", 1.1), ("m_hammer", 1.0), ("m_band", 1.2), ("t_crumbs", 0.6),
    ("m_sword", 0.8),                     # 4 the action montage (7.4 s)
    ("climax", 2.8),                      # 5 the leap at the oven
    ("title", 2.6),                       # 6 the title card
    ("stinger", 6.2),                     # 7 the stinger
]

# (shot, line id, offset into the shot in seconds)
VO = [
    ("reveal", "n01", 1.0), ("reveal", "n02", 3.4),
    ("pep", "s01", 0.5), ("pep", "v01", 2.7), ("pep", "s02", 4.5),
    ("stinger", "f01", 0.6), ("stinger", "s03", 2.7),
]

START, DUR = {}, {}
_t = 0.0
for _n, _d in SEQ:
    START[_n] = _t
    DUR[_n] = _d
    _t += _d
TOTAL = _t

# seconds of each processed VO line (tools/trailer_audio/vo30/index.json)
LINE_DUR = {"n01": 1.763, "n02": 2.9, "s01": 1.705, "v01": 1.313, "s02": 1.38, "f01": 1.425, "s03": 3.192}


def frames(name):
    return int(round(DUR[name] * FPS))


def lines(name):
    return [(i, o) for s, i, o in VO if s == name]


def line_dur(i):
    return LINE_DUR[i]
