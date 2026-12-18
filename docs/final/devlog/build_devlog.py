"""Export the development conversation log (final deliverable 6) as sanitised Markdown.

Scope (acceptor decisions, 2026-12-06 and 2026-12-18 D-127): the main conversation of
the moto-touring-copilot Claude Code sessions on this computer, plus the proposal-stage
technical review session; no subagent or Codex transcripts. Tool outputs, thinking
blocks, system reminders and hook output are dropped; each tool call becomes one line.

Run from the repository root:  py -3 -I -X utf8 docs/final/devlog/build_devlog.py
Self-test on synthetic text:   py -3 -I -X utf8 docs/final/devlog/build_devlog.py --self-test

Reads  docs/final/devlog/names.local.json   people to mask (ignored by git, required)
       docs/final/devlog/omit.local.json    passages to leave out (ignored by git, required)
       docs/final/devlog/review.local.json  terms for the review list (ignored, optional)
Writes docs/final/devlog/sessions/          session files, 00-INDEX.md, the review list and
                                            the zip to hand in (ignored by git)
       docs/final/devlog/scan-report.md     counts and line numbers only
"""
import datetime as dt
import glob
import json
import os
import re
import sys
import zipfile
from collections import Counter

HOME = os.path.expanduser("~")
USER = os.path.basename(HOME)
PUBLIC_HANDLE = "yotsubamomo"  # GitHub account of the public repository; kept
PROJECTS = os.path.join(HOME, ".claude", "projects")
REPO_DIR = "D--nchu-2026-AIoT-git-repository-moto-touring-copilot"
OUT = os.path.join("docs", "final", "devlog")
SESS_OUT = os.path.join(OUT, "sessions")
NAMES_FILE = os.path.join(OUT, "names.local.json")
OMIT_FILE = os.path.join(OUT, "omit.local.json")
REVIEW_FILE = os.path.join(OUT, "review.local.json")
TZ = dt.timezone(dt.timedelta(hours=8))

# (session id prefix, project folder, label), in chronological order. When a session was
# forked from an earlier one, the shared records are exported only with the earlier one.
SESSIONS = [
    ("206fd971", "D--nchu-2026-AIoT-git-repository-aiot-classwork", "Proposal technical review"),
    ("6ccb50de", REPO_DIR, "Documentation review"),
    ("2d8ad5bb", REPO_DIR, "Bindings m3 re-verification and Codex probe"),
    ("32ed0548", REPO_DIR, "OC-1 first Formal run (Orchestrator)"),
    ("f05b836a", REPO_DIR, "OC-1 Formal run Orchestrator"),
    ("21a3a31b", REPO_DIR, "Formal Run Readiness Review"),
    ("4aa33b53", REPO_DIR, "OC-1 second Formal run Orchestrator and final deliverables"),
    ("d003945e", REPO_DIR, "Presentation day and final submission"),
]
# Main sessions in the project folder that are left out on purpose.
EXCLUDED = {"0653fa47": "thesis-standard evaluation, not development work on the project"}

# One-line topic per file for 00-INDEX.md.
TOPICS = {
    "2026-10-31_206fd971": "Proposal 階段的獨立技術與學術審查，套用修正並合併 PR #3",
    "2026-11-17_6ccb50de": "採用治理、接受 Bindings 與 Outcome Contract OC-1，請 Design Authority 推導第一批規格",
    "2026-11-17_2d8ad5bb": "在新 session 重新驗證 Bindings m3 的角色與 Codex 審查者",
    "2026-11-17_32ed0548": "第一次 Formal run 的待命 session，讀完交接文件後等待指派",
    "2026-11-17_f05b836a": "擔任 Orchestrator，執行 SPEC-B1 的第一張票 #7",
    "2026-11-17_21a3a31b": "Formal run 開始前的 readiness review 與 `.env`、receipts 的檢查",
    "2026-11-17_4aa33b53": "第二次 Formal run 開始，執行 SPEC-B1 其餘的票",
    "2026-11-18_4aa33b53": "第二次 Formal run 完成並 push；第三次 run 開始（E1 分析工具與路線工具）",
    "2026-11-19_4aa33b53": "SPEC-E1 各票的實作與審查（含保留行程的隔離評估），接著開始路線工具 SPEC-RTE",
    "2026-11-20_4aa33b53": "UI Delta Review 通過、E1 Lite 凍結準備、C3 真實 API 測試、選定模型，開始 Validator",
    "2026-11-21_4aa33b53": "Validator（SPEC-VAL）、Planner（SPEC-PLN）與 Streamlit 介面（SPEC-APP）的實作與審查",
    "2026-11-25_4aa33b53": "決定把主要審查者由 Codex 改為 agy，起草 Bindings m4",
    "2026-11-26_4aa33b53": "agy 的資格驗證（m5–m7）、介面 run 收尾，開始文件更新 run",
    "2026-11-27_4aa33b53": "E2 的規格與票、Bindings m8 與 m9、授權 API 額度與並行執行",
    "2026-11-28_4aa33b53": "E1 Lite 正式執行、Planner 真實 API 技術檢查、氣象署與加油站資料來源、E2 題庫",
    "2026-11-29_4aa33b53": "E2 題庫與凍結、跨縣市預報的處理，用量到上限前暫停",
    "2026-12-03_4aa33b53": "E2 Pilot 與正式 E2、知識庫與 GPX 匯入，排定到 12/16 的進度",
    "2026-12-04_4aa33b53": "正式入口的設定與公路詞彙、知識庫修正、W-LIVE-2 真實執行",
    "2026-12-05_4aa33b53": "OC-1 判定全部通過、合併 PR #71、知識庫引用的修正、老師更新繳交項目",
    "2026-12-06_4aa33b53": "期末簡報、會議論文、DIC3 與資訊圖表、第一次匯出對話 log、教學影片",
    "2026-12-07_4aa33b53": "系統啟動與示範模式的手動測試",
    "2026-12-09_4aa33b53": "現場報告的操作稿與演練，PR #100",
    "2026-12-10_4aa33b53": "給組員看的 UI 操作說明（HTML）與 PR #101",
    "2026-12-11_4aa33b53": "PR #101 的合併紀錄",
    "2026-12-12_4aa33b53": "介面重新設計 CR-02：設計探索、Ridgeline 方向、Wide MVP+ 的核准與實作",
    "2026-12-13_4aa33b53": "新介面合併（PR #102）、重建交付文件與影片、現場報告的簡報與精簡講稿",
    "2026-12-14_4aa33b53": "簡報第 10 頁的系統流程、用語修正與每頁五題問答",
    "2026-12-15_4aa33b53": "正式入口的實際操作練習、重新抓取氣象署資料、表單預填",
    "2026-12-16_4aa33b53": "報告前的簡報與問答定稿、20 頁版、報告當天的系統準備與 Agent 定義的討論",
    "2026-12-16_d003945e": "報告當天：重開系統、首頁換回、Agent 頁的修改，報告後收尾與 PR #111",
    "2026-12-18_d003945e": "期末繳交：檢查六項交付物、SDD 三頁、demo site、關閉 issue、論文作者與編譯、匯出本 log",
}

