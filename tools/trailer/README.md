# Cake-Pop Demon Hunters: the parody trailer (BAD-857)

A teaser of about 2:04, played dead serious, in the same look as the bad.llc studio
ident (`tools/ident`): Blender EEVEE with screen-space raytracing, AgX Medium High
Contrast, a thin haze with a fog glow on the bright bits, one warm practical key and
a cool rim, mostly dark. It opens with the ident itself, untouched; one sprinkle
drops through its last frame. Every design is original: cake-pops on sticks (no
arms, no legs, they hop, sprinkles fall off them), Grandmaster Crumb, the Demon King.

Nothing here is licensed or sampled. The music is synthesized (see
`tools/trailer_audio/score.py`), the voices are Orpheus on kif.

## Layout

| Path | What |
|---|---|
| `timeline.py` | the cut: shot order, durations, where each voice line starts |
| `common.py` | the ident's render look, lights, camera rig, materials, rain, ash, fire |
| `chars.py` | Vanilla, Red Velvet, Funfetti, Crumb (cake-pops) and the Demon King |
| `shots.py`, `shots2.py`, `shots3.py` | one builder per shot; `build(shot_id)` makes the scene |
| `render.py` | Blender entry: renders a shot's frames |
| `kr.sh` | sends a render to kif, retries while the card is busy |
| `edit.py` | frames + cards + mix -> the mp4 |
| `../trailer_audio/` | `lines.json`, `vo.py` (Orpheus takes), `vo_post.py` (whisper picks the take, dresses each voice), `score.py`, `mix.py`, `vo/` (the dressed lines) |

## Rendering

No renders on the Mac. All Blender work goes to kif:

    tools/trailer/kr.sh city,horns,bakery            # full quality, frames land in ~/.local/share/cpdh-trailer/frames
    kif-render --dir tools/trailer tools/trailer/trailer.blend tools/trailer/render.py -- vanilla preview list=1,60

`preview` is half size at 16 samples; `list=1,60` or `f=1-24` limit the frames. A
frame at 1080p / 64 samples takes about 0.6 to 1.5 s on the 4090.

## Audio

    uv run --with numpy --with scipy python tools/trailer_audio/score.py score.wav
    uv run --with numpy --with scipy python tools/trailer_audio/mix.py score.wav mix.wav
    uv run --with pillow python tools/trailer/edit.py mix.wav cake-pop-demon-hunters.mp4

`vo.py` needs kif's Orpheus running (`voice-start` through the gate, Strata stopped
first) and mlx-audio for SNAC. The dressed lines in `trailer_audio/vo/` are kept so
the cut can be rebuilt without it.

Frames, videos and `raw/` takes are not committed.

## The 30 s cut (BAD-931)

A darker ~33 s trailer from `BIBLE.md` (John's production bible), plus a reworked intro. The 2:04 cut
above is kept untouched. Files: `timeline30.py`, `chars30.py` (Sprinkles, Velvet, Funfetti, Sourdough Boys,
Burnt Bundt), `shots30.py`, `edit30.py`, `../trailer_audio/{lines30.json,score30.py,mix30.py,vo30/}`,
`../ident/intro.py`.

    export CPDH_FRAMES=~/.local/share/cpdh-trailer/frames30
    tools/trailer/kr.sh reveal,pep,m_hop,m_fork,m_slice,m_hammer,m_band,m_sword,climax,title,stinger   # on kif
    CPDH_SET=30 python tools/trailer_audio/vo.py && CPDH_SET=30 python tools/trailer_audio/vo_post.py  # needs kif Orpheus
    python tools/trailer_audio/score30.py score30.wav && python tools/trailer_audio/mix30.py score30.wav mix30.wav
    python tools/ident/intro.py --frames IDENT_FRAMES --sting sting.wav --out OUT      # intro-site.mp4, intro-lead.mp4
    python tools/trailer/edit30.py mix30.wav trailer30.mp4 --intro OUT/intro-lead.mp4 --full full-cut.mp4

Intro: `intro-site` holds on the mirror still with "bad.llc" in the site's styling; `intro-lead` fades
out into black for a longer pause before the trailer. The site plays `public/kit/v1/ident/ident-site-2.*`
and the work page `public/work/cake-pop-demon-hunters/trailer-30s-v2.mp4` (intro-lead + trailer, 720p).
