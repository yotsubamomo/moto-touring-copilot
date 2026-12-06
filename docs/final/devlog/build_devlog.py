"""Export the development conversation log (final deliverable 6) as sanitised Markdown.

Scope (acceptor decision, 2026-12-06): the main conversation of the six
moto-touring-copilot Claude Code sessions on this computer, plus the proposal-stage
technical review session; no subagent or Codex transcripts. Tool outputs, thinking
blocks, system reminders and hook output are dropped; each tool call becomes one line.

Run from the repository root:  py -3 -I docs/final/devlog/build_devlog.py
Output: docs/final/devlog/sessions/*.md (ignored by git until the acceptor has
reviewed it) and docs/final/devlog/scan-report.md (counts and line numbers only).
"""
import datetime as dt
import glob
import json
import os
import re
import sys
from collections import Counter

HOME = os.path.expanduser("~")
USER = os.path.basename(HOME)
PROJECTS = os.path.join(HOME, ".claude", "projects")
REPO_DIR = "D--nchu-2026-AIoT-git-repository-moto-touring-copilot"
OUT = os.path.join("docs", "final", "devlog")
SESS_OUT = os.path.join(OUT, "sessions")
TZ = dt.timezone(dt.timedelta(hours=8))

# (session id prefix, project folder, label). The thesis-evaluation session (0653fa47)
# is unrelated to the project and is excluded.
SESSIONS = [
    ("206fd971", "D--nchu-2026-AIoT-git-repository-aiot-classwork", "Proposal technical review"),
    ("6ccb50de", REPO_DIR, "Documentation review"),
    ("2d8ad5bb", REPO_DIR, "Bindings m3 re-verification and Codex probe"),
    ("32ed0548", REPO_DIR, "OC-1 first Formal run (Orchestrator)"),
    ("f05b836a", REPO_DIR, "OC-1 Formal run Orchestrator"),
    ("21a3a31b", REPO_DIR, "Formal Run Readiness Review"),
    ("4aa33b53", REPO_DIR, "OC-1 second Formal run Orchestrator and final deliverables"),
]

