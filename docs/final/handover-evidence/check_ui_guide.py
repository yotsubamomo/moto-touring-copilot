"""Check docs/final/ui-guide/index.html against img/: every referenced image exists, which images are not
referenced, duplicate figure ids, and the PNG chunks of every image (no text or EXIF chunks allowed).

usage: py -3 docs/final/handover-evidence/check_ui_guide.py
"""
import os
import re
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDE = os.path.join(ROOT, "ui-guide")
BANNED = {b"tEXt", b"iTXt", b"zTXt", b"eXIf", b"tIME"}


def chunks(path):
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", path
    i, out = 8, []
    while i < len(data):
        n, = struct.unpack(">I", data[i:i + 4])
        out.append(data[i + 4:i + 8])
        i += 12 + n
    return out


def main():
    s = open(os.path.join(GUIDE, "index.html"), encoding="utf-8").read()
    refs = sorted(set(re.findall(r"img/([\w-]+\.png)", s)))
    imgs = sorted(f for f in os.listdir(os.path.join(GUIDE, "img")) if f.endswith(".png"))
    ids = re.findall(r'id="([A-Z]-\d\d)"', s)
    print("images in img/:", len(imgs))
    print("referenced:", len(refs))
    print("missing:", [r for r in refs if r not in imgs])
    print("not referenced:", [f for f in imgs if f not in refs])
    print("duplicate ids:", sorted({i for i in ids if ids.count(i) > 1}))
    bad = {}
    kinds = set()
    for f in imgs:
        c = chunks(os.path.join(GUIDE, "img", f))
        kinds.update(x.decode() for x in c)
        hit = [x.decode() for x in c if x in BANNED]
        if hit:
            bad[f] = hit
    print("chunk types seen:", sorted(kinds))
    print("images with text/EXIF/time chunks:", bad or "none")


if __name__ == "__main__":
    main()
