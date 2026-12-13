"""Print the document-information fields of PDFs and the chunk types of PNGs, and scan both for local paths,
user-like folder names and e-mail addresses (bytes search; PDF streams are not decompressed, so this
covers the Info dictionary and XMP metadata, which Office writes uncompressed).

usage: py -3 docs/final/handover-evidence/check_pdf_png_meta.py <file.pdf|.png> [...]
"""
import re
import struct
import sys

PATS = {
    "windows path": re.compile(rb"[A-Za-z]:\\\\?[\w ]"),
    "users folder": re.compile(rb"(?i)[\\/](users|home)[\\/]"),
    "e-mail": re.compile(rb"[\w.+-]+@[\w-]+\.[a-z]{2,}"),
}
INFO = re.compile(rb"/(Author|Creator|Producer|Title|Subject|Keywords)\s*\(([^)]*)\)")
XMP = re.compile(rb"<(dc:creator|pdf:Producer|xmp:CreatorTool|dc:title)>(.*?)</\1>", re.S)


def png_chunks(data):
    i, out = 8, []
    while i < len(data):
        n, = struct.unpack(">I", data[i:i + 4])
        out.append(data[i + 4:i + 8].decode())
        i += 12 + n
    return out


def main():
    for path in sys.argv[1:]:
        data = open(path, "rb").read()
        print("==", path.replace("\\", "/").split("/docs/")[-1])
        if data[:4] == b"%PDF":
            info = [(k.decode(), v[:80].decode("latin-1")) for k, v in INFO.findall(data)]
            xmp = [(k.decode(), re.sub(rb"<[^>]+>", b"", v).strip()[:80].decode("utf-8", "replace")) for k, v in XMP.findall(data)]
            print("info:", info or "none")
            print("xmp:", xmp or "none")
        elif data[:8] == b"\x89PNG\r\n\x1a\n":
            print("chunks:", sorted(set(png_chunks(data))))
        hits = {k: sorted({m.decode("latin-1") for m in p.findall(data)})[:5] for k, p in PATS.items()}
        hits = {k: v for k, v in hits.items() if v}
        print("path / user / e-mail hits:", hits or "none")


if __name__ == "__main__":
    main()
