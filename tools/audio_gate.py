#!/usr/bin/env python3
"""Audio gate for videos and wavs (BAD-941). Nothing goes to review or the site until this passes.

  python3 tools/audio_gate.py FILE... [--lines TIMELINE_MODULE LINES_JSON [--music-stem STEM.wav]] [--loud] [--ref FILE]

For each file the audio is decoded the way a viewer gets it (ffmpeg, float, 48 kHz mono) and checked:
  clipping   decoded peak at most 1.10 (AAC overshoots a little) and under 0.3 % of samples above 0.985
  static     median spectral flatness under 0.20 and under 35 % of the energy above 8 kHz in the
             frames that carry sound (a voice or a bell is tonal; noise or a mis-read sample format is flat and bright)
  loudness   ebur128 integrated within 3 LU of -14 and true peak under -1 dBTP (with --loud: trailers, not the ident)
  speech     with --lines MODULE LINES.json: every voice line is cut out of the file at its cue
             (the module's VO list and START times), transcribed with whisper and matched to the
             script (ratio of at least 0.8); and the music is gone in the 0.3 s before each cue
             (the 0.24 s ahead of the cue, which starts 0.03 s after the music gate closes, at least 18 dB under the line) unless the line is listed as "music_ok".
Exit status 0 passes, 1 fails. Needs ffmpeg, numpy and, for speech, whisper-cli and its model.
Stdlib plus numpy only: run with ~/.venvs/claude/bin/python.
"""
import difflib
import importlib
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

MODEL = os.path.expanduser("~/.local/share/whisper/ggml-large-v3-turbo-q5_0.bin")
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()


def levels(x):
    pk = float(np.abs(x).max()) if len(x) else 0.0
    clip = float((np.abs(x) > 0.985).mean() * 100) if len(x) else 0.0
    n = len(x) // 2048
    X = np.abs(np.fft.rfft(x[: n * 2048].reshape(n, 2048) * np.hanning(2048), axis=1)) + 1e-9
    e = (X ** 2).sum(1)
    live = e > e.max() * 1e-4          # frames that carry sound
    fl = np.exp(np.log(X).mean(1)) / X.mean(1)
    fr = np.fft.rfftfreq(2048, 1 / SR)
    hf = (X[:, fr > 8000] ** 2).sum(1) / e
    return pk, clip, float(np.median(fl[live])), float(np.median(hf[live]))


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    tail = r.stderr[r.stderr.rindex("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))


def rms_db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9) if len(x) else -99.0


def music_keeps_playing(stem, T, t, dur):
    """v3 rule (BAD-957): music is NOT ducked to silence under a line, except inside the script's marked silences.
    stem is the music exactly as the mix carries it (ducking included). Inside a silence it must be dead; elsewhere
    it must stay within 8 dB of the second before the line and above -50 dBFS."""
    seg = stem[int(t * SR):int((t + dur) * SR)]
    during = rms_db(seg)
    if any(a - 0.05 <= t and t + dur <= b + 0.05 for a, b in T.SILENCES):
        ok = during <= -45
        return ok, "" if ok else "  <- music not silent in a marked silence (%.0f dB)" % during
    ref = rms_db(stem[int(max(0, t - 1.0) * SR):int(t * SR)])
    if ref < -50:       # nothing before the line: compare with the second after it
        ref = rms_db(stem[int((t + dur) * SR):int((t + dur + 1.0) * SR)])
    ok = during > -50 and during >= ref - 8
    return ok, "" if ok else "  <- music ducked to silence under the line (%.0f dB vs %.0f dB around it)" % (during, ref)


def silences_real(stem, T):
    bad = 0
    for a, b in T.SILENCES:
        lvl = rms_db(stem[int((a + 0.05) * SR):int((b - 0.05) * SR)])
        ok = lvl <= -45
        bad += not ok
        print("  %s silence %.1f-%.1f s: music %.0f dB" % ("ok " if ok else "BAD", a, b, lvl))
    return bad


def speech(path, modname, lines_json, stem=None):
    sys.path.insert(0, os.path.join(HERE, "trailer"))
    T = importlib.import_module(modname)
    lines = {l["id"]: l for l in json.load(open(lines_json))}
    x = decode(path)
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        for shot, lid, off in T.VO:
            t = T.START[shot] + off
            dur = T.line_dur(lid)
            wav = os.path.join(d, lid + ".wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % (t - 0.15), "-t", "%.3f" % (dur + 0.4), "-i", path, "-vn", "-ar", "16000", "-ac", "1", wav], check=True)
            heard = subprocess.run(["whisper-cli", "-m", MODEL, "-f", wav, "-nt", "-np"], capture_output=True, text=True).stdout.strip()
            r = difflib.SequenceMatcher(None, norm(heard), norm(lines[lid]["text"])).ratio()
            ahead = rms_db(x[int((t - 0.27) * SR):int((t - 0.03) * SR)])
            under = rms_db(x[int(t * SR):int((t + dur) * SR)])
            if stem is not None:
                dead, note = music_keeps_playing(stem, T, t, dur)
                ahead = under = 0.0
            else:
                dead = ahead <= under - 18 or lines[lid].get("music_ok")
                note = "" if dead else "  <- music not cut before the line"
            ok = r >= 0.8 and dead
            bad += not ok
            print("  %s %s match %.2f heard=%r | ahead %.0f dB, line %.0f dB%s" % ("ok " if ok else "BAD", lid, r, heard, ahead, under, note))
    if stem is not None:
        bad += silences_real(stem, T)
    return bad


def main():
    args = sys.argv[1:]
    files = []
    spec = None
    stem_path = None
    loud = "--loud" in args
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--lines":
            spec = (args[i + 1], args[i + 2])
            i += 2
        elif a == "--music-stem":
            stem_path = args[i + 1]
            i += 1
        elif not a.startswith("--"):
            files.append(a)
        i += 1
    fail = 0
    for f in files:
        x = decode(f)
        pk, clip, flat, hf = levels(x)
        probs = []
        if pk > 1.10:
            probs.append("peak %.2f" % pk)
        if clip > 0.3:
            probs.append("%.3f %% of samples clipped" % clip)
        if flat > 0.20:
            probs.append("noise-like (flatness %.2f)" % flat)
        if hf > 0.35:
            probs.append("static-like (%.0f %% of energy above 8 kHz)" % (hf * 100))
        msg = "%s: peak %.2f clipped %.4f%% flatness %.2f hf %.3f" % (os.path.basename(f), pk, clip, flat, hf)
        if loud:
            I, tp = loudness(f)
            msg += " loudness %.1f LUFS tp %.1f" % (I, tp)
            if abs(I + 14) > 3 or tp > -1.0:
                probs.append("loudness %.1f LUFS / true peak %.1f dBTP" % (I, tp))
        print(msg)
        if spec and loud:
            if speech(f, *spec, stem=(decode(stem_path) if stem_path else None)):
                probs.append("speech")
        if probs:
            fail += 1
            print("  FAIL: " + "; ".join(probs))
        else:
            print("  pass")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
