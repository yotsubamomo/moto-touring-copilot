"""Build the group 11 versions of the submission slides, the DIC3 report and the infographic.

The originals are only read. Each Office file is copied part by part and the group number (and, for the
DIC3 report and the infographic, the video link) is replaced in the XML text; every other byte of every
part is kept, so the manual edits, the layout and the notes stay as they are. Word and PowerPoint then
export the PDF and PNG files from the copies.

Run from the repository root (Windows, needs lxml, pywin32 and Microsoft Office; close Word and PowerPoint first):
    py -3 docs/final/group-11/build_group11.py slides
    py -3 docs/final/group-11/build_group11.py docs [--video-url https://youtu.be/<id>] [--video-length "10 分 38 秒"]

`docs` rebuilds the report (.md .docx .pdf) and the infographic (.pptx .pdf .png). The options
default to the group 11 video; the report also gets a short note on the change of the group number (VIDEO_NOTE).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from lxml import etree

HERE = Path(__file__).resolve().parent
FINAL = HERE.parent
DIC3 = FINAL / "dic3"
OLD_GROUP, NEW_GROUP = "第 12 組", "第 11 組"
OLD_URL, OLD_LENGTH = "https://youtu.be/HSCrkiSuj-M", "10 分 39 秒"
NEW_URL, NEW_LENGTH = "https://youtu.be/F8GDL20GJps", "10 分 38 秒"
VIDEO_NOTE = ("2026-12-13 在 MVP+ 上重拍，", "2026-12-13 在 MVP+ 上重拍，2026-12-21 更新組別為第 11 組，")
TEXT_TAGS = ("{http://schemas.openxmlformats.org/drawingml/2006/main}",
             "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}")


def paragraphs(data: bytes) -> list[str]:
    """Text of every DrawingML / WordprocessingML paragraph in one part, runs joined."""
    root = etree.fromstring(data)
    return ["".join(t.text or "" for t in p.iter(ns + "t"))
            for ns in TEXT_TAGS for p in root.iter(ns + "p")]


def replace_text(text: str, pairs: list[tuple[str, str]], counts: dict[str, int]) -> str:
    for old, new in pairs:
        counts[old] = counts.get(old, 0) + text.count(old)
        text = text.replace(old, new)
    return text


def copy_package(src: Path, dst: Path, pairs: list[tuple[str, str]]) -> dict[str, int]:
    """Copy an OOXML file, replacing `pairs` in its XML parts; other parts are copied unchanged."""
    counts: dict[str, int] = {}
    xml_pairs = [(escape(a), escape(b)) for a, b in pairs]
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            data = zin.read(info)
            if info.filename.endswith((".xml", ".rels")):
                data = replace_text(data.decode("utf-8"), xml_pairs, counts).encode("utf-8")
                left = [t for t in paragraphs(data) if re.search(r"12\s*組", t)]  # split over several runs
                if left:
                    raise SystemExit(f"{dst.name}: {info.filename} still names group 12: {left}")
            zout.writestr(info, data, compress_type=info.compress_type)
    missing = [old for old, _ in xml_pairs if not counts[old]]
    if missing:
        raise SystemExit(f"{src.name}: text to replace not found: {missing}")
    return counts


def require_no_office() -> None:
    """Stop when Word or PowerPoint is already running: PowerPoint is single-instance, and Quit would close it."""
    listing = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True, check=True).stdout.upper()
    running = [n for n in ("POWERPNT.EXE", "WINWORD.EXE") if n.encode() in listing]
    if running:
        raise SystemExit(f"{running} is running; close it first (this script does not close it)")


def quit_powerpoint(app) -> None:
    """Quit unless the user has opened a file in the same (single) PowerPoint instance meanwhile."""
    if app.Presentations.Count == 0:
        app.Quit()


def build_slides() -> None:
    dst = HERE / "final-slides-submission-g11.pptx"
    print(dst.name, copy_package(FINAL / "final-slides-submission.pptx", dst, [(OLD_GROUP, NEW_GROUP)]))


def build_docs(url: str, length: str) -> None:
    import win32com.client
    require_no_office()
    link = [(OLD_URL, url)]
    report = [(OLD_GROUP, NEW_GROUP), *link, (OLD_LENGTH, length), VIDEO_NOTE]
    counts: dict[str, int] = {}
    md = (DIC3 / "project-analysis.md").read_bytes().decode("utf-8")
    (HERE / "project-analysis-g11.md").write_bytes(replace_text(md, report, counts).encode("utf-8"))
    print("project-analysis-g11.md", counts)
    docx = HERE / "project-analysis-g11.docx"
    print(docx.name, copy_package(DIC3 / "project-analysis.docx", docx, report))
    pptx = HERE / "infographic-a4-g11.pptx"
    print(pptx.name, copy_package(DIC3 / "infographic-a4.pptx", pptx, [(OLD_GROUP, NEW_GROUP), *link]))

    word = win32com.client.DispatchEx("Word.Application")
    try:
        d = word.Documents.Open(str(docx), ReadOnly=True)
        d.SaveAs2(str(docx.with_suffix(".pdf")), FileFormat=17)
        print("report pages:", d.ComputeStatistics(2))
        d.Close(False)
    finally:
        word.Quit()
    app = win32com.client.DispatchEx("PowerPoint.Application")
    try:
        pres = app.Presentations.Open(str(pptx), ReadOnly=True, Untitled=False, WithWindow=False)
        pres.Slides(1).Export(str(pptx.with_suffix(".png")), "PNG", 3508, 2480)
        pres.SaveAs(str(pptx.with_suffix(".pdf")), 32)
        pres.Close()
    finally:
        quit_powerpoint(app)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("slides", "docs"))
    ap.add_argument("--video-url", default=NEW_URL)
    ap.add_argument("--video-length", default=NEW_LENGTH)
    a = ap.parse_args()
    if a.step == "slides":
        build_slides()
    else:
        build_docs(a.video_url, a.video_length)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
