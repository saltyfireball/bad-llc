"""Assemble the 30 s trailer, and the cut that plays after the intro (BAD-931).

  ~/.venvs/claude/bin/python tools/trailer/edit3.py MIX.wav OUT.mp4 [--frames DIR] [--intro INTRO-LEAD.mp4 --full FULL.mp4]

Frames come from tools/trailer/kr.sh (DIR/<shot>/frame_NNNN.png, default ~/.local/share/cpdh-trailer/v3f).
The cards (COMING SUMMER 2029, NO MERCY., NO CRUMBS.) are drawn here. With --intro and --full the
intro (lead version) and the trailer are joined into FULL, the cut that plays on the site.
Needs ffmpeg and Pillow. Uses macOS's Impact and Copperplate for the cards (not committed).
"""
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edit as E  # noqa: E402  (helpers of the 2:04 cut)
import v3_timeline as T  # noqa: E402

W, H, FPS = 1920, 1080, 24
FINISH = "vignette=PI/5,noise=alls=3:allf=t"
IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
COPPER = "/System/Library/Fonts/Supplemental/Copperplate.ttc"
BONE = (232, 226, 214)
FADE_IN = {"reveal": 0.4}
FADE_OUT = {}
SHOT_ID = {"reveal": "v3_reveal", "pep": "v3_pep", "m_hop": "v3_hop", "m_slice": "v3_slice", "m_hammer": "v3_hammer",
           "m_band": "v3_band", "climax": "v3_climax", "title": "v3_title", "stinger": "v3_stinger"}


SANS = "/System/Library/Fonts/Helvetica.ttc"


def card_summer(work):
    """Pitch black; crisp white sans text slowly fades in at centre: COMING SUMMER 2029."""
    n = T.frames("t_hook")
    d = os.path.join(work, "t_hook")
    os.makedirs(d, exist_ok=True)
    fnt = ImageFont.truetype(SANS, 78)
    txt = "COMING SUMMER 2029"
    track = 14
    dm = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w = E.text_width(dm, txt, fnt, track)
    for f in range(n):
        t = f / FPS
        a = max(0.0, min(1.0, (t - 0.6) / 1.8))
        a = a * a * (3 - 2 * a)
        lay = Image.new("RGB", (W, H), (0, 0, 0))
        E.spaced(ImageDraw.Draw(lay), ((W - w) / 2, H / 2 - 48), txt, fnt, (int(250 * a),) * 3, track)
        lay.save(os.path.join(d, "frame_%04d.png" % (f + 1)))
    return d


def card_black(work, name):
    d = os.path.join(work, name)
    os.makedirs(d, exist_ok=True)
    for f in range(T.frames(name)):
        Image.new("RGB", (W, H), (0, 0, 0)).save(os.path.join(d, "frame_%04d.png" % (f + 1)))
    return d


def card_slam(work, name, text):
    """A bold slam: the text hits at 1.4x and settles in 4 frames, a flash on the first."""
    n = T.frames(name)
    d = os.path.join(work, name)
    os.makedirs(d, exist_ok=True)
    fnt = ImageFont.truetype(IMPACT, 150)
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(base)
    tw = bd.textlength(text, font=fnt)
    bd.text(((W - tw) / 2, H / 2 - 110), text, font=fnt, fill=(240, 236, 228, 255))
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(H):
        k = abs((y - (H / 2 + 10)) / 90.0)
        v = int(max(90, min(255, 255 - 110 * min(1.0, k))))
        gd.line([(0, y), (W, y)], fill=(v, v, min(255, v + 12), 255))
    base = Image.composite(grad, Image.new("RGBA", (W, H), (0, 0, 0, 0)), base.getchannel("A"))
    glow = base.filter(ImageFilter.GaussianBlur(26))
    tint = Image.new("RGBA", (W, H), (255, 70, 12, 255))
    tint.putalpha(glow.getchannel("A"))
    for f in range(n):
        s = 1.0 + 0.45 * max(0.0, 1 - f / 4.0) ** 2 + 0.008 * f
        bg = Image.new("RGB", (W, H), (0, 0, 0))
        fl = max(0.0, 1 - f / 3.0)
        if fl:
            bg = Image.new("RGB", (W, H), (int(255 * fl * 0.5), int(120 * fl * 0.5), int(40 * fl * 0.5)))
        lay = Image.alpha_composite(tint, base)
        if abs(s - 1) > 1e-3:
            lay = lay.resize((int(W * s), int(H * s)), Image.LANCZOS)
            lay = lay.crop(((lay.width - W) // 2, (lay.height - H) // 2, (lay.width - W) // 2 + W, (lay.height - H) // 2 + H))
        bg.paste(lay, (0, 0), lay)
        bg.save(os.path.join(d, "frame_%04d.png" % (f + 1)))
    return d


def main():
    args = sys.argv[1:]
    mix, out = args[0], args[1]
    frames = os.path.expanduser(args[args.index("--frames") + 1]) if "--frames" in args else os.path.expanduser("~/.local/share/cpdh-trailer/v3f")
    work = os.path.expanduser("~/.local/share/cpdh-trailer/edit3")
    os.makedirs(work, exist_ok=True)
    segs = []
    for name, dur in T.SEQ:
        n = T.frames(name)
        seg = os.path.join(work, name + ".mp4")
        if name == "t_hook":
            d = card_summer(work)
            vf = "format=yuv420p"
        elif name == "t_mercy":
            d = card_slam(work, name, "NO MERCY. NO CRUMBS.")
            vf = "format=yuv420p"
        elif name == "t_black":
            d = card_black(work, name)
            vf = "format=yuv420p"
        else:
            d = os.path.join(frames, SHOT_ID[name])
            vf = FINISH
            if name == "m_band":    # the Dutch angle: roll the frame and crop back in
                vf = "rotate=-0.12:ow=iw:oh=ih:c=black,scale=2200:-1,crop=1920:1080," + FINISH
        pat = E.frames_in(os.path.dirname(d) if False else os.path.dirname(d), os.path.basename(d), n)
        if name in FADE_IN:
            vf += ",fade=t=in:st=0:d=%.2f" % FADE_IN[name]
        if name in FADE_OUT:
            vf += ",fade=t=out:st=%.2f:d=%.2f" % (dur - FADE_OUT[name], FADE_OUT[name])
        E.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-start_number", "1", "-i", pat, "-frames:v", str(n), "-vf", vf, "-an"] + E.ENC + [seg])
        segs.append(seg)
        print("segment", name, n, "frames", flush=True)
    lst = os.path.join(work, "concat.txt")
    with open(lst, "w") as f:
        for s in segs:
            f.write("file '%s'\n" % s)
    silent = os.path.join(work, "video.mp4")
    E.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])
    E.run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "19", "-preset", "slow", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out])
    print("wrote", out)
    if "--intro" in args:
        intro = os.path.expanduser(args[args.index("--intro") + 1])
        full = os.path.expanduser(args[args.index("--full") + 1])
        E.run(["ffmpeg", "-loglevel", "error", "-y", "-i", intro, "-i", out, "-filter_complex",
               "[0:v]setsar=1,fps=24[v0];[1:v]setsar=1,fps=24[v1];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];"
               "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-preset", "slow", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", full])
        print("wrote", full)


if __name__ == "__main__":
    main()
