"""Trim trailing white space, reduce to a 256-colour palette and copy the screenshots used by index.html.

usage: py -3 docs/final/ui-guide/prepare_images.py <capture outdir>
Writes docs/final/ui-guide/img/*.png (overwrites).
"""
import glob, os, re, sys
from PIL import Image

KEEP = re.compile(r"^(f0[0-5]-.*|s01-a-input|s01-r\d-.*|s01-v\d-.*|s02-v1-.*|s06-v\d-.*|s15-r1-.*|s\d\d-b-questions|s\d\d-c0-message|s\d\d-c-result|s\d\d-d-validation)\.png$")


def trim_bottom(im, keep=24):
    g = im.convert("L")
    w, h = g.size
    px = g.load()
    y = h - 1
    while y > 0 and all(px[x, y] > 248 for x in range(0, w, 3)):
        y -= 1
    return im.crop((0, 0, w, min(h, y + 1 + keep)))


def main(src):
    dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
    os.makedirs(dst, exist_ok=True)
    n = total = 0
    for f in sorted(glob.glob(os.path.join(src, "*.png"))):
        name = os.path.basename(f)
        if not KEEP.match(name):
            continue
        im = trim_bottom(Image.open(f).convert("RGB"))
        q = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        out = os.path.join(dst, name)
        q.save(out, optimize=True)
        n += 1
        total += os.path.getsize(out)
    print(f"{n} images, {total / 1024 / 1024:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[1])
