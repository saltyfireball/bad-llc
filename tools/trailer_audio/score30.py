"""The 30 s trailer's score and sound design (BAD-931), after BIBLE.md.

Synthesized in code with the instruments of score.py (no samples, nothing downloaded). Cues
come from tools/trailer/timeline30.py. The bible's rule: contrast is everything. The music is
cut completely dead before each spoken line and slammed back in after it.

  ~/.venvs/claude/bin/python tools/trailer_audio/score30.py [out.wav]

Writes a 48 kHz stereo wav of the trailer (without the voices; mix30.py lays them on top).
"""
import os
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "trailer"))
sys.path.insert(0, HERE)
import timeline30 as T  # noqa: E402
import score as S0  # noqa: E402  (the instruments; its buses and length are re-made for this cut)

SR = S0.SR
TOTAL = T.TOTAL + 1.0
S0.N = N = int(TOTAL * SR)
for _n in ("MUSIC", "SFX", "AMB", "HITS"):
    setattr(S0, _n, S0.Bus())
MUSIC, SFX, AMB, HITS = S0.MUSIC, S0.SFX, S0.AMB, S0.HITS
tt, lp, hp, bp, noise = S0.tt, S0.lp, S0.hp, S0.bp, S0.noise


def at(shot, off=0.0):
    return T.START[shot] + off


def siren(dur, vel=0.2, base=640.0, span=420.0, period=2.6):
    """A far-off two-tone city siren: a slow wail, band-limited, dull."""
    t = tt(dur)
    f = base + span * (0.5 + 0.5 * np.sin(2 * np.pi * t / period))
    ph = np.cumsum(f) / SR * 2 * np.pi
    x = sum(np.sin(h * ph) / h for h in (1, 2, 3))
    e = np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 1.5)
    return lp(x, 2200) * e * vel


def ding(vel=0.6):
    """A toaster-oven DING: one clean bell strike with a little spring in it."""
    t = tt(2.4)
    x = np.zeros_like(t)
    for m, a, d in ((1.0, 1.0, 2.2), (2.76, 0.45, 4.0), (5.4, 0.2, 7.0)):
        x += a * np.sin(2 * np.pi * 2350 * m * t) * np.exp(-t * d)
    x += hp(noise(2.4), 4000) * np.exp(-t * 120) * 0.25
    x *= np.minimum(1, t * 3000)
    return x * vel * 0.6


def shing(vel=0.4):
    t = tt(0.45)
    return hp(noise(0.45), 3500) * np.exp(-t * 9) * np.minimum(1, t * 500) * vel


def bonk(vel=0.7):
    """A wooden cartoon bonk: a short hollow knock with a little pitch drop."""
    t = tt(0.35)
    f = 330 * (1 - 0.35 * np.minimum(1, t * 12))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16) + 0.5 * np.sin(2 * np.pi * 2.3 * 330 * t) * np.exp(-t * 30)
    x += lp(noise(0.35), 1800) * np.exp(-t * 70) * 0.6
    return x * vel


def squeak(vel=0.3, f0=1500, f1=2500, dur=0.14):
    t = tt(dur)
    f = f0 + (f1 - f0) * t / dur
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.minimum(1, t / dur)) * vel


def slide_down(vel=0.3, dur=0.55, f0=1500, f1=260):
    """A slide whistle falling."""
    t = tt(dur)
    f = f0 * (f1 / f0) ** (t / dur)
    ph = np.cumsum(f) / SR * 2 * np.pi
    x = np.sin(ph) + 0.25 * np.sin(2 * ph)
    return x * np.minimum(1, t * 60) * np.minimum(1, (dur - t) * 30) * vel * 0.6


def tink(vel=0.3):
    t = tt(0.5)
    return (np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 14) + 0.4 * np.sin(2 * np.pi * 5100 * t) * np.exp(-t * 20)) * vel


