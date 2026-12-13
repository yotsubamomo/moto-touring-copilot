"""A-2(c): every interface element name used by the UI guide, the demo script, the slides builder and README
appears in the committed app/ sources of the baseline (texts.py, visual.py, page.py, results.py, mtc_demo/).

usage: py -3 docs/final/handover-evidence/check_element_names.py [rev]   (default 85a5c5a)
"""
import subprocess
import sys

REV = sys.argv[1] if len(sys.argv) > 1 else "85a5c5a"
NAMES = ["Mission Input", "Trip Planner", "Trip Result", "Validation & Replanning", "DEPARTURE CLOCK",
         "DAYLIGHT WINDOW", "MISSION VALIDATION", "VALIDATION MATRIX", "載入情境", "規劃", "回覆並繼續規劃",
         "尚未規劃", "代表性失敗候選", "重新規劃紀錄", "規劃結束", "示範情境（模擬）", "模擬", "原因摘要",
         "採用的條件", "逐條規則"]
DOCS = ["docs/final/ui-guide/index.html", "docs/final/live-demo-script.md", "docs/final/build_final_slides.py", "README.md"]


def main():
    files = subprocess.run(["git", "ls-tree", "-r", "--name-only", REV, "--", "app"], capture_output=True,
                           text=True).stdout.split()
    src = "\n".join(subprocess.run(["git", "show", f"{REV}:{f}"], capture_output=True).stdout.decode("utf-8", "replace")
                    for f in files if f.endswith(".py"))
    docs = {d: open(d, encoding="utf-8").read() for d in DOCS}
    ok = True
    for n in NAMES:
        in_src = n in src or n.upper() in src.upper()
        used = [d.split("/")[-1] for d, t in docs.items() if n.lower() in t.lower()]
        ok &= in_src
        print(f"{'OK ' if in_src else 'MISSING'}\t{n}\tused in: {', '.join(used) or '-'}")
    print("RESULT:", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