# ---------------------------------------------------------------- sanitising
HOME_RE = re.compile(r"(?i)(?:[a-z]:|/[a-z])?[\\/]+users[\\/]+" + re.escape(USER) + r"\b")
SCRATCH_RE = re.compile(r"<HOME>[\\/]+AppData[\\/]+Local[\\/]+Temp[\\/]+claude[\\/]+[^\\/\s]+[\\/]+[^\\/\s]+[\\/]+scratchpad")
SLUG_RE = re.compile(r"(?i)(users-)" + re.escape(USER) + r"(?![A-Za-z0-9])")
_tail = PUBLIC_HANDLE[len(USER):] if PUBLIC_HANDLE.lower().startswith(USER.lower()) else ""
# The user name anywhere, except inside the public GitHub handle.
USER_RE = re.compile(r"(?i)" + re.escape(USER) + (r"(?!" + re.escape(_tail) + r")" if _tail else ""))
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
SECRET_RES = [
    re.compile(r"sk-ant-[A-Za-z0-9_-]{8,}"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{30,}"),
    re.compile(r"\bglpat-[A-Za-z0-9_-]{16,}"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}(?:\.[A-Za-z0-9_-]+)?"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{16,}=*"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S),
    re.compile(r"(?i)\bCWA-[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}\b"),
]
KV_SECRET_RE = re.compile(r"(?i)\b([A-Z0-9_]*(?:API_?KEY|AUTHORIZATION|SECRET|PASSWORD|ACCESS_TOKEN))(\s*[=:]\s*)([^\s'\"`,;]{6,})")
# Decimal degrees in Taiwan's range with 3+ decimals (rider locations, track points).
COORD_RE = re.compile(r"(?<![\d.])(?:2[1-6]|1(?:19|2[0-3]))\.\d{3,}(?![\d])")
# A latitude,longitude pair with 2+ decimals, in either order.
PAIR_RE = re.compile(r"(?<![\d.])(?:2[1-6]\.\d{2,}\s*[,/， ]\s*1(?:19|2[0-3])\.\d{2,}|1(?:19|2[0-3])\.\d{2,}\s*[,/， ]\s*2[1-6]\.\d{2,})")
# Any decimal right after a latitude/longitude keyword, whatever its precision.
KW_COORD_RE = re.compile(r"(?i)((?:\blat(?:itude)?\b|\blon(?:gitude)?\b|\blng\b|北緯|東經|南緯|西經|緯度|經度)[\"'\s:=：約]{0,6})-?\d+(?:\.\d+)?")
COORD_LINE_RE = re.compile(r"(?i)\b(?:lat|lon|lng|latitude|longitude|coordinates?)\b|<COORD>|北緯|東經|緯度|經度|座標|坐標|小數")
LONG_NUM_RE = re.compile(r"(?<![\w<])\.\d{3,}|(?<![\w.<])\d{4,}(?:\.\d+)?")
TRACK_RE = re.compile(r"(?i)[\w\-.()]+\.(?:gpx|fit|tcx|kml)\b")
PRIV_PATH_RE = re.compile(r"(?i)data[\\/]+private[\\/]+[^\s'\"`)\]>|,;]+")
URL_QUERY_RE = re.compile(r"(https?://(?!(?:www\.)?youtube\.com/watch)[^\s?#'\"`)\]>]+)\?[^\s'\"`)\]>]+")
_URLCH = r"[A-Za-z0-9._~%!$&*+,;=:@/?#-]"
# Links that identify a private project, page or temporary tunnel.
PRIVATE_URL_RES = [
    re.compile(r"(?i)(?:https?://)?(?:www\.)?overleaf\.com/(?:project|read|docs)/" + _URLCH + "+"),
    re.compile(r"(?i)(?:https?://)?[a-z0-9-]+\.(?:trycloudflare\.com|ngrok(?:-free)?\.(?:app|io|dev)|loca\.lt|devtunnels\.ms)(?:/" + _URLCH + "*)?"),
    re.compile(r"(?i)https?://(?:www\.)?claude\.(?:ai|com)/(?:[a-z]+/)*(?:artifacts?|share|chat|code|session)/" + _URLCH + "+"),
    re.compile(r"(?i)https?://(?:docs|drive)\.google\.com/" + _URLCH + "+"),
    re.compile(r"(?i)https?://studio\.youtube\.com/" + _URLCH + "+"),
]
UUID_RE = re.compile(r"(?i)(?:\b(?:local|cse|session)_)?(?<![0-9a-f])[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?![0-9a-f])")
DEVICE_RE = re.compile(r"(?i)(device[\s_-]?id[\"'`\s:=：是為]{0,6})(?!<ID>)[0-9a-f]{6,}[0-9a-f-]*")
API_ID_RE = re.compile(r"\b(?:req|msg|toolu|srvtoolu|org|wrkspc|cse|session|sess|apikey|file|user|batch|msgbatch)_(?=[A-Za-z0-9]*\d)[A-Za-z0-9]{12,}\b")
IP_RE = re.compile(r"(?<![\d.])(?!127\.0\.0\.1|0\.0\.0\.0)(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![\d.])")