def build():
    # --- 1 the hook: black, a bass rumble, sirens; then a tiny silly tink with the footnote -------
    AMB.add(S0.drone(34.0, 8.0, 0.55, 0.3), at("t_summer", 0.0), 1.0, 0)
    AMB.add(S0.drone(51.0, 8.0, 0.25, 0.4), at("t_summer", 0.0), 1.0, 0)
    HITS.add(S0.boom_sfx(2.8, 0.55, 34.0), at("t_summer", 0.35), 1.0, 0)
    for k, (st, pan) in enumerate(((0.2, -0.6), (1.1, 0.5))):
        SFX.add(siren(4.5, 0.16, 600 + 70 * k, 380, 2.4 + 0.4 * k), at("t_summer", st), 1.0, pan)
    AMB.add(S0.fire(8.0, 0.22), at("t_summer", 0.0), 1.0, 0)
    SFX.add(tink(0.35), at("t_summer", 1.62), 1.0, 0.2)
    # --- 2 the reveal: straight. Strings, ash wind, a hit between the narrator's two lines; then a tink -
    r0 = at("reveal")
    for i, m in enumerate((33, 40, 45)):
        MUSIC.add(S0.strings(m, 5.5, 0.2, 0.3, slow=0.9), r0 + 0.1, 1.0, (-0.4, 0.0, 0.4)[i])
    MUSIC.add(S0.riser(1.7, 0.3, 150, 4500), r0 + 0.05, 1.0, 0)
    HITS.add(S0.braam(1.4, 43.65, 0.85), r0 + 1.76, 1.0, 0)          # lands in the gap between the two narrator lines
    AMB.add(S0.wind(5.8, 0.25), r0, 1.0, 0.2)
    SFX.add(tink(0.5), at("reveal", 5.35), 1.0, 0.1)                   # one sprinkle drops off Sprinkles
    # --- 3 the pep talk: the music is gone. A tick of fire; the swarm's leader tips over ------------
    p0 = at("pep")
    AMB.add(S0.candle(T.DUR["pep"], 0.06), p0, 1.0, 0)
    SFX.add(S0.thud(0.35, 50), at("pep", 6.84), 1.0, 0.1)
    SFX.add(slide_down(0.12, 0.5), at("pep", 6.35), 1.0, 0.1)
    # --- 4 the action montage: the beat slams back in -----------------------------------------------
    m0 = at("m_hop")
    HITS.add(S0.braam(1.8, 43.65, 0.9), m0, 1.0, 0)
    HITS.add(S0.taiko(1.0), m0, 1.0, 0)
    S0.hook(m0, bars=4, power=1.2, perc=True, choir_on=True)
    for k in range(int((at("climax") - m0) / 0.5)):
        HITS.add(S0.thud(0.5, 52), m0 + k * 0.5, 1.0, 0)
    HITS.add(S0.riser(at("climax") - at("m_sword", 0.2), 0.55, 200, 9000), at("m_sword", 0.2), 1.0, 0)
    for st in (0.15, 0.4, 0.65):                                       # three stiff hops: boing, boing, boing
        SFX.add(S0.boing(0.4), at("m_hop", st), 1.0, -0.2)
        SFX.add(S0.thud(0.35, 60), at("m_hop", st + 0.14), 1.0, 0.1)
    SFX.add(S0.whoosh(0.35, 0.4, False), at("m_fork", 0.08), 1.0, 0)
    SFX.add(S0.clang(0.7), at("m_fork", 0.34), 1.0, 0.1)
    SFX.add(S0.twang(0.55), at("m_fork", 0.4), 1.0, 0.1)               # the fork wobbles: boiiing
    HITS.add(S0.boom_sfx(1.2, 0.6, 48), at("m_fork", 0.34), 1.0, 0)
    HITS.add(S0.hit_small(0.8), at("t_mercy"), 1.0, 0)
    SFX.add(shing(0.55), at("m_slice", 0.4), 1.0, 0.2)
    SFX.add(squeak(0.35, 1400, 2600), at("m_slice", 0.62), 1.0, 0.1)    # the marshmallow slides off: squeak
    SFX.add(bonk(0.9), at("m_hammer", 0.46), 1.0, 0)                    # BONK
    SFX.add(squeak(0.4, 2400, 900, 0.2), at("m_hammer", 0.52), 1.0, 0)
    HITS.add(S0.boom_sfx(0.9, 0.6, 55), at("m_hammer", 0.46), 1.0, 0)
    SFX.add(S0.twang(0.3), at("m_band", 0.4), 1.0, 0)
    HITS.add(S0.hit_small(0.55), at("m_band", 0.4), 1.0, 0)
    SFX.add(slide_down(0.3, 0.6), at("m_band", 0.76), 1.0, 0.2)         # one of them tips over
    SFX.add(S0.thud(0.5, 55), at("m_band", 1.0), 1.0, 0.2)
    HITS.add(S0.hit_small(0.8), at("t_crumbs"), 1.0, 0)
    SFX.add(shing(0.55), at("m_sword", 0.36), 1.0, -0.2)
    SFX.add(S0.thud(0.3, 90), at("m_sword", 0.62), 1.0, 0.2)            # the top half lands and keeps posing
    # --- 5 the climax: loudest peak, then dead ------------------------------------------------------
    c0 = at("climax")
    HITS.add(S0.braam(2.6, 43.65, 1.0), c0, 1.0, 0)
    HITS.add(S0.boom_sfx(2.2, 1.0, 38), c0, 1.0, 0)
    for k in range(4):
        HITS.add(S0.taiko(1.0, 55 - k), c0 + 0.25 + k * 0.5, 1.0, 0)
    AMB.add(S0.fire(T.DUR["climax"], 0.5), c0, 1.0, 0)
    # --- 6 the title: DING ------------------------------------------------------------------------
    SFX.add(ding(0.9), at("title", 0.17), 1.0, 0)
    # --- 7 the stinger: a single soft piano note; then the hop-off, boing, boing, a tiny far thud -----
    st0 = at("stinger")
    MUSIC.add(S0.piano(60, 6.0, 0.5), st0 + 0.05, 1.0, 0.1)
    AMB.add(S0.candle(T.DUR["stinger"], 0.05), st0, 1.0, 0)
    h0 = T.STING_CUTS[1] + 0.2
    for k in range(4):
        SFX.add(S0.boing(0.25), at("stinger", h0 + 0.25 + k * 0.5), 1.0, 0.2 + 0.1 * k)
    SFX.add(slide_down(0.2, 0.7, 1100, 200), at("stinger", h0 + 2.2), 1.0, 0.3)
    SFX.add(S0.thud(0.2, 45), at("stinger", T.DUR["stinger"] - 0.3), 1.0, 0.3)


