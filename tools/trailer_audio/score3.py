"""The 30 s trailer's score and sound design (BAD-931), after BIBLE.md.

Synthesized in code with the instruments of score.py (no samples, nothing downloaded). Cues
come from tools/trailer/timeline30.py. The bible's rule: contrast is everything. The music is
cut completely dead before each spoken line and slammed back in after it.

  ~/.venvs/claude/bin/python tools/trailer_audio/score3.py [out.wav]

Writes a 48 kHz stereo wav of the trailer (without the voices; mix30.py lays them on top).
"""
import os
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "trailer"))
sys.path.insert(0, HERE)
import v3_timeline as T  # noqa: E402
import score as S0  # noqa: E402  (the instruments; its buses and length are re-made for this cut)

SR = S0.SR
TOTAL = T.TOTAL + 0.5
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
    # --- 1 the hook: black, deep sub-bass rumble and distant city sirens, no dialogue ---------------
    AMB.add(S0.drone(34.0, 8.0, 0.7, 0.3), at("t_hook", 0.0), 1.0, 0)
    AMB.add(S0.drone(51.0, 8.0, 0.25, 0.4), at("t_hook", 0.0), 1.0, 0)
    HITS.add(S0.boom_sfx(2.8, 0.6, 34.0), at("t_hook", 0.35), 1.0, 0)
    for k, (st, pan) in enumerate(((0.2, -0.6), (1.1, 0.5))):
        SFX.add(siren(4.5, 0.16, 600 + 70 * k, 380, 2.4 + 0.4 * k), at("t_hook", st), 1.0, pan)
    # --- 2 the reveal: the music keeps playing under the narrator; a hit lands in his pause ----------
    r0 = at("reveal")
    for i, m in enumerate((33, 40, 45)):
        MUSIC.add(S0.strings(m, 5.4, 0.3, 0.3, slow=0.9), r0 + 0.1, 1.0, (-0.4, 0.0, 0.4)[i])
    MUSIC.add(S0.riser(1.7, 0.3, 150, 4500), r0 + 0.05, 1.0, 0)
    HITS.add(S0.braam(1.4, 43.65, 0.7), r0 + 1.9, 1.0, 0)
    AMB.add(S0.wind(5.0, 0.25), r0, 1.0, 0.2)
    # --- 3 the pep talk (0:08-0:14): dead silence, a breath of room tone (added in main) -------------
    # --- 4 the action montage: K-pop beat fused with metal guitars drops at 0:14 and builds ----------
    m0 = at("m_hop")
    HITS.add(S0.braam(1.8, 43.65, 0.9), m0, 1.0, 0)
    HITS.add(S0.taiko(1.0), m0, 1.0, 0)
    S0.hook(m0, bars=4, power=1.3, perc=True, choir_on=True)
    for k in range(int((at("climax") - m0) / 0.5)):
        HITS.add(S0.thud(0.5, 52), m0 + k * 0.5, 1.0, 0)
    HITS.add(S0.riser(at("climax") - at("m_slice"), 0.6, 200, 9000), at("m_slice"), 1.0, 0)
    for st in (0.1, 0.35, 0.6, 0.85, 1.1):
        SFX.add(S0.boing(0.3), at("m_hop", st), 1.0, -0.2)
        SFX.add(S0.thud(0.35, 60), at("m_hop", st + 0.12), 1.0, 0.1)
    for k in range(6):
        SFX.add(shing(0.5), at("m_slice", 0.12 + 0.2 * k), 1.0, -0.3 + 0.12 * k)
    SFX.add(S0.clang(0.5), at("m_slice", 0.3), 1.0, 0.1)
    SFX.add(S0.whoosh(0.9, 0.5, False), at("m_hammer", 0.3), 1.0, 0)
    HITS.add(S0.boom_sfx(1.2, 0.9, 50), at("m_hammer", 0.85), 1.0, 0)
    SFX.add(S0.clang(0.9), at("m_hammer", 0.85), 1.0, 0)
    HITS.add(S0.hit_small(0.7), at("m_band", 0.05), 1.0, 0)
    HITS.add(S0.hit_small(1.0), at("t_mercy"), 1.0, 0)
    # --- 5 the climax: the loudest peak, then total silence right before impact at 0:24 --------------
    c0 = at("climax")
    HITS.add(S0.braam(2.6, 43.65, 1.0), c0, 1.0, 0)
    HITS.add(S0.boom_sfx(2.2, 1.0, 38), c0, 1.0, 0)
    for k in range(5):
        HITS.add(S0.taiko(1.0, 55 - k), c0 + 0.25 + k * 0.5, 1.0, 0)
    AMB.add(S0.fire(T.DUR["climax"], 0.5), c0, 1.0, 0)
    # --- 6 the title: a single sharp toaster-oven DING at 0:24.5, echoing into silence --------------
    SFX.add(ding(0.9), 24.5, 1.0, 0)
    # --- 7 the stinger: one melancholic high piano note at 0:27 --------------------------------------
    st0 = at("stinger")
    MUSIC.add(S0.piano(72, 6.0, 0.5), st0, 1.0, 0.1)
    for i, m in enumerate((36, 43, 48)):
        MUSIC.add(S0.strings(m, 4.6, 0.32, 0.5, slow=0.9), st0 + 0.2, 1.0, (-0.3, 0.0, 0.3)[i])
    AMB.add(S0.candle(T.DUR["stinger"], 0.04), st0, 1.0, 0)


def gates(bus):
    """Only the script's marked silences are dead: 0:08-0:14 (the pep talk) and 0:24-0:27 (the cut before the title).
    The ding (SFX) rings through the second one; the music and ambience stay out of it."""
    for t0, t1 in list(T.SILENCES) + [(T.START['t_black'], T.TOTAL + 0.5)]:
        i, j = int(t0 * SR), int(t1 * SR)
        g = np.ones(N, dtype=np.float32)
        g[i:j] = 0
        k = int(0.012 * SR)
        g[i - k:i] = np.linspace(1, 0, k)
        if j + k < N:
            g[j:j + k] = np.linspace(0, 1, k)
        bus.l *= g
        bus.r *= g


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "score3.wav")
    build()
    S0.reverb(MUSIC, 3.0, 0.4)
    S0.reverb(HITS, 3.4, 0.4, 0.3)
    S0.reverb(SFX, 1.2, 0.2)
    S0.reverb(AMB, 2.4, 0.3)
    for bus in (MUSIC, HITS, AMB):
        gates(bus)
    for bus, k in ((MUSIC, 0.7), (AMB, 0.5), (HITS, 0.4), (SFX, 0.3)):
        bus.l = (bus.l - k * lp(bus.l, 140, 2)).astype(np.float32)
        bus.r = (bus.r - k * lp(bus.r, 140, 2)).astype(np.float32)
    L = MUSIC.l * 0.55 + HITS.l * 0.8 + SFX.l * 0.8 + AMB.l * 0.7
    R = MUSIC.r * 0.55 + HITS.r * 0.8 + SFX.r * 0.8 + AMB.r * 0.7
    rt = (S0.lp(noise(TOTAL), 300) * 0.0035).astype(np.float32)
    rt_g = np.zeros(N, dtype=np.float32)
    rt_g[int(8.0 * SR):int(14.0 * SR)] = 1.0
    L += rt * rt_g
    R += rt * rt_g
    mus = np.stack([MUSIC.l * 0.55 + HITS.l * 0.8, MUSIC.r * 0.55 + HITS.r * 0.8], 1)
    np.save(out + '.music.npy', mus.astype(np.float32))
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
