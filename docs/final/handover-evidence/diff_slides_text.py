"""Compare two slide-text dumps (from extract_pptx_text.py) slide by slide.

usage: py -3 docs/final/handover-evidence/diff_slides_text.py <before.txt> <after.txt> [<first> <last>]
Prints, for every slide, IDENTICAL or CHANGED; with <first> <last> it also states whether that range
(the experiment slides) is identical, and exits 1 if it is not.
"""
import difflib
import re
import sys


def slides(path):
    text = open(path, encoding="utf-8").read()
    parts = re.split(r"^=== slide (\d+) ===\n", text, flags=re.M)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}


def main():
    a, b = slides(sys.argv[1]), slides(sys.argv[2])
    print("slides before:", len(a), "after:", len(b))
    changed = []
    for n in sorted(set(a) | set(b)):
        same = a.get(n) == b.get(n)
        print(f"slide {n}: {'IDENTICAL' if same else 'CHANGED'}")
        if not same:
            changed.append(n)
    for n in changed:
        print(f"\n--- diff of slide {n} ---")
        for line in difflib.unified_diff(a.get(n, "").splitlines(), b.get(n, "").splitlines(), lineterm="", n=0):
            if not line.startswith(("---", "+++")):
                print(line)
    if len(sys.argv) > 4:
        lo, hi = int(sys.argv[3]), int(sys.argv[4])
        bad = [n for n in range(lo, hi + 1) if a.get(n) != b.get(n)]
        print(f"\nslides {lo}-{hi}:", "IDENTICAL" if not bad else f"CHANGED {bad}")
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