def gates(bus, lines_only=False):
    """The music stops dead: before each spoken line and wherever the bible says silence."""
    def gate(t_from, t_to, fade=0.012):
        i, j = int(t_from * SR), int(t_to * SR)
        g = np.ones(N, dtype=np.float32)
        g[i:j] = 0
        k = int(fade * SR)
        if i - k >= 0:
            g[i - k:i] = np.linspace(1, 0, k)
        if j + k < N:
            g[j:j + k] = np.linspace(0, 1, k)
        bus.l *= g
        bus.r *= g
    # the bible's rule: music dead before every spoken line (0.3 s ahead), back after it
    for shot, lid, off in T.VO:
        t = at(shot, off)
        gate(t - 0.3, t + T.line_dur(lid) + 0.05)
    if lines_only:
        return
    # scene 2 -> 3: the narrator ends, the world goes silent through the whole pep talk
    gate(at("reveal", T.DUR["reveal"]) - 0.02, at("m_hop") - 0.0)
    # the climax peak, then instant silence until the stinger's piano
    gate(at("climax", T.DUR["climax"]) - 0.0, at("stinger", 0.1))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "score30.wav")
    build()
    S0.reverb(MUSIC, 3.0, 0.4)
    S0.reverb(HITS, 3.4, 0.4, 0.3)
    S0.reverb(SFX, 1.2, 0.2)
    S0.reverb(AMB, 2.4, 0.3)
    for bus in (MUSIC, HITS):
        gates(bus)
    # the silence is real: the ambience and sirens stop with the music for the pep talk and the cut to black
    for bus in (AMB, SFX):
        gates(bus, lines_only=True)
    for bus, k in ((MUSIC, 0.7), (AMB, 0.5), (HITS, 0.4), (SFX, 0.3)):
        bus.l = (bus.l - k * lp(bus.l, 140, 2)).astype(np.float32)
        bus.r = (bus.r - k * lp(bus.r, 140, 2)).astype(np.float32)
    # ambience and sirens fall away for the pep talk too
    g = np.ones(N, dtype=np.float32)
    i, j = int(at("reveal", T.DUR["reveal"] - 0.1) * SR), int(at("m_hop") * SR)
    g[i:j] = 0.0
    ramp = int(0.05 * SR)
    g[i - ramp:i] = np.linspace(1, 0, ramp)
    i2, j2 = int(at("title", 0.0) * SR), int(at("title", 0.0) * SR)
    L = MUSIC.l * 0.55 + HITS.l * 0.8 + SFX.l * 0.8 + AMB.l * 0.7 * g
    R = MUSIC.r * 0.55 + HITS.r * 0.8 + SFX.r * 0.8 + AMB.r * 0.7 * g
    # a breath of room tone survives in the pep talk so the silence is not digital
    rt = (S0.lp(noise(TOTAL), 300) * 0.0035).astype(np.float32)
    rt_g = np.zeros(N, dtype=np.float32)
    rt_g[int(at("pep") * SR):int(at("m_hop") * SR)] = 1.0
    L += rt * rt_g
    R += rt * rt_g
    st = np.stack([L, R], 1)
    st = np.tanh(st * 1.1) / np.tanh(1.1)
    st *= 0.9 / max(np.max(np.abs(st)), 1e-6)
    pcm = (st * 32767).astype("<i2")
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", out, round(N / SR, 1), "s")


if __name__ == "__main__":
    main()
