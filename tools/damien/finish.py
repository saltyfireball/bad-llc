"""Assemble Damien's labelled sheet and validate the print delivery.

uv run --with pillow python tools/damien/finish.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'public/kit/v1/characters/damien'
CACHE = ROOT / 'tools/damien/out'
BONE = '#e8e2d6'
BG = '#24242d'


def font(size):
    # Pillow includes a scalable default font; no host font dependency.
    return ImageFont.load_default(size=size)


def main():
    face = Image.open(OUT / 'shirt-damien.png')
    assert face.mode == 'RGBA', face.mode
    assert face.width >= 2048 and face.width == face.height, face.size
    alpha = face.getchannel('A')
    bbox = alpha.getbbox()
    assert bbox and min(bbox[:2]) > face.width * .05, bbox
    assert max(bbox[2:]) < face.width * .95, bbox
    assert alpha.getpixel((0, 0)) == 0
    # Canonicalize the three inks without resampling or changing alpha.
    # This removes render dithering and merges the near-black pupil/fur values.
    palette = Image.new('P', (1, 1))
    colors = [8, 8, 9, 217, 201, 55, 91, 91, 105]
    palette.putpalette(colors + colors[:3] * 253)
    face = face.convert('RGB').quantize(palette=palette, dither=Image.Dither.NONE).convert('RGBA')
    face.putalpha(alpha)
    assert face.convert('RGB').getcolors(3) is not None, 'More than three print inks'
    face.save(OUT / 'shirt-damien.png', dpi=(300, 300), optimize=True)
    tile = 1024
    sheet = Image.new('RGB', (tile * 2, tile * 2 + 180), BG)
    d = ImageDraw.Draw(sheet)
    d.text((48, 25), 'DAMIEN', fill=BONE, font=font(52))
    d.text((48, 90), 'THE OMEN / STILL POSE / BAD-1198', fill='#a4a1ad', font=font(22))
    for i, label in enumerate(['front', 'left', 'back', 'right']):
        image = Image.open(CACHE / f'{label}.png').convert('RGBA')
        image.thumbnail((tile-70,tile-70),Image.Resampling.LANCZOS)
        x = (i % 2) * tile
        y = 160 + (i // 2) * tile
        sheet.paste(image,(x+(tile-image.width)//2,y),image)
        d.text((x+48,y+tile-85),label.upper(),fill=BONE,font=font(27))
    sheet.save(OUT / 'damien-turnaround.png', optimize=True)
    # A pale proof exposes any stray body parts or accidental background.
    proof = Image.new('RGBA', face.size, BONE)
    proof.alpha_composite(face)
    proof.convert('RGB').save(OUT / 'damien-face-proof.png', optimize=True)
    print(f'PRINT PASS: {face.size}, RGBA, alpha bounds {bbox}, 300 dpi')
    for path in sorted(OUT.glob('*.png')):
        im = Image.open(path)
        print(f'{path.relative_to(ROOT)}: {im.size}, {im.mode}, {path.stat().st_size} bytes')


if __name__ == '__main__':
    main()
