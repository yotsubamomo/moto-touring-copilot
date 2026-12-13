"""A-1(c): show that the Mermaid blocks, Algorithm 1, the §6 and §11 sections and the existing Change Log rows of
DESIGN.md are byte-identical between a git revision and the working tree.

usage: py -3 docs/final/handover-evidence/check_design_blocks.py <rev>
"""
import hashlib
import re
import subprocess
import sys


def blocks(text):
    out = {}
    for i, m in enumerate(re.finditer(r"```mermaid\n.*?```", text, re.S), 1):
        out[f"mermaid #{i}"] = m.group(0)
    m = re.search(r"```text\nAlgorithm 1 .*?```", text, re.S)
    out["Algorithm 1 (01-26)"] = m.group(0) if m else ""
    for name, head in (("§6", r"^## 6\. "), ("§11", r"^## 11\. ")):
        m = re.search(head + r".*?(?=^## \d+\. )", text, re.S | re.M)
        out[name] = m.group(0) if m else ""
    m = re.search(r"^## 13\. .*", text, re.S | re.M)
    out["§13 existing rows"] = m.group(0) if m else ""
    return out


def main():
    rev = sys.argv[1]
    old = subprocess.run(["git", "show", f"{rev}:DESIGN.md"], capture_output=True).stdout.decode("utf-8").replace("\r\n", "\n")
    new = open("DESIGN.md", encoding="utf-8").read().replace("\r\n", "\n")
    a, b = blocks(old), blocks(new)
    ok = True
    for k in a:
        if k == "§13 existing rows":
            # every line of the old §13 must still be present, in order, in the new §13
            ol, nl = a[k].split("\n"), b.get(k, "").split("\n")
            it = iter(nl)
            same = all(any(x == y for y in it) for x in ol)
            print(f"{k}: old lines {len(ol)}, new lines {len(nl)}, old lines kept in order: {same}")
            ok &= same
            continue
        h1 = hashlib.sha256(a[k].encode()).hexdigest()[:16]
        h2 = hashlib.sha256(b.get(k, "").encode()).hexdigest()[:16]
        same = a[k] == b.get(k) and a[k] != ""
        ok &= same
        print(f"{k}: {len(a[k])} chars, {rev} {h1}, working tree {h2}, identical: {same}")
    print("RESULT:", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