COUNTS = Counter()
NAME_RULES = []  # (regex, tag), filled by load_names()


def name_rules(people):
    """Regexes for Chinese names and for romanised names in either order and any separator."""
    sep = r"[\s,，.\-_–]{0,3}"
    rules = []
    for p in people:
        given = sep.join("(?:" + "|".join(map(re.escape, syl)) + ")" for syl in p.get("given", []))
        sur = "(?:" + "|".join(map(re.escape, p.get("surname", []))) + ")"
        pats = []
        if given and p.get("surname"):
            pats += [sur + sep + given, given + sep + sur]
        if given:
            pats.append(given)
        if pats:
            rules.append((re.compile(r"(?i)(?<![A-Za-z])(?:" + "|".join(pats) + r")(?![A-Za-z])"), p["tag"]))
        zh = [r"\s*".join(map(re.escape, n)) for n in sorted(p.get("zh", []), key=len, reverse=True)]
        for x in zh + p.get("extra", []):
            rules.append((re.compile(r"(?i)" + x), p["tag"]))
    return rules


def load_names():
    if not os.path.isfile(NAMES_FILE):
        sys.exit(f"missing {NAMES_FILE}: refusing to export without the list of names to mask")
    with open(NAMES_FILE, encoding="utf-8") as f:
        NAME_RULES[:] = name_rules(json.load(f)["people"])


def sanitise(text):
    def sub(regex, repl, s, key):
        s2, n = regex.subn(repl, s)
        COUNTS[key] += n
        return s2
    text = sub(HOME_RE, "<HOME>", text, "home path")
    text = SCRATCH_RE.sub("<scratchpad>", text)
    text = sub(EMAIL_RE, "<EMAIL>", text, "email")
    text = sub(SLUG_RE, r"\1<USER>", text, "OS user name")
    text = sub(USER_RE, "<USER>", text, "OS user name")
    for r, tag in NAME_RULES:
        text = sub(r, tag, text, "person name")
    for r in SECRET_RES:
        text = sub(r, "<SECRET>", text, "secret token")
    text, n = KV_SECRET_RE.subn(lambda m: m.group(1) + m.group(2) + "<SECRET>", text)
    COUNTS["key=value secret"] += n
    for r in PRIVATE_URL_RES:
        text = sub(r, "<URL>", text, "private URL")
    text = sub(UUID_RE, "<ID>", text, "UUID or tool id")
    text = sub(DEVICE_RE, r"\1<ID>", text, "UUID or tool id")
    text = sub(API_ID_RE, "<ID>", text, "UUID or tool id")
    text = sub(IP_RE, "<IP>", text, "IP address")
    text = sub(PRIV_PATH_RE, "data/private/<PATH>", text, "private data path")
    text = sub(TRACK_RE, "<TRACK_FILE>", text, "track file name")
    text = sub(PAIR_RE, "<COORD>", text, "coordinate")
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


# ---------------------------------------------------------------- marked omissions
# Group matters (group size, division of work, choice and order of the paper's authors) are
# left out by decision of the student (D-128). Every omission leaves this visible marker;
# the index states the category, the number and the files. The rules are in a local file
# because they would reveal the content.
MARK = "〔此處略去：組內事務〕"
OMIT = {"spans": [], "sentences": [], "keep": []}
SENTENCE_RE = re.compile(r".+?(?:[。！？；](?:\*\*|[」）])*|$)")
PREFIX_RE = re.compile(r"^\s*(?:(?:[-*>]|\d+\.|#+)\s+)*(?:`[\w.:-]+` — (?:recap: )?)?(?:\((?:sent while Claude was working|answer)\) )?")