# ---------------------------------------------------------------- sanitising
HOME_RE = re.compile(r"(?i)(?:[a-z]:|/[a-z])?[\\/]+users[\\/]+" + re.escape(USER) + r"\b")
SCRATCH_RE = re.compile(r"<HOME>[\\/]+AppData[\\/]+Local[\\/]+Temp[\\/]+claude[\\/]+[^\\/\s]+[\\/]+[^\\/\s]+[\\/]+scratchpad")
USER_RE = re.compile(r"(?i)(?<![\w.-])" + re.escape(USER) + r"(?![\w-])")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
SECRET_RES = [
    re.compile(r"sk-ant-[A-Za-z0-9_-]{8,}"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{30,}"),
    re.compile(r"\bCWA-[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}\b"),
]
KV_SECRET_RE = re.compile(r"(?i)\b([A-Z0-9_]*(?:API_?KEY|AUTHORIZATION|SECRET|PASSWORD|ACCESS_TOKEN))(\s*[=:]\s*)([^\s'\"`,;]{6,})")
# Decimal degrees in Taiwan's range with 3+ decimals (rider locations, track points).
COORD_RE = re.compile(r"(?<![\d.])(?:2[1-6]|1(?:19|2[0-3]))\.\d{3,}(?![\d])")
# Any decimal right after a latitude/longitude keyword, whatever its precision.
KW_COORD_RE = re.compile(r"(?i)((?:\blat(?:itude)?\b|\blon(?:gitude)?\b|\blng\b|北緯|東經|南緯|西經|緯度|經度)[\"'\s:=：約]{0,6})-?\d+(?:\.\d+)?")
COORD_LINE_RE = re.compile(r"(?i)\b(?:lat|lon|lng|latitude|longitude|coordinates?)\b|<COORD>|北緯|東經|緯度|經度|座標|坐標|小數")
LONG_NUM_RE = re.compile(r"(?<![\w<])\.\d{3,}|(?<![\w.<])\d{4,}(?:\.\d+)?")
TRACK_RE = re.compile(r"(?i)[\w\-.()]+\.(?:gpx|fit|tcx|kml)\b")
PRIV_PATH_RE = re.compile(r"(?i)data[\\/]+private[\\/]+[^\s'\"`)\]>|,;]+")
URL_QUERY_RE = re.compile(r"(https?://[^\s?#'\"`)\]>]+)\?[^\s'\"`)\]>]+")

COUNTS = Counter()


def sanitise(text):
    def sub(regex, repl, s, key):
        s2, n = regex.subn(repl, s)
        COUNTS[key] += n
        return s2
    text = sub(HOME_RE, "<HOME>", text, "home path")
    text = SCRATCH_RE.sub("<scratchpad>", text)
    text = sub(USER_RE, "<USER>", text, "OS user name")
    text = sub(EMAIL_RE, "<EMAIL>", text, "email")
    for r in SECRET_RES:
        text = sub(r, "<SECRET>", text, "secret token")
    text, n = KV_SECRET_RE.subn(lambda m: m.group(1) + m.group(2) + "<SECRET>", text)
    COUNTS["key=value secret"] += n
    text = sub(PRIV_PATH_RE, "data/private/<PATH>", text, "private data path")
    text = sub(TRACK_RE, "<TRACK_FILE>", text, "track file name")
    text = sub(COORD_RE, "<COORD>", text, "coordinate")
    text, n = KW_COORD_RE.subn(lambda m: m.group(1) + "<COORD>", text)
    COUNTS["coordinate after keyword"] += n
    # On lines that talk about coordinates, also hide fractional parts and long digit runs.
    out_lines = []
    for ln in text.split("\n"):
        if COORD_LINE_RE.search(ln):
            ln, n = LONG_NUM_RE.subn("<NUM>", ln)
            COUNTS["number on a coordinate line"] += n
        out_lines.append(ln)
    text = "\n".join(out_lines)
    text = sub(URL_QUERY_RE, r"\1?<QUERY>", text, "URL query string")
    return text


# ---------------------------------------------------------------- extraction
SYSREM_RE = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
DROP_TAG_RE = re.compile(r"<(local-command-stdout|local-command-caveat|task-notification|command-message|command-args)>.*?</\1>", re.S)
CMD_RE = re.compile(r"<command-name>(.*?)</command-name>", re.S)


def clean_user_text(s):
    s = SYSREM_RE.sub("", s)
    m = CMD_RE.search(s)
    s = DROP_TAG_RE.sub("", s)
    if m:
        s = CMD_RE.sub("", s).strip()
        s = (f"[command: {m.group(1).strip()}] " + s).strip()
    return s.strip()


def rel(path):
    p = str(path or "").replace("\\", "/")
    for marker in ("moto-touring-copilot/",):
        i = p.find(marker)
        if i >= 0:
            return p[i + len(marker):] or "."
    return p


def short(s, n=140):
    s = " ".join(str(s or "").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def tool_line(name, inp):
    inp = inp if isinstance(inp, dict) else {}
    base = name.split("__")[-1] if name.startswith("mcp__") else name
    if name in ("Bash", "PowerShell"):
        detail = inp.get("description") or "(command)"
    elif name in ("Read", "Edit", "Write", "NotebookEdit"):
        detail = rel(inp.get("file_path") or inp.get("notebook_path"))
    elif name == "Grep":
        detail = f"`{short(inp.get('pattern'), 60)}` in {rel(inp.get('path') or '.')}"
    elif name == "Glob":
        detail = f"`{short(inp.get('pattern'), 60)}`"
    elif name == "Agent":
        detail = f"{inp.get('subagent_type') or 'general-purpose'}: {inp.get('description') or ''}"
    elif name == "Skill":
        detail = inp.get("skill") or ""
    elif name == "ToolSearch":
        detail = short(inp.get("query"), 80)
    elif base == "wrap_up":
        detail = "recap: " + short(inp.get("recap"), 300)
    elif base in ("navigate", "preview_start") and inp.get("url"):
        detail = re.sub(r"^(https?://[^/]+).*$", r"\1/…", str(inp.get("url")))
    elif base == "start_session":
        detail = short(inp.get("title"), 80)
    else:
        detail = ""
    return f"- `{base}`" + (f" — {short(detail, 320)}" if detail else "")


def human_origin(r):
    o = r.get("origin")
    if o is None:
        return None
    return isinstance(o, dict) and o.get("kind") == "human"


def ts_local(ts):
    try:
        return dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(TZ)
    except Exception:
        return None


def extract(path):
    """Yield (datetime, role, markdown) entries of the main conversation."""
    pending_ask = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("isSidechain"):
                continue
            t = r.get("type")
            when = ts_local(r.get("timestamp", ""))
            if t == "attachment":
                a = r.get("attachment") or {}
                if a.get("type") == "queued_command" and isinstance(a.get("origin"), dict) \
                        and a["origin"].get("kind") == "human" and isinstance(a.get("prompt"), str):
                    txt = clean_user_text(a["prompt"])
                    if txt:
                        yield when, "user", "(sent while Claude was working) " + txt
                continue
            if t not in ("user", "assistant"):
                continue
            c = (r.get("message") or {}).get("content")
            blocks = [{"type": "text", "text": c}] if isinstance(c, str) else (c if isinstance(c, list) else [])
            if t == "user":
                if r.get("isMeta"):
                    continue
                ho = human_origin(r)
                if ho is False:
                    continue
                parts = []
                for b in blocks:
                    if not isinstance(b, dict):
                        continue
                    if b.get("type") == "text":
                        parts.append(b.get("text") or "")
                    elif b.get("type") == "image":
                        parts.append("[image]")
                    elif b.get("type") == "tool_result" and b.get("tool_use_id") in pending_ask:
                        res = b.get("content")
                        if isinstance(res, list):
                            res = " ".join(x.get("text", "") for x in res if isinstance(x, dict))
                        pending_ask.pop(b.get("tool_use_id"))
                        yield when, "user", "(answer) " + short(res, 1500)
                txt = clean_user_text("\n".join(parts))
                if not txt:
                    continue
                if txt.startswith("This session is being continued from a previous conversation"):
                    yield when, "note", "*[Context compaction: the earlier conversation was summarised; the summary is omitted.]*"
                    continue
                yield when, "user", txt
            else:
                texts, tools = [], []
                for b in blocks:
                    if not isinstance(b, dict):
                        continue
                    if b.get("type") == "text" and (b.get("text") or "").strip():
                        texts.append(b["text"].strip())
                    elif b.get("type") == "tool_use":
                        name = b.get("name") or "?"
                        inp = b.get("input") or {}
                        if name == "AskUserQuestion":
                            pending_ask[b.get("id")] = True
                            qs = [q.get("question", "") for q in inp.get("questions", []) if isinstance(q, dict)]
                            tools.append("- `AskUserQuestion` — " + " / ".join(short(q, 300) for q in qs))
                        else:
                            tools.append(tool_line(name, inp))
                if texts:
                    yield when, "assistant", "\n\n".join(texts)
                for tl in tools:
                    yield when, "tool", tl


# ---------------------------------------------------------------- output
def find(prefix, folder):
    hits = glob.glob(os.path.join(PROJECTS, folder, prefix + "*.jsonl"))
    return hits[0] if hits else None


def main():
    os.makedirs(SESS_OUT, exist_ok=True)
    for old in glob.glob(os.path.join(SESS_OUT, "*.md")):
        os.remove(old)
    index = []
    for prefix, folder, label in SESSIONS:
        path = find(prefix, folder)
        if not path:
            index.append((prefix, label, "NOT FOUND", 0, 0))
            continue
        days = {}
        for when, role, md in extract(path):
            if when is None:
                continue
            days.setdefault(when.date(), []).append((when, role, md))
        for day, items in sorted(days.items()):
            name = f"{day.isoformat()}_{prefix}.md"
            nu = sum(1 for _, r, _ in items if r == "user")
            na = sum(1 for _, r, _ in items if r == "assistant")
            lines = [f"# {label} — {day.isoformat()}", "",
                     f"Session `{prefix}` · {nu} user messages · {na} Claude replies · times in UTC+08:00.", ""]
            prev = None
            for when, role, md in items:
                if role == "tool":
                    if prev != "tool":
                        lines.append("")
                    lines.append(sanitise(md))
                else:
                    head = {"user": "User", "assistant": "Claude", "note": "Note"}[role]
                    lines += ["", f"### {head} · {when:%H:%M}", "", sanitise(md)]
                prev = role
            with open(os.path.join(SESS_OUT, name), "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(lines).rstrip() + "\n")
            index.append((prefix, label, name, nu, na))
    write_report(index)


RESIDUAL = {
    "email": EMAIL_RE,
    "home path": HOME_RE,
    "OS user name": USER_RE,
    "coordinate-like pair (2+ decimals)": re.compile(r"(?<![\d.])2[1-6]\.\d{2,}\s*[,/ ]\s*1(?:19|2[0-3])\.\d{2,}"),
    "secret-like token": re.compile(r"sk-ant-|\bgh[pousr]_[A-Za-z0-9]{10,}|\bAKIA[0-9A-Z]{8,}|BEGIN [A-Z ]*PRIVATE KEY"),
    "lat/lon keyword": re.compile(r"(?i)\b(?:lat|lon|lng|latitude|longitude)\b|北緯|東經|緯度|經度"),
    "unmasked number after lat/lon keyword": re.compile(r"(?i)(?:\blat|\blon|\blng|北緯|東經|緯度|經度)[\"'\s:=：約]{0,6}-?\d"),
    "long number on a coordinate line": re.compile(r"(?i)(?=.*(?:\blat\b|\blon\b|北緯|東經|緯度|經度|座標|<COORD>)).*(?:(?<![\w<])\.\d{3,}|(?<![\w.<])\d{4,})"),
    "home/住家 keyword": re.compile(r"(?i)\bhome (?:address|location)\b|住家|住處|家裡"),
}


def write_report(index):
    hits = {k: [] for k in RESIDUAL}
    total_lines = 0
    for p in sorted(glob.glob(os.path.join(SESS_OUT, "*.md"))):
        with open(p, encoding="utf-8") as f:
            for i, line in enumerate(f, 1):
                total_lines += 1
                for k, rx in RESIDUAL.items():
                    if rx.search(line):
                        hits[k].append(f"{os.path.basename(p)}:{i}")
    out = ["# Dev log export — scan report", "",
           f"Generated {dt.datetime.now(TZ):%Y-%m-%d %H:%M} (UTC+08:00) by `build_devlog.py`. Counts and line numbers only; no matched values.", "",
           "## Files", "", "| Session | Label | File | User msgs | Claude replies |", "| --- | --- | --- | --- | --- |"]
    out += [f"| `{a}` | {b} | {c} | {d} | {e} |" for a, b, c, d, e in index]
    out += ["", f"Total lines: {total_lines}", "", "## Replacements made", "", "| Category | Count |", "| --- | --- |"]
    out += [f"| {k} | {COUNTS.get(k, 0)} |" for k in ["home path", "OS user name", "email", "secret token", "key=value secret",
                                                    "private data path", "track file name", "coordinate",
                                                    "coordinate after keyword", "number on a coordinate line",
                                                    "URL query string"]]
    out += ["", "## Residual matches after sanitising", "",
            "Lines that still match a risk pattern. The keyword rows are for human review and are expected to be non-zero.", "",
            "| Pattern | Lines | First locations |", "| --- | --- | --- |"]
    for k, v in hits.items():
        out.append(f"| {k} | {len(v)} | {', '.join(v[:12])}{' …' if len(v) > 12 else ''} |")
    with open(os.path.join(OUT, "scan-report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    if not os.path.isdir(os.path.join("docs", "final")):
        sys.exit("run from the repository root")
    main()
