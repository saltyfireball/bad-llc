"""Lay the voices on the 30 s score and normalize (BAD-931).

  ~/.venvs/claude/bin/python tools/trailer_audio/mix3.py SCORE.wav OUT.wav

The score already holds its silences (cut dead before each line); this ducks what is left
a little (about 3 dB, never to silence) under the voices, centres them with a touch of room, and runs a two-pass loudnorm
(about -14 LUFS integrated, true peak under -1.5 dBTP).
"""
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "trailer"))
import v3_timeline as T  # noqa: E402

SR = 48000


def read(path):
    with wave.open(path, "rb") as w:
        ch = w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768.0
    return x.reshape(-1, ch)


def main():
    score_p, out_p = sys.argv[1], sys.argv[2]
    sc = read(score_p)
    n = int(T.TOTAL * SR)
    sc = sc[:n]
    vo = np.zeros(n, dtype=np.float32)
    for shot, lid, off in T.VO:
        x = read(os.path.join(HERE, "vo3", lid + ".wav"))[:, 0]
        i = int((T.START[shot] + off) * SR)
        vo[i:i + len(x)] += x[: n - i]
    env = np.abs(vo)
    env = signal.sosfilt(signal.butter(2, 14.0, "low", fs=SR, output="sos"), env)
    env = np.clip(env / 0.03, 0, 1)
    k = int(0.25 * SR)
    hold = np.convolve(env, np.ones(k) / k, mode="same")
    env = np.maximum(env, hold)
    duck = (1.0 - 0.3 * env).astype(np.float32)
    out = sc * duck[:, None] * 0.85
    mus = np.load(score_p + '.music.npy')[:n] * duck[:, None] * 0.85
    ir = np.exp(-np.arange(int(0.3 * SR)) / (0.07 * SR)) * np.random.default_rng(3).standard_normal(int(0.3 * SR)) * 0.02
    wet = signal.fftconvolve(vo, ir)[:n]
    vo_m = (np.tanh(vo * 1.8) * 0.9 + wet * 0.3).astype(np.float32)
    out[:, 0] += vo_m
    out[:, 1] += vo_m
    out = np.tanh(out * 0.9) / np.tanh(0.9)
    out *= 0.89 / max(np.max(np.abs(out)), 1e-6)
    pre = out_p + ".pre.wav"
    with wave.open(pre, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype("<i2").tobytes())
    f = "loudnorm=I=-14:TP=-1.5:LRA=11"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", f + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(re.search(r"\{[^{}]*\}", r.stderr[r.stderr.rindex("{"):]).group(0))
    f2 = f + ":measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true" % (
        m["input_i"], m["input_tp"], m["input_lra"], m["input_thresh"], m["target_offset"])
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", pre, "-af", f2, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_p], check=True)
    os.remove(pre)
    gain = 10 ** ((-14.0 - float(m['input_i'])) / 20.0)
    mus = np.tanh(mus * 0.9) / np.tanh(0.9)
    with wave.open(out_p + '.music.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mus * 0.89 * gain, -1, 1) * 32767).astype('<i2').tobytes())
    print("mixed", out_p, round(n / SR, 1), "s; measured", m["input_i"], "LUFS, tp", m["input_tp"])


if __name__ == "__main__":
    main()