def set_omit(cfg):
    for k in ("spans", "sentences"):
        OMIT[k] = [(re.compile(r.get("file", "")), re.compile(r["pattern"], re.M)) for r in cfg[k]]
    OMIT["keep"] = [re.compile(x) for x in cfg["keep"]]


def load_omit():
    if not os.path.isfile(OMIT_FILE):
        sys.exit(f"missing {OMIT_FILE}: refusing to export without the omission rules")
    with open(OMIT_FILE, encoding="utf-8") as f:
        set_omit(json.load(f))


def omit(text, name):
    """Replace group matters by MARK; neighbouring omissions become one marker."""
    for frx, rx in OMIT["spans"]:
        if frx.match(name):
            text = rx.sub(MARK, text)
    rules = [rx for frx, rx in OMIT["sentences"] if frx.match(name)]

    def sentence(m):
        x = m.group(0)
        if not any(rx.search(x) for rx in rules) or any(k.search(x.strip()) for k in OMIT["keep"]):
            return x
        return x[:len(x) - len(x.lstrip())] + MARK

    out = []
    for ln in text.split("\n"):
        if ln.startswith("|"):
            ln = "|".join(SENTENCE_RE.sub(sentence, c) for c in ln.split("|"))
        else:
            cut = PREFIX_RE.match(ln).end()
            ln = ln[:cut] + SENTENCE_RE.sub(sentence, ln[cut:])
        out.append(re.sub(f"{MARK}(?:\\s*{MARK})+", MARK, ln))
    lead = r"[ \t]*(?:(?:[-*>]|\d+\.|#+)[ \t]+)?"
    return re.sub(rf"(?m)^({lead}){MARK}[ \t]*(?:\n+{lead}{MARK}[ \t]*$)+", rf"\1{MARK}", "\n".join(out))


# ---------------------------------------------------------------- extraction
SYSREM_RE = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
DROP_TAG_RE = re.compile(r"<(local-command-stdout|local-command-stderr|local-command-caveat|task-notification"
                         r"|side-sessions-event|user-prompt-submit-hook|session-start-hook|command-message)>.*?</\1>", re.S)
CMD_RE = re.compile(r"<command-name>(.*?)</command-name>", re.S)
ARGS_RE = re.compile(r"<command-args>(.*?)</command-args>", re.S)
APP_PROMPT_RE = re.compile(r"<create-pr-command>.*?</create-pr-command>", re.S)
PASTE_RE = re.compile(r"<(/?)pasted_content\b[^>]*>")
SAID_RE = re.compile(r"the user said:\s*(.*)", re.S)
ANSWER_RE = re.compile(r"^(?:Your questions have been answered|The user answered):\s*(.*?)\s*(?:You can now continue with these answers in mind\.)?\s*$", re.S)


def clean_user_text(s):
    s = SYSREM_RE.sub("", s)
    s = APP_PROMPT_RE.sub("[app button: Create PR]", s)
    m, args = CMD_RE.search(s), ARGS_RE.search(s)
    s = DROP_TAG_RE.sub("", s)
    if m:
        s = ARGS_RE.sub("", CMD_RE.sub("", s)).strip()
        s = f"[command: {m.group(1).strip()}] {args.group(1).strip() if args else ''} {s}".strip()
    s = PASTE_RE.sub(lambda x: "[end of pasted content]" if x.group(1) else "[pasted content]", s)
    return s.strip()


def block_text(blocks):
    """Text of a content list; an image becomes a marker."""
    parts = []
    for b in blocks:
        if isinstance(b, dict) and b.get("type") == "text":
            parts.append(b.get("text") or "")
        elif isinstance(b, dict) and b.get("type") == "image":
            parts.append("[image]")
    return "\n".join(parts)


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


def question_line(inp):
    out = []
    for q in inp.get("questions", []):
        if isinstance(q, dict):
            opts = [str(o.get("label", "")) for o in q.get("options", []) if isinstance(o, dict)]
            out.append(" ".join(str(q.get("question", "")).split()) + (f" [options: {' | '.join(opts)}]" if opts else ""))
    return "- `AskUserQuestion` — " + " / ".join(out)


def tool_reply(text, is_question):
    """What the user said through a tool result: (role, markdown) or None."""
    text = text.strip()
    if "user doesn't want to proceed with this tool use" in text[:200]:
        m = SAID_RE.search(text)
        if m and m.group(1).startswith("[From the app, not the user:"):
            return "note", "*[The question card was closed by a chat message before the answers were submitted.]*"
        if m and m.group(1).strip():
            return "user", "(reply when declining a tool call) " + m.group(1).strip()
        return ("note", "*[The question was dismissed without an answer.]*") if is_question else None
    if is_question:
        m = ANSWER_RE.match(text)
        return "user", "(answer) " + (m.group(1) if m else text)
    return None


