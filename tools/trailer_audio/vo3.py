"""v3 voice-over (BAD-957): John's own Voice Lab designs (funfetti, sprinkles, the_trailer_narrator,
velvet) speak every line through kokoro-server on the m2mac (127.0.0.1:8787, tunnelled here).

  ~/.venvs/claude/bin/python tools/trailer_audio/vo3.py [--takes N] [--only id,id]

Writes raw3/<id>_<take>.wav, then picks the take whisper hears best (a clean match wins, then the
tighter take), trims dead air at both ends, levels it and writes vo3/<id>.wav (48 kHz mono) and
vo3/index.json (id -> seconds). No pitch shifting, no echo: the designs are the voices.
"""
import difflib, json, os, re, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
URL = os.environ.get("KOKORO_URL", "http://127.0.0.1:8787")
MODEL = os.path.expanduser("~/.local/share/whisper/ggml-large-v3-turbo-q5_0.bin")


def norm(s):
    return re.sub(r"[^a-z ]", "", s.lower().replace("-", " ")).split()


def speak(text, voice, out):
    body = json.dumps({"input": text, "voice": voice, "response_format": "wav"}).encode()
    req = urllib.request.Request(URL + "/v1/audio/speech", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r, open(out, "wb") as f:
        f.write(r.read())


def transcribe(path):
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "a.wav")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-ar", "16000", "-ac", "1", wav], check=True)
        return subprocess.run(["whisper-cli", "-m", MODEL, "-f", wav, "-nt", "-np"], capture_output=True, text=True).stdout.strip()


def dress(src, out):
    chain = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
             "highpass=f=70,acompressor=threshold=0.06:ratio=3:attack=8:release=100:makeup=2,loudnorm=I=-20:TP=-3:LRA=7,alimiter=limit=0.8")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-af", chain, "-ar", "48000", "-ac", "1", out], check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)


def main():
    takes = int(sys.argv[sys.argv.index("--takes") + 1]) if "--takes" in sys.argv else 5
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    os.makedirs(os.path.join(HERE, "raw3"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "vo3"), exist_ok=True)
    idxp = os.path.join(HERE, "vo3", "index.json")
    index = json.load(open(idxp)) if os.path.exists(idxp) else {}
    for ln in json.load(open(os.path.join(HERE, "lines3.json"))):
        if only and ln["id"] not in only:
            continue
        best, score = None, -9
        for t in range(takes):
            raw = os.path.join(HERE, "raw3", "%s_%d.wav" % (ln["id"], t))
            if not os.path.exists(raw):
                speak(ln["text"], ln["voice"], raw)
            tmp = os.path.join(tempfile.gettempdir(), "dress3_%s_%d.wav" % (ln["id"], t))
            dress(raw, tmp)
            heard = transcribe(tmp)
            s = difflib.SequenceMatcher(None, norm(heard), norm(ln["text"])).ratio()
            d = dur(tmp)
            print(ln["id"], t, round(s, 2), round(d, 2), repr(heard), flush=True)
            s -= 0.01 * d
            if s > score:
                best, score = tmp, s
        out = os.path.join(HERE, "vo3", ln["id"] + ".wav")
        subprocess.run(["cp", best, out], check=True)
        index[ln["id"]] = round(dur(out), 3)
    json.dump(index, open(idxp, "w"), indent=1)
    print(index)


if __name__ == "__main__":
    main()
