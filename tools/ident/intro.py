"""The bad.llc studio ident, reworked for the site and for the trailer (BAD-931).

  ~/.venvs/claude/bin/python tools/ident/intro.py --frames DIR --sting sting.wav --out OUTDIR

DIR holds the ident's 216 frames (frame_0001.png .. frame_0216.png, 1920x1080, 24 fps) from
tools/ident/scene.py; sting.wav is its 9 s sound. Both versions share the picture: the ident
plays untouched, then "bad.llc" (Pirata One, bone, a red dot: the site's styling) fades in
beside "A Bad Omen project." on the mirror still.

  intro-site.mp4  the ident, then a slow hold on that final still (12 s). It ends and stays there.
  intro-lead.mp4  the same up to the hold, then a longer pause: the picture fades to black over
                  1.4 s and rests in black for 0.8 s before the trailer (12.4 s).
  intro-still.png the final still; intro-*-720.mp4/.webm and intro-poster.jpg are the site's web copies.

Needs ffmpeg, Pillow and numpy.
"""
import argparse
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
FPS = 24
N = 216
W, H = 1920, 1080
BONE = (232, 226, 214)
RED = (179, 38, 30)
ASH = (107, 103, 96)
HOLD = 3.0          # seconds of hold after the last ident frame (site version)
FADE = 1.4          # lead version: fade to black
REST = 0.8          # lead version: black pause
SR = 48000


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("failed:\n" + " ".join(cmd) + "\n" + r.stderr[-1500:])


def pirata(work):
    ttf = os.path.join(work, "pirata-one.ttf")
    if not os.path.exists(ttf):
        src = os.path.join(REPO, "public", "kit", "v1", "fonts", "pirata-one-latin-400-normal.woff2")
        run(["uv", "run", "--with", "fonttools", "--with", "brotli", "python", os.path.join(HERE, "woff2ttf.py"), src, ttf])
    return ttf


def card_overlay(path, ttf):
    """Transparent 1920x1080 with "bad.llc | " set left of the baked 'A Bad Omen project.' line."""
    fnt = ImageFont.truetype(ttf, 92)
    parts = [("bad", BONE), (".", RED), ("llc", BONE)]
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    widths = [d0.textlength(t, font=fnt) for t, _ in parts]
    total = sum(widths)
    right = 872
    x0 = right - total
    base_y = 940          # top of the text box; the baked line sits at about y 956
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd, d = ImageDraw.Draw(glow), ImageDraw.Draw(layer)
    x = x0
    for (t, col), w in zip(parts, widths):
        gd.text((x, base_y - 40), t, font=fnt, fill=(0, 0, 0, 230))
        d.text((x, base_y - 40), t, font=fnt, fill=col + (255,))
        x += w
    # a hairline between the studio and its tag line, as the site's rules
    d.rectangle((904, 930, 905, 990), fill=ASH + (255,))
    soft = glow.filter(ImageFilter.GaussianBlur(14))
    out = Image.alpha_composite(soft, layer)
    out.save(path)
    return out


def read_wav(p):
    """Any wav (the ident's sting is 24-bit; reading it as 16-bit turned it into static, BAD-941)
    decoded by ffmpeg to float stereo at 48 kHz."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2), SR


def write_wav(p, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(p, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def tail_sound(total):
    """The ident's own 9 s, then a low bell under 'bad.llc' and a room tone that decays."""
    import tempfile
    sting, sr = read_wav(STING)
    if sr != SR:
        with tempfile.TemporaryDirectory() as t:
            tmp = os.path.join(t, "s.wav")
            run(["ffmpeg", "-loglevel", "error", "-y", "-i", STING, "-ar", str(SR), "-ac", "2", tmp])
            sting, _ = read_wav(tmp)
    if sting.shape[1] == 1:
        sting = np.repeat(sting, 2, axis=1)
    n = int(total * SR)
    out = np.zeros((n, 2), dtype=np.float32)
    out[: min(n, len(sting))] += sting[:n] * 0.8      # the sting is mastered hot; headroom for the AAC/Opus round trip
    t0 = 8.35
    i = int(t0 * SR)
    tt = np.arange(n - i) / SR
    rng = np.random.default_rng(7)
    hit = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt / 1.6) * 0.34
    hit += np.sin(2 * np.pi * 110 * tt) * np.exp(-tt / 1.1) * 0.12
    bell = (np.sin(2 * np.pi * 880 * tt) * 0.6 + np.sin(2 * np.pi * 1318.5 * tt) * 0.3 + np.sin(2 * np.pi * 2217 * tt) * 0.12) * np.exp(-tt / 1.4) * 0.05
    bell *= np.minimum(1, tt * 60)
    out[i:] += (hit + bell)[:, None]
    # room tone under the hold, fading
    room = rng.standard_normal(n).astype(np.float32)
    k = np.ones(32) / 32
    room = np.convolve(room, k, mode="same") * 0.004
    out += room[:, None]
    return out