def extract(path, seen=None):
    """Yield (datetime, role, markdown) entries of the main conversation.

    `seen` holds the record uuids already exported from other sessions; they are skipped.
    """
    seen = seen if seen is not None else set()
    own, asked, first = set(), set(), True
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("isSidechain"):
                continue
            t = r.get("type")
            if t not in ("user", "assistant", "attachment"):
                continue
            if r.get("uuid"):
                if r["uuid"] in seen or r["uuid"] in own:
                    COUNTS["shared record skipped"] += 1
                    continue
                own.add(r["uuid"])
            when = ts_local(r.get("timestamp", ""))
            if t == "attachment":
                a = r.get("attachment") or {}
                if a.get("type") == "queued_command" and isinstance(a.get("origin"), dict) \
                        and a["origin"].get("kind") == "human":
                    p = a.get("prompt")
                    txt = clean_user_text(p if isinstance(p, str) else block_text(p or []))
                    if txt:
                        yield when, "user", "(sent while Claude was working) " + txt
                continue
            c = (r.get("message") or {}).get("content")
            blocks = [{"type": "text", "text": c}] if isinstance(c, str) else (c if isinstance(c, list) else [])
            if t == "user":
                if r.get("isMeta") or human_origin(r) is False:
                    continue
                for b in blocks:
                    if isinstance(b, dict) and b.get("type") == "tool_result":
                        res = b.get("content")
                        res = res if isinstance(res, str) else block_text(res or [])
                        said = tool_reply(res, b.get("tool_use_id") in asked)
                        if said:
                            yield when, said[0], said[1]
                txt = clean_user_text(block_text(blocks))
                if not txt:
                    continue
                if r.get("isCompactSummary") or txt.startswith("This session is being continued from a previous conversation"):
                    yield when, "note", "*[Context compaction: the earlier conversation was summarised; the summary is omitted.]*"
                elif re.fullmatch(r"\[Request interrupted by user[^\]]*\]", txt):
                    yield when, "note", "*[The user interrupted Claude.]*"
                elif first and txt.startswith("Background (from the session that started this one)"):
                    yield when, "user", "(opening prompt, drafted by the Claude session that started this one)\n\n" + txt
                else:
                    yield when, "user", txt
                first = False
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
                            asked.add(b.get("id"))
                            tools.append(question_line(inp))
                        else:
                            tools.append(tool_line(name, inp))
                if (r.get("message") or {}).get("model") == "<synthetic>":
                    if r.get("isApiErrorMessage") and texts:
                        yield when, "note", "*[" + texts[0].split("\n")[0] + "]*"
                    continue
                if texts:
                    yield when, "assistant", "\n\n".join(texts)
                for tl in tools:
                    yield when, "tool", tl
    seen |= own


# ---------------------------------------------------------------- output
def find(prefix, folder):
    hits = glob.glob(os.path.join(PROJECTS, folder, prefix + "*.jsonl"))
    return hits[0] if hits else None


def write(path, lines):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines).rstrip() + "\n")


def unlisted_sessions():
    """Main sessions in the project folder that are neither exported nor excluded."""
    known = {p for p, _, _ in SESSIONS} | set(EXCLUDED)
    files = glob.glob(os.path.join(PROJECTS, REPO_DIR, "*.jsonl"))
    return sorted(os.path.basename(p)[:8] for p in files if os.path.basename(p)[:8] not in known)


def main():
    load_names()
    load_omit()
    os.makedirs(SESS_OUT, exist_ok=True)
    for old in glob.glob(os.path.join(SESS_OUT, "*.md")) + glob.glob(os.path.join(SESS_OUT, "devlog-*.zip")):
        os.remove(old)
    index, seen = [], set()
    for prefix, folder, label in SESSIONS:
        path = find(prefix, folder)
        if not path:
            index.append((prefix, label, "NOT FOUND", 0, 0))
            continue
        days = {}
        skipped = COUNTS["shared record skipped"]
        for when, role, md in extract(path, seen):
            if when is None:
                COUNTS["entry without a timestamp"] += 1
                continue
            days.setdefault(when.date(), []).append((when, role, md))
        forked = COUNTS["shared record skipped"] > skipped
        for n, (day, items) in enumerate(sorted(days.items())):
            name = f"{day.isoformat()}_{prefix}.md"
            nu = sum(1 for _, r, _ in items if r == "user")
            na = sum(1 for _, r, _ in items if r == "assistant")
            lines = [f"# {label} — {day.isoformat()}", "",
                     f"Session `{prefix}` · {nu} user messages · {na} Claude replies · times in UTC+08:00.", ""]
            if forked and n == 0:
                lines += ["> This session was forked from an earlier one. The messages both share are exported only "
                          "once, in the file of the earlier session; this file starts after the fork.", ""]
            prev = None
            for when, role, md in items:
                if role == "tool":
                    if prev != "tool":
                        lines.append("")
                    lines.append(omit(sanitise(md), name))
                else:
                    head = {"user": "User", "assistant": "Claude", "note": "Note"}[role]
                    lines += ["", f"### {head} · {when:%H:%M}", "", omit(sanitise(md), name)]
                prev = role
            write(os.path.join(SESS_OUT, name), lines)
            index.append((prefix, label, name, nu, na))
    write_index(index)
    write_report(index)
    write_review()
    write_zip(index)
    missing = unlisted_sessions()
    if missing:
        print("WARNING: main sessions not listed in SESSIONS or EXCLUDED:", ", ".join(missing))


def omitted():
    """{file: number of markers} for the exported session files."""
    out = Counter()
    for name, _, line in session_lines():
        n = line.count(MARK) - line.count("「" + MARK + "」")  # a quoted marker is talk about the marker
        if n:
            out[name] += n
    return out


