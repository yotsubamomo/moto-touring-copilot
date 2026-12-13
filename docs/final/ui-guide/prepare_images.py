"""Trim the empty rows under each screenshot, reduce it to a 256-colour palette and copy the
screenshots used by index.html into img/.

usage: py -3 docs/final/ui-guide/prepare_images.py <capture outdir>
Deletes the PNG files in docs/final/ui-guide/img/ first, then writes the new ones. The saved PNG has
pixels and a palette only (no tEXt, iTXt, zTXt or eXIf chunk).
"""
import glob, os, re, sys
from PIL import Image

KEEP = re.compile(r"^(f0[0-6]-.*|s\d\d-(a-input|b-questions|c0-message|c-mission|c-result|d-validation|p-page)"
                  r"|s\d\d-[rv]\d-.*)\.png$")


def trim_bottom(im, keep=24, tol=6):
    """Cut the rows at the bottom that have the colour of the last row (the page background)."""
    w, h = im.size
    px = im.load()
    bg = px[w // 2, h - 1]
    same = lambda c: all(abs(a - b) <= tol for a, b in zip(c, bg))  # noqa: E731
    y = h - 1
    while y > 0 and all(same(px[x, y]) for x in range(0, w, 3)):
        y -= 1
    return im.crop((0, 0, w, min(h, y + 1 + keep)))


def main(src):
    dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
    os.makedirs(dst, exist_ok=True)
    for old in glob.glob(os.path.join(dst, "*.png")):
        os.remove(old)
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
