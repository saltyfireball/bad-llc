"""The 30 s cut (BAD-931): shot order, durations and where each voice line starts.

Seconds at 24 fps, chained from the durations. Shared by the Blender shot
builders (lip flaps), edit30.py and the audio (score30.py, mix30.py). Follows
the scene-by-scene script in BIBLE.md.
"""

FPS = 24

# (name, seconds). "m_*" are the 1 s action-montage cuts; "t_*" are cards built in edit30.py.
SEQ = [
    ("t_summer", 2.4),                    # 1 the hook: black, COMING SUMMER 2029
    ("reveal", 5.8),                      # 2 burning city, push in on Sprinkles
    ("pep", 10.3),                        # 3 the pep talk, music dead, a beat before every line
    ("m_hop", 0.9), ("m_fork", 0.9), ("t_mercy", 0.45),
    ("m_slice", 1.0), ("m_hammer", 0.9), ("m_band", 1.0), ("t_crumbs", 0.45),
    ("m_sword", 0.8),                     # 4 the action montage (6.4 s)
    ("climax", 2.4),                      # 5 the leap at the oven
    ("title", 2.0),                       # 6 the title card
    ("stinger", 8.4),                     # 7 the stinger
]

# (shot, line id, offset into the shot in seconds)
VO = [
    ("reveal", "n01", 0.4), ("reveal", "n02", 2.5),
    ("pep", "s01", 1.8), ("pep", "v01", 4.1), ("pep", "s02", 7.3),
    ("stinger", "f01", 0.5), ("stinger", "s03", 3.5),
]

# pep camera cuts (seconds into the shot): wide, Sprinkles, Velvet, wide beat, Sprinkles
PEP_CUTS = [1.4, 3.7, 6.2, 7.0]
# stinger cuts: Funfetti, Sprinkles, the hop-off
STING_CUTS = [3.3, 6.6]

START, DUR = {}, {}
_t = 0.0
for _n, _d in SEQ:
    START[_n] = _t
    DUR[_n] = _d
    _t += _d
TOTAL = _t

# seconds of each processed VO line (tools/trailer_audio/vo30/index.json)
LINE_DUR = {"n01": 1.333, "n02": 2.582, "s01": 1.552, "v01": 1.727, "s02": 2.873, "f01": 2.603, "s03": 3.119}


def frames(name):
    return int(round(DUR[name] * FPS))


def lines(name):
    return [(i, o) for s, i, o in VO if s == name]


def line_dur(i):
    return LINE_DUR[i]