def write_index(index):
    marks = omitted()
    member = "" if not any("<MEMBER>" in line for _, _, line in session_lines()) else "、`<MEMBER>` 組員"
    out = ["# 對話開發 log — 索引", "",
           f"產生時間 {dt.datetime.now(TZ):%Y-%m-%d %H:%M}（UTC+08:00）。內容是 Moto Touring Copilot 開發時使用者與 Claude Code 的主對話。", "",
           "## 本匯出略去的內容", "",
           "這份 log 不是逐字的完整紀錄。略去的有三類：", "",
           "- **工具輸出與系統內容**：工具執行的結果、thinking、系統提示、任務通知、圖片，以及 subagent 的對話。每個工具呼叫保留一行摘要。",
           f"- **去識別化項目**：以標記取代。`<USER>` 使用者本人{member}、`<HOME>` 家目錄、`<ID>`／`<URL>`／`<IP>` 外部工具的識別碼、"
           "私人網址與位址、`<COORD>`／`<NUM>` 座標與座標行內的數字、`<SECRET>` 憑證、`<EMAIL>` 電子郵件、`<PATH>`／`<TRACK_FILE>` 私有資料的路徑與軌跡檔名。",
           f"- **組內事務**：談組內人數與組員分工、專題寫成一人或小組的說法、論文作者人選與順序的句子或段落，由學生決定略去。每一處都以 `{MARK}` 標示，"
           f"相鄰的幾句合併為一處，**共 {sum(marks.values())} 處，分布在 {len(marks)} 個檔**：" + "、".join(f"`{k}`（{v}）" for k, v in sorted(marks.items())) + "。", "",
           "## 檔案", "",
           "| 日期 | 檔案 | 主題 | 使用者訊息 | Claude 回覆 | 略去組內事務 |", "| --- | --- | --- | --- | --- | --- |"]
    for _, label, name, nu, na in sorted(index, key=lambda x: x[2]):
        out.append(f"| {name[:10]} | `{name}` | {TOPICS.get(name[:-3], label)} | {nu} | {na} | {marks.get(name, 0) or ''} |")
    out += ["", f"合計 {len(index)} 個檔，{sum(x[3] for x in index)} 則使用者訊息，{sum(x[4] for x in index)} 則 Claude 回覆。"]
    write(os.path.join(SESS_OUT, "00-INDEX.md"), out)