def main():
    global STING
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--sting", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    STING = a.sting
    out = os.path.abspath(a.out)
    work = os.path.join(out, "work")
    os.makedirs(work, exist_ok=True)
    ttf = pirata(work)
    ov = os.path.join(work, "badllc.png")
    card_overlay(ov, ttf)
    pat = os.path.join(a.frames, "frame_%04d.png")
    last = os.path.join(a.frames, "frame_0216.png")
    still = os.path.join(out, "intro-still.png")
    f = Image.open(last).convert("RGBA")
    Image.alpha_composite(f, Image.open(ov)).convert("RGB").save(still)
    enc = ["-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "48"]
    # 1. the ident with bad.llc fading in at 8.25 s
    part1 = os.path.join(work, "p1.mp4")
    run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", pat, "-loop", "1", "-framerate", str(FPS), "-i", ov,
         "-filter_complex", "[1:v]format=rgba,fade=t=in:st=8.25:d=0.6:alpha=1[o];[0:v][o]overlay=shortest=1:format=auto[v]",
         "-map", "[v]", "-frames:v", str(N)] + enc + [part1])
    # 2. the hold: a very slow push on the final still
    def hold(name, secs, fade=None):
        nf = int(round(secs * FPS))
        vf = "scale=3840:2160:flags=lanczos,zoompan=z='1+0.0004*on':d=%d:s=1920x1080:fps=%d:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',noise=alls=2:allf=t" % (nf, FPS)
        if fade:
            vf += ",fade=t=out:st=%.3f:d=%.3f" % fade
        o = os.path.join(work, name + ".mp4")
        run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-i", still, "-vf", vf, "-frames:v", str(nf)] + enc + [o])
        return o
    site_hold = hold("hold_site", HOLD)
    lead_hold = hold("hold_lead", 1.5 + FADE, (1.5, FADE))
    black = os.path.join(work, "black.mp4")
    run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=1920x1080:r=%d" % FPS, "-frames:v", str(int(REST * FPS))] + enc + [black])

    def cat(name, parts, wav, total):
        lst = os.path.join(work, name + ".txt")
        with open(lst, "w") as fh:
            for p in parts:
                fh.write("file '%s'\n" % p)
        silent = os.path.join(work, name + "-v.mp4")
        run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])
        dst = os.path.join(out, name + ".mp4")
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-t", "%.3f" % total, "-movflags", "+faststart", dst])
        return dst

    t_site = N / FPS + HOLD
    snd = tail_sound(t_site)
    fo = int((t_site - 1.2) * SR)
    snd[fo:] *= np.linspace(1, 0, len(snd) - fo)[:, None] ** 1.5
    w1 = os.path.join(work, "site.wav")
    write_wav(w1, snd)
    cat("intro-site", [part1, site_hold], w1, t_site)
    t_lead = N / FPS + 1.5 + FADE + REST
    snd2 = tail_sound(t_lead)
    f0 = int((N / FPS + 1.5) * SR)
    snd2[f0: f0 + int(FADE * SR)] *= np.linspace(1, 0, int(FADE * SR))[:, None] ** 1.4
    snd2[f0 + int(FADE * SR):] = 0
    w2 = os.path.join(work, "lead.wav")
    write_wav(w2, snd2)
    cat("intro-lead", [part1, lead_hold, black], w2, t_lead)
    # web copies of the site version: 1280x720, mp4 + webm, poster
    sm = os.path.join(out, "intro-site.mp4")
    sc = "scale=1280:720:flags=lanczos"
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", sm, "-vf", sc, "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-tune", "film", "-crf", "22",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", os.path.join(out, "intro-site-720.mp4")])
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", sm, "-vf", sc, "-c:v", "libvpx-vp9", "-crf", "34", "-b:v", "0", "-row-mt", "1", "-pix_fmt", "yuv420p",
         "-c:a", "libopus", "-b:a", "96k", os.path.join(out, "intro-site-720.webm")])
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", still, "-vf", sc, "-q:v", "4", os.path.join(out, "intro-poster.jpg")])
    for n in ("intro-site.mp4", "intro-lead.mp4", "intro-site-720.mp4", "intro-site-720.webm", "intro-poster.jpg", "intro-still.png"):
        print("%10d  %s" % (os.path.getsize(os.path.join(out, n)), n))


if __name__ == "__main__":
    main()
