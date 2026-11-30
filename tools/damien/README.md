# Damien - BAD-1198

Damien's 3D base is the ident cat in `tools/ident/characters.py`, originally
built on 2026-11-09 for SLRM-1922. There was no separate Damien 3D model in
the searched assistant-avatar, chargen or bad-llc histories. Cassandra's
2026-11-07 SVG, preserved here as `reference-2026-11-07.svg`, is the original
Damien drawing and the face reference.

The still model calls the ident's `cat_geo` with a planted pose, one paw
raised to push, a smooth curve tail, fuller haunches and broad paws. A larger
portrait head encloses the original running head. Flat upper lids, yellow
slit eyes, a quiet asymmetric smirk and two whiskers per cheek follow the
drawing. Blue-black sheen and the red nose/inner ears use Draven's material
family. The eye mesh follows the curved skull without faceting or clipping.

The original ident CAT collection, CAT_ROOT, bound driver, Stretch shape key,
rig helpers and gallop poses remain unchanged. The ident source adds an optional tail switch (default on) and a Python main
guard so importing geometry helpers does not rebuild the whole ident or
overwrite characters.blend. The still variant uses a continuous curve tail
to avoid the loft frame flipping when the hooked tip turns back.

## Rebuild

From the repo root, using Blender 5.2 and an NVIDIA GPU with Cycles/OptiX:

```sh
blender -b --factory-startup -P tools/damien/build.py
uv run --with pillow python tools/damien/finish.py
```

`--preview` renders smaller drafts into ignored `tools/damien/out/preview/`.
The full rebuild writes a reviewable `tools/damien/out/damien.blend` and
intermediate turnaround tiles into the ignored output directory. Commit the
scripts and final PNGs, not the generated model. No external models, textures,
HDRIs or fonts are needed; the assembly uses Pillow's bundled font.

## Final assets

All are in `public/kit/v1/characters/damien/`:

- `damien-turnaround.png`: 2048 x 2228, front/left/back/right, labelled.
- `damien-hero.png`: 2048 square RGBA, full body, raised paw.
- `shirt-damien.png`: 4096 square RGBA, face only, transparent background,
  300 dpi metadata. No floor, shadow, vignette or lettering. At 300 dpi the
  canvas is about 13.65 inches square. For BAD-444, copy this to
  `assistant-avatar/assets/shirts/designs/shirt-damien.png` and apply the
  existing per-shirt recoloring there; shirt wiring is a separate card.
- `damien-face-proof.png`: the same face flattened onto bone for inspection.
- `damien-avatar.png`: 512 square RGBA, face crop, normal red accents.

The print render deliberately uses three solid colors: near-black, yellow,
and outline gray. Nose and inner ears switch from Draven red to gray for this
limited-palette version. Alpha antialiasing softens edges without a background.
The supplied RGBA is for recoloring: use the shirt workflow to provide a
contrasting silhouette when printing on dark fabric.

`finish.py` checks the print dimensions, RGBA mode and transparent margin,
then canonicalizes the three print inks without resampling or changing alpha,
sets 300 dpi metadata and assembles the sheet/proof.

## Ident compatibility check

```sh
blender -b --factory-startup -P tools/ident/characters.py
blender -b --factory-startup -P tools/ident/scene.py -- --render --preview --list 128,134,140
```

The verification rebuilds both original characters and renders three frames
of the cat's ident crossing with the real rigs, not proxies. Existing ident
video files do not need replacement because their model is unchanged.