def write_zip(index):
    path = os.path.join(SESS_OUT, f"devlog-{dt.datetime.now(TZ):%Y%m%d}.zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in ["00-INDEX.md"] + [x[2] for x in index if x[2] != "NOT FOUND"]:
            z.write(os.path.join(SESS_OUT, name), name)
    print("zip:", path, os.path.getsize(path), "bytes")


# Must be zero after sanitising.
MUST_BE_ZERO = {
    "secret token": re.compile("|".join(f"(?:{r.pattern.replace('(?i)', '')})" for r in SECRET_RES), re.I),
    "key=value secret": re.compile(KV_SECRET_RE.pattern.replace(r"([^\s'\"`,;]{6,})", r"(?!<SECRET>)([^\s'\"`,;]{6,})")),
    "coordinate (3+ decimals)": COORD_RE,
    "coordinate pair (2+ decimals)": PAIR_RE,
    "number after a lat/lon keyword": KW_COORD_RE,
    "track file name": re.compile(r"(?i)[\w\-()]\.(?:gpx|fit|tcx|kml)\b"),
    "data/private path": re.compile(r"(?i)data[\\/]+private[\\/]+(?!<PATH>)[\w.-]"),
    "email": EMAIL_RE,
    "home path": HOME_RE,
    "OS user name": USER_RE,
    "private URL": re.compile("|".join(f"(?:{r.pattern.replace('(?i)', '')})" for r in PRIVATE_URL_RES), re.I),
    "UUID": UUID_RE,
    "device id": DEVICE_RE,
    "IP address": IP_RE,
}
# Kept for human reading; expected to be non-zero.
KEYWORDS = {
    "key prefix mentioned (no key body)": re.compile(r"sk-ant-|\bgh[pousr]_|\bgithub_pat_|\bAKIA|\bAIza|\bCWA-|BEGIN [A-Z ]*PRIVATE KEY"),
    "lat/lon keyword": re.compile(r"(?i)\b(?:lat|lon|lng|latitude|longitude)\b|北緯|東經|緯度|經度"),
    "home/住家 keyword": re.compile(r"(?i)\bhome (?:address|location)\b|住家|住處|家裡|我家"),
}


def session_lines():
    for p in sorted(glob.glob(os.path.join(SESS_OUT, "20*.md"))):
        with open(p, encoding="utf-8") as f:
            for i, line in enumerate(f, 1):
                yield os.path.basename(p), i, line.rstrip("\n")


def name_hit(line):
    return any(r.search(line) for r, _ in NAME_RULES)


def write_report(index):
    zero = {k: [] for k in list(MUST_BE_ZERO) + ["person name", "group matter without a marker"]}
    words = {k: [] for k in KEYWORDS}
    total_lines = 0
    for name, i, line in session_lines():
        total_lines += 1
        for k, rx in MUST_BE_ZERO.items():
            if rx.search(line):
                zero[k].append(f"{name}:{i}")
        if name_hit(line):
            zero["person name"].append(f"{name}:{i}")
        if omit(line, name) != line:
            zero["group matter without a marker"].append(f"{name}:{i}")
        for k, rx in KEYWORDS.items():
            if rx.search(line):
                words[k].append(f"{name}:{i}")

    def table(hits):
        return ["| Pattern | Lines | First locations |", "| --- | --- | --- |"] + \
               [f"| {k} | {len(v)} | {', '.join(v[:12])}{' …' if len(v) > 12 else ''} |" for k, v in hits.items()]

    out = ["# Dev log export — scan report", "",
           f"Generated {dt.datetime.now(TZ):%Y-%m-%d %H:%M} (UTC+08:00) by `build_devlog.py`. Counts and line numbers only; no matched values.", "",
           "## Files", "", "| Session | Label | File | User msgs | Claude replies |", "| --- | --- | --- | --- | --- |"]
    out += [f"| `{a}` | {b} | {c} | {d} | {e} |" for a, b, c, d, e in index]
    out += ["", f"Files: {len(index)}. User messages: {sum(x[3] for x in index)}. Claude replies: {sum(x[4] for x in index)}. Lines: {total_lines}.", "",
            "Excluded main sessions: " + "; ".join(f"`{k}` ({v})" for k, v in EXCLUDED.items()) + ".", "",
            f"Records shared by a forked session and exported once: {COUNTS['shared record skipped']}. "
            f"Entries dropped for lack of a timestamp: {COUNTS['entry without a timestamp']}.", "",
            "## Marked omissions", "",
            f"Group matters left out by decision of the student, each with a visible marker: {sum(omitted().values())}.", "",
            "| File | Markers |", "| --- | --- |"] + [f"| {k} | {v} |" for k, v in sorted(omitted().items())] + ["",
            "## Replacements made", "", "| Category | Count |", "| --- | --- |"]
    out += [f"| {k} | {COUNTS.get(k, 0)} |" for k in ["home path", "OS user name", "person name", "email", "secret token", "key=value secret",
                                                    "private URL", "UUID or tool id", "IP address",
                                                    "private data path", "track file name", "coordinate",
                                                    "coordinate after keyword", "number on a coordinate line",
                                                    "URL query string"]]
    out += ["", "## Residual matches after sanitising", "", "Every row must be 0.", ""] + table(zero)
    out += ["", "## Keywords for human reading", "", "These rows are expected to be non-zero.", ""] + table(words)
    write(os.path.join(OUT, "scan-report.md"), out)
    bad = {k: len(v) for k, v in zero.items() if v}
    print("files", len(index), "user", sum(x[3] for x in index), "claude", sum(x[4] for x in index), "lines", total_lines)
    print("residual:", bad or "all 0")


def write_review():
    """The list the acceptor reads: terms from review.local.json with file and line numbers."""
    if not os.path.isfile(REVIEW_FILE):
        print("no review.local.json; review list not written")
        return
    with open(REVIEW_FILE, encoding="utf-8") as f:
        cfg = json.load(f)
    lines = list(session_lines())
    out = ["# 給使用者的審閱清單", "",
           f"產生時間 {dt.datetime.now(TZ):%Y-%m-%d %H:%M}（UTC+08:00）。自動規則抓不到、要由你判斷的項目。"
           "本檔不進 git，也不在繳交用的 zip 內。行號對應 `sessions/` 內同一次產生的檔案。", ""] + cfg.get("intro", []) + [""]
    for sec in cfg["sections"]:
        out += [f"## {sec['title']}", ""] + ([sec["note"], ""] if sec.get("note") else [])
        out += ["| 項目 | 行數 | 位置 | 說明 |", "| --- | --- | --- | --- |"]
        for it in sec["items"]:
            rx = re.compile(it["pattern"])
            hits = {}
            for name, i, line in lines:
                if rx.search(line) and (not it.get("file") or name.startswith(it["file"])):
                    hits.setdefault(name, []).append(i)
            n = sum(map(len, hits.values()))
            cap = it.get("max", 12)
            locs = [f"`{k}`:{','.join(map(str, v[:6]))}{'…' if len(v) > 6 else ''}" for k, v in hits.items()]
            out.append(f"| {it['label']} | {n} | {'<br>'.join(locs[:cap])}{'<br>…共 ' + str(len(locs)) + ' 個檔' if len(locs) > cap else ''} | {it.get('why', '')} |")
            if not n:
                print("review item without a hit:", it["label"])
        out.append("")
    write(os.path.join(SESS_OUT, "REVIEW-給使用者.md"), out)


# ---------------------------------------------------------------- self-test
def self_test():
    """Synthetic strings only: each must be masked, and the scan must catch the raw form."""
    NAME_RULES[:] = name_rules([
        {"tag": "<MEMBER>", "zh": ["王小明", "小明"], "surname": ["Wang"], "given": [["Hsiao", "Xiao"], ["Ming"]]}])
    u = USER
    hexid = "0a1b2c3d-1111-2222-3333-" + "0123456789ab"
    masked = {  # raw text: (MUST_BE_ZERO row or "person name", expected marker)
        "sk-" + "ant-api03-" + "Ab1_" * 8: ("secret token", "<SECRET>"),
        "ghp" + "_" + "a1B2" * 8: ("secret token", "<SECRET>"),
        "CWA" + "-12345678-ABCD-1234-ABCD-1234567890AB": ("secret token", "<SECRET>"),
        "ANTHROPIC_API_KEY=" + "abcdef123456": ("key=value secret", "<SECRET>"),
        "at 24.12345 today": ("coordinate (3+ decimals)", "<COORD>"),
        "pin 24.12, 120.67": ("coordinate pair (2+ decimals)", "<COORD>"),
        "北緯 24.1": ("number after a lat/lon keyword", "<COORD>"),
        "open ride-2026.gpx": ("track file name", "<TRACK_FILE>"),
        "data/private/x/y.json": ("data/private path", "<PATH>"),
        "mail a.b@example.com": ("email", "<EMAIL>"),
        f"C:\\Users\\{u}\\Downloads": ("home path", "<HOME>"),
        f"/c/Users/{u}/x": ("home path", "<HOME>"),
        f"projects/C--Users-{u}-foo": ("OS user name", "<USER>"),
        f"hi {u}.": ("OS user name", "<USER>"),
        "https://www.overleaf.com/project/64aa64aa64aa": ("private URL", "<URL>"),
        "see https://red-fox-12.trycloudflare.com/app": ("private URL", "<URL>"),
        "https://claude.ai/artifact/abc123": ("private URL", "<URL>"),
        f"local_{hexid}": ("UUID", "<ID>"),
        "deviceId 0badc0de-": ("device id", "<ID>"),
        "http://192.168.1.23:8501": ("IP address", "<IP>"),
        "王小明說": ("person name", "<MEMBER>"),
        "王 小明": ("person name", "<MEMBER>"),
        "小明": ("person name", "<MEMBER>"),
        "WANG,HSIAO-MING": ("person name", "<MEMBER>"),
        "Hsiao-Ming Wang": ("person name", "<MEMBER>"),
        "xiaoming wang": ("person name", "<MEMBER>"),
        "Wang Hsiao Ming": ("person name", "<MEMBER>"),
    }
    kept = ["https://github.com/yotsubamomo/moto-touring-copilot/pull/1", "https://youtu.be/kAsRXyvdqr4",
            "https://www.youtube.com/watch?v=kAsRXyvdqr4", "https://moto-touring-copilot.streamlit.app",
            "http://localhost:8501 and 127.0.0.1", "commit 85a5c5a", "MAPE 8.31% and 17.75%", "Wang et al."]
    fails = []
    for raw, (row, mark) in masked.items():
        caught = name_hit(raw) if row == "person name" else bool(MUST_BE_ZERO[row].search(raw))
        out = sanitise(raw)
        left = [k for k, rx in MUST_BE_ZERO.items() if rx.search(out)] + (["person name"] if name_hit(out) else [])
        if not caught or mark not in out or left:
            fails.append((row, "caught" if caught else "NOT CAUGHT", out, left))
    for raw in kept:
        if sanitise(raw) != raw:
            fails.append(("kept text changed", raw, sanitise(raw)))
    cases = [
        (clean_user_text("<system-reminder>x</system-reminder>\nhi"), "hi"),
        (clean_user_text("<command-name>/loop</command-name><command-message>loop</command-message><command-args>do it</command-args>"), "[command: /loop] do it"),
        (clean_user_text('<pasted_content id="1">\nA\n</pasted_content id="1">\nB'), "[pasted content]\nA\n[end of pasted content]\nB"),
        (tool_reply('Your questions have been answered: "Q"="A". You can now continue with these answers in mind.', True), ("user", '(answer) "Q"="A".')),
        (tool_reply("file contents", False), None),
        (tool_reply("The user doesn't want to proceed with this tool use. To tell you how to proceed, the user said:\nstop", False),
         ("user", "(reply when declining a tool call) stop")),
    ]
    set_omit({"spans": [{"file": "f1", "pattern": "、七人隊"}], "sentences": [{"pattern": "七人隊|seven-person"}], "keep": ["七人隊規則"]})
    cases += [
        (omit("甲。我們是七人隊。乙。", "f2"), f"甲。{MARK}乙。"),
        (omit("甲、七人隊、乙。", "f1"), f"甲{MARK}、乙。"),
        (omit("- 七人隊。七人隊！\n\n- 又是七人隊\n- 丙", "f2"), f"- {MARK}\n- 丙"),
        (omit("| 項目 | 七人隊 | 完成 |", "f2"), f"| 項目 | {MARK}| 完成 |"),
        (omit("- `Bash` — Find seven-person wording", "f2"), f"- `Bash` — {MARK}"),
        (omit("(sent while Claude was working) 七人隊？丁", "f2"), f"(sent while Claude was working) {MARK}丁"),
        (omit("這是七人隊規則。", "f2"), "這是七人隊規則。"),
    ]
    fails += [("extraction", got, want) for got, want in cases if got != want]
    print(f"self-test: {len(masked)} masked, {len(kept)} kept, {len(cases)} extraction cases; {len(fails)} failures")
    for x in fails:
        print("  FAIL", x)
    return not fails


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(0 if self_test() else 1)
    if not os.path.isdir(os.path.join("docs", "final")):
        sys.exit("run from the repository root")
    main()
