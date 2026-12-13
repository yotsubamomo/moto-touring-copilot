"""Write the text of every slide (shapes in order, then the notes) of a .pptx to a UTF-8 text file.

usage: py -3 docs/final/handover-evidence/extract_pptx_text.py <deck.pptx> <out.txt>
Each slide starts with a line "=== slide N ===", its notes with "--- notes ---".
"""
import sys

from pptx import Presentation


def shape_text(shape):
    out = []
    if shape.has_text_frame:
        out.extend(p.text for p in shape.text_frame.paragraphs)
    if getattr(shape, "has_table", False) and shape.has_table:
        for row in shape.table.rows:
            out.append(" | ".join(c.text for c in row.cells))
    if shape.shape_type == 6:  # group
        for s in shape.shapes:
            out.extend(shape_text(s))
    return out


def main(src, dst):
    prs = Presentation(src)
    lines = []
    for i, slide in enumerate(prs.slides, 1):
        lines.append(f"=== slide {i} ===")
        for shape in slide.shapes:
            lines.extend(shape_text(shape))
        if slide.has_notes_slide:
            lines.append("--- notes ---")
            lines.append(slide.notes_slide.notes_text_frame.text)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("slides:", len(prs.slides))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
