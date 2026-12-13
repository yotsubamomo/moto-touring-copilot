"""A-4(a): for each experiment number shown in the deliverables, print the first DESIGN.md line that states it
(the source of record, §11) and every deliverable line that shows it.

usage: py -3 docs/final/handover-evidence/locate_numbers.py
Deliverables scanned: docs/final/final-slides-script.md, handover-evidence/slides-text-after.txt (the deck text),
docs/final/dic3/project-analysis.md, docs/final/paper/sections/05_results.tex, README.md.
"""
import re

NUMBERS = {
    "E1 all M1 8.31": r"8\.31", "E1 all B0 17.75": r"17\.75", "E1 C1 M1 20.28": r"20\.28",
    "E1 C1 B0 25.87": r"25\.87", "E1 C2+C3 M1 9.97": r"9\.97", "E1 C2+C3 B0 14.56": r"14\.56",
    "margin 0.20": r"0\.20", "E2 valid plan 0/8 8/8 8/8": r"0/8.{0,6}8/8.{0,6}8/8",
    "E2 oracle 8/8 0/8 0/8": r"8/8.{0,6}0/8.{0,6}0/8", "E2 over-refusal 2/8": r"2/8",
    "E2 correct refusal 3/5 5/5 5/5": r"3/5.{0,6}5/5.{0,6}5/5", "E2 88 calls": r"88 (次|model calls|calls)",
    "E2 cost 2.11": r"2\.11",
}
DESIGN = "DESIGN.md"
FILES = ["docs/final/handover-evidence/slides-text-after.txt", "docs/final/final-slides-script.md",
         "docs/final/dic3/project-analysis.md", "docs/final/paper/sections/05_results.tex", "README.md"]


def lines(p):
    with open(p, encoding="utf-8") as f:
        return f.read().splitlines()


def main():
    d = lines(DESIGN)
    s11 = next(i for i, t in enumerate(d) if t.startswith("## 11. "))
    s12 = next(i for i, t in enumerate(d) if t.startswith("## 12. "))
    print("| number | DESIGN.md §11 (first line) | deliverables (file:line) |")
    print("| --- | --- | --- |")
    for name, pat in NUMBERS.items():
        rx = re.compile(pat)
        src = next((i + 1 for i in range(s11, s12) if rx.search(d[i])), None)
        hits = []
        for p in FILES:
            for i, t in enumerate(lines(p), 1):
                if rx.search(t):
                    hits.append(f"{p.split('/')[-1]}:{i}")
        print(f"| {name} | {'DESIGN.md:' + str(src) if src else 'not in §11'} | {', '.join(hits[:8])}{' …' if len(hits) > 8 else ''} ({len(hits)}) |")


if __name__ == "__main__":
    main()
