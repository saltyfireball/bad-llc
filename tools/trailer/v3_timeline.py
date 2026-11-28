"""The v3 cut (BAD-957): shot order and where every voice line starts, from DIRECTION-v3.md.

Seconds at 24 fps. Absolute times from the direction: hook 0:00, reveal 0:03, pep talk 0:08 (music dead),
montage 0:14, climax 0:21, title 0:24, stinger 0:27. Voice lines start where the script says (+/-0.1 s).
"""

FPS = 24

SEQ = [
    ("t_hook", 3.0),                       # 1 COMING SUMMER 2029, black, sub-bass and sirens
    ("reveal", 5.0),                       # 2 dolly zoom on Sprinkles, the narrator
    ("pep", 6.0),                          # 3 the pep talk, music dead at 0:08
    ("m_hop", 1.5), ("m_slice", 1.5), ("m_hammer", 1.5), ("m_band", 1.5),   # 4A-4D
    ("t_mercy", 1.0),                      # 4E NO MERCY. NO CRUMBS.
    ("climax", 3.0),                       # 5 the leap at the oven, cut to silence at 0:24
    ("title", 3.0),                        # 6 the title, DING at 0:24.5
    ("stinger", 4.55),                     # 7 piano note 0:27, Funfetti, Sprinkles, cut to black on "back"
    ("t_black", 0.3),
]

# (shot, line id, offset into the shot in seconds)
VO = [
    ("reveal", "n01", 0.5), ("reveal", "n02", 2.28),
    ("pep", "s01", 0.5), ("pep", "v01", 2.5), ("pep", "s02", 4.3),
    ("stinger", "f01", 0.5), ("stinger", "s03", 2.5),
]

# pep talk cuts (seconds into the shot): wide, Sprinkles, wide (silent beat), Velvet, Funfetti, Sprinkles
PEP_CUTS = [0.4, 1.9, 2.4, 4.1, 4.3]
# stinger cuts: Funfetti close-up, then the reverse on Sprinkles
STING_CUTS = [2.35]

# where the music is allowed to be dead: (start s, end s). Everywhere else it must keep playing.
SILENCES = [(8.0, 14.0), (24.0, 27.0)]

START, DUR = {}, {}
_t = 0.0
for _n, _d in SEQ:
    START[_n] = _t
    DUR[_n] = _d
    _t += _d
TOTAL = _t

# seconds of each processed VO line (tools/trailer_audio/vo3/index.json)
LINE_DUR = {"n01": 1.275, "n02": 2.62, "s01": 1.1, "v01": 1.429, "s02": 1.302, "f01": 1.58, "s03": 2.031}


def frames(name):
    return int(round(DUR[name] * FPS))


def lines(name):
    return [(i, o) for s, i, o in VO if s == name]


def line_dur(i):
    return LINE_DUR[i]


def line_start(i):
    for s, l, o in VO:
        if l == i:
            return START[s] + o
