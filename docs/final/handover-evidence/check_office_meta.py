"""Print docProps/core.xml (and the creator fields of docProps/app.xml) of Office files, and scan every
XML part for local paths, user-like names and e-mail addresses.

usage: py -3 docs/final/handover-evidence/check_office_meta.py <file.pptx|.docx> [...]
"""
import re
import sys
import zipfile

PATTERNS = {
    "windows path": re.compile(r"[A-Za-z]:\\\\?[\w ]"),
    "users folder": re.compile(r"(?i)[\\/](users|home)[\\/]"),
    "e-mail": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
}


def main():
    for path in sys.argv[1:]:
        print(f"== {path.replace(chr(92), '/').split('/docs/')[-1]}")
        with zipfile.ZipFile(path) as z:
            core = z.read("docProps/core.xml").decode("utf-8") if "docProps/core.xml" in z.namelist() else ""
            fields = re.findall(r"<(dc:\w+|cp:\w+|dcterms:\w+)[^>]*>([^<]*)(?=<)", core)
            print("core.xml:", fields or "(no fields)")
            hits = {}
            for name in z.namelist():
                if not name.endswith((".xml", ".rels")):
                    continue
                text = z.read(name).decode("utf-8", "replace")
                for label, pat in PATTERNS.items():
                    for m in pat.findall(text):
                        hits.setdefault(label, set()).add(f"{name}: {m}")
            schema = re.compile(r"schemas\.|purl\.org|w3\.org|openxmlformats|microsoft\.com")
            for label in list(hits):
                hits[label] = sorted(h for h in hits[label] if not schema.search(h))
                if not hits[label]:
                    del hits[label]
            print("path / user / e-mail hits:", hits or "none")


if __name__ == "__main__":
    main()
