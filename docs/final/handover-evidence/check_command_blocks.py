"""HG-7 / A-3(e): the fenced command blocks of README.md and DESIGN.md (§10) are byte-identical between a git
revision and the working tree (only the prose around them may change).

usage: py -3 docs/final/handover-evidence/check_command_blocks.py <rev>
"""
import re
import subprocess
import sys

def blocks(text):
    """Every fenced block (opening fence with any info string, up to the next bare closing fence), in order."""
    out, cur = [], None
    for line in text.replace("\r\n", "\n").split("\n"):
        s = line.strip()
        if cur is None and s.startswith("```"):
            cur = [line]
        elif cur is not None:
            cur.append(line)
            if s == "```":
                out.append("\n".join(cur))
                cur = None
    return out


def main():
    rev = sys.argv[1]
    ok = True
    for path in ("README.md", "DESIGN.md"):
        old = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True).stdout.decode("utf-8")
        new = open(path, encoding="utf-8").read()
        a, b = blocks(old), blocks(new)
        same = a == b
        ok &= same
        print(f"{path}: fenced blocks {rev} {len(a)}, working tree {len(b)}, identical: {same}")
        if not same:
            for i, (x, y) in enumerate(zip(a, b)):
                if x != y:
                    print("  first difference in block", i + 1)
                    break
    print("RESULT:", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
