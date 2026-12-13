"""Scans for W-MVP-HANDOVER (A-1(a), A-2(e), A-3(d)).

usage: py -3 docs/final/handover-evidence/scan_handover.py <section>
  baseline   every line in DESIGN.md, README.md and docs/final (devlog/ and video/build/ excluded) that
             mentions 058b19e, B4 or 17,382 / 17382, with a first-pass label (see LABELS); lines labelled
             REVIEW are read by hand and classified in the worklog
  terms      prohibited-claim terms (P90, percentile, official warning, Google Maps accuracy, files only on
             the user's computer, validated turnaround heuristic) in the same files, with the line text
  private    absolute local paths, the current user's home-folder name and e-mail addresses in the same
             files plus docs/final/handover-evidence; the home-folder name is read at run time and never
             printed
Only text files are scanned (.md .html .tex .py .txt .json .srt .bib).
"""
import os
import re
import subprocess
import sys

ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
EXT = (".md", ".html", ".tex", ".py", ".txt", ".json", ".srt", ".bib")


def files(extra=()):
    out = ["DESIGN.md", "README.md"]
    for base, dirs, names in os.walk(os.path.join(ROOT, "docs", "final")):
        rel = os.path.relpath(base, ROOT).replace("\\", "/")
        if rel.startswith("docs/final/devlog") or rel.startswith("docs/final/video/build"):
            dirs[:] = []
            continue
        if rel.startswith("docs/final/handover-evidence") and not extra:
            continue
        out += [f"{rel}/{n}" for n in sorted(names) if n.endswith(EXT)]
    return out


def lines(path):
    with open(os.path.join(ROOT, path), encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f, 1):
            yield i, line.rstrip("\n")


LABELS = [
    ("B4-QUALIFIED", re.compile(r"在 B4 上|B4 上的|B4 上執行|是 B4|B4（|B4 `|（B4|B4 的|B4 時|前一個基線 B4|B4 Freeze|B4\)|on B4|baseline B4")),
    ("HISTORY", re.compile(r"歷史|2026-12-0[5-9]|12/0[5-9]|紀錄|W-LIVE|W-AB12|W-FINAL|DOC-1[0-4]|issue-9[37]|derivation|decision-2026120")),
    ("SRC-EQUAL", re.compile(r"src/?.{0,12}(相同|equal)|與 B4 相同|同 B4|和 B4 相同|只差|85a5c5a")),
]


def baseline():
    pat = re.compile(r"058b19e|\bB4\b|17,382|17382")
    counts = {}
    for p in files():
        for i, t in lines(p):
            if not pat.search(t):
                continue
            label = next((name for name, rx in LABELS if rx.search(t)), "REVIEW")
            counts[label] = counts.get(label, 0) + 1
            print(f"{label}\t{p}:{i}\t{t.strip()[:160]}")
    print("# counts:", counts)


TERMS = {
    "P90 / percentile": re.compile(r"P90|百分位|percentile|分位數", re.I),
    "official warning": re.compile(r"警特報|官方警報|official warning", re.I),
    "Google Maps": re.compile(r"Google Maps", re.I),
    "files only on computer": re.compile(r"只留在|stay only|only on (the|your) (user'?s )?computer", re.I),
    "turnaround validated": re.compile(r"折返.{0,20}(已驗證|驗證過|validated)|(validated|已驗證).{0,20}折返"),
}


def terms():
    for p in files():
        for i, t in lines(p):
            for name, rx in TERMS.items():
                if rx.search(t):
                    print(f"{name}\t{p}:{i}\t{t.strip()[:200]}")


def private():
    home = os.path.basename(os.path.expanduser("~"))
    pats = {
        "absolute windows path": re.compile(r"\b[A-Za-z]:[\\/](?![\\/])"),
        "users folder": re.compile(r"(?i)[\\/](Users|home)[\\/][^\\/\s]+"),
        "e-mail": re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}"),
        "home-folder name": re.compile(re.escape(home), re.I) if len(home) > 2 else None,
    }
    n = 0
    for p in files(extra=True):
        for i, t in lines(p):
            for name, rx in pats.items():
                if rx is not None and rx.search(t):
                    n += 1
                    shown = t.strip()[:160]
                    if name == "home-folder name":
                        rest = re.sub(r"\[[\w.-]+/[\w.-]+\]\(https://github\.com/[\w.-]+|github\.com/[\w.-]+", "", t, flags=re.I)
                        only_url = not rx.search(rest)
                        shown = ("(line withheld; every occurrence is the public GitHub account in a github.com link)"
                                 if only_url else "(line withheld; occurrence outside a github.com link)")
                    print(f"{name}\t{p}:{i}\t{shown}")
    print("# hits:", n)


if __name__ == "__main__":
    {"baseline": baseline, "terms": terms, "private": private}[sys.argv[1]]()
