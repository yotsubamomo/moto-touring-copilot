"""Build `mvp-plus.html`: a standalone local HTML version of `docs/cr/CR-02-mvp-plus.md`.

usage: .venv/Scripts/python.exe -X utf8 docs/cr/CR-02-art-direction/build_mvp_plus.py
The page needs no other file: the screenshots (`screens/layout/*.png` for the D13 comparison,
`screens/mvp-*.png` for the first version) and the check output (`checks.txt`) are embedded. Only the Markdown that the CR uses is converted (headings, paragraphs,
quotes, tables, nested lists, code, bold, links, strike-through); no third-party package.
"""
from __future__ import annotations

import base64
import re
from html import escape as E
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "CR-02-mvp-plus.md"
OUT = HERE / "mvp-plus.html"

SHOTS = (("mvp-initial.png", "Initial Page"),
         ("mvp-s01-trip.png", "S-01・Trip Result"),
         ("mvp-s01-validation.png", "S-01・Validation & Replanning"),
         ("mvp-s06-trip.png", "S-06・Trip Result"),
         ("mvp-s06-validation.png", "S-06・Validation & Replanning"))


def inline(text: str) -> str:
    codes: list[str] = []

    def keep(m: re.Match) -> str:
        codes.append(f"<code>{E(m.group(1))}</code>")
        return f"\x00{len(codes) - 1}\x00"
    s = E(re.sub(r"`([^`]+)`", keep, text), quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"~~(.+?)~~", r"<s>\1</s>", s)

    def link(m: re.Match) -> str:
        href = m.group(2)
        if not href.startswith("http"):
            return f"<code>{m.group(1)}</code>"          # repo-relative file: shown, not linked
        return f'<a href="{href}">{m.group(1)}</a>'
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, s)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


def table(rows: list[str]) -> str:
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], cells[2:]
    h = "".join(f"<th>{inline(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
    return f'<div class="tw"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def lists(rows: list[str]) -> str:
    items: list[list] = []        # [indent, tag, text]
    for r in rows:
        m = re.match(r"(\s*)([-*]|\d+\.)\s+(.*)", r)
        if m:
            items.append([len(m.group(1)), "ol" if m.group(2)[0].isdigit() else "ul", m.group(3)])
        elif items:               # continuation line of the previous item
            items[-1][2] += " " + r.strip()

    def render(start: int, indent: int) -> tuple[str, int]:
        tag, out, i = items[start][1], [], start
        while i < len(items) and items[i][0] == indent:
            text, i = inline(items[i][2]), i + 1
            child = ""
            if i < len(items) and items[i][0] > indent:
                child, i = render(i, items[i][0])
            out.append(f"<li>{text}{child}</li>")
        return f"<{tag}>{''.join(out)}</{tag}>", i

    html, i = [], 0
    while i < len(items):
        part, i = render(i, items[i][0])
        html.append(part)
    return "".join(html)


def convert(md: str) -> tuple[str, str, list[tuple[str, str]]]:
    lines = md.splitlines()
    html, toc, title = [], [], ""
    i = 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        if ln.startswith("#"):
            level = len(ln) - len(ln.lstrip("#"))
            text = ln[level:].strip()
            if level == 1:
                title = text
            else:
                hid = f"h{len(toc)}"
                if level == 2:
                    toc.append((hid, text))
                html.append(f'<h{level} id="{hid}">{inline(text)}</h{level}>')
                if level == 3 and text.startswith("2.3"):
                    html.append("__LAYOUTS__")
                if level == 2 and text.startswith("6."):
                    html.append("__SHOTS__")
            i += 1
        elif ln.startswith(">"):
            block = []
            while i < len(lines) and lines[i].startswith(">"):
                block.append(lines[i].lstrip("> "))
                i += 1
            html.append(f'<div class="note">{inline(" ".join(block))}</div>')
        elif ln.lstrip().startswith("|"):
            block = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                block.append(lines[i])
                i += 1
            html.append(table(block))
        elif re.match(r"\s*([-*]|\d+\.)\s", ln):
            block = []
            while i < len(lines) and lines[i].strip() and (re.match(r"\s*([-*]|\d+\.)\s", lines[i])
                                                          or lines[i].startswith("  ")):
                block.append(lines[i])
                i += 1
            html.append(lists(block))
        else:
            block = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#|>|\s*\||\s*([-*]|\d+\.)\s)", lines[i]):
                block.append(lines[i].strip())
                i += 1
            html.append(f"<p>{inline(' '.join(block))}</p>")
    return title, "\n".join(html), toc


def shots() -> str:
    figs = []
    for name, cap in SHOTS:
        p, q = HERE / "screens" / name, HERE / "screens" / name.replace(".png", "-low.png")
        if not p.exists():
            continue
        imgs = f'<img loading="lazy" alt="{E(cap)}" src="data:image/png;base64,{base64.b64encode(p.read_bytes()).decode()}">'
        low = ""
        if q.exists():
            low = (f'<img loading="lazy" alt="{E(cap)}（低對比模擬）" '
                   f'src="data:image/png;base64,{base64.b64encode(q.read_bytes()).decode()}">')
        figs.append(f'<figure class="shot" data-low="{1 if low else 0}"><figcaption>{E(cap)}</figcaption>'
                    f'<div class="pair"><div class="std">{imgs}</div>{f"<div class=low>{low}</div>" if low else ""}</div></figure>')
    return ('<div class="gallery"><div class="gbar"><b>第一版的完整頁面截圖</b>（Centered，寬 1100 px；AC-9 的低對比模擬）'
            '<label><input type="checkbox" id="lowtoggle"> 並排顯示低對比模擬（D7）</label></div>'
            + "".join(figs) + "</div>")


PAGES = (("initial", "Initial Page"), ("s01-trip", "S-01・Trip Result"), ("s01-validation", "S-01・Validation"),
         ("s06-trip", "S-06・Trip Result"), ("s06-validation", "S-06・Validation"))
WINDOWS = ((1920, 1080), (1366, 768))


def layouts() -> str:
    """D13: Centered and Wide side by side, per window and page (screens/layout/*.png)."""
    figs = []
    for w, h in WINDOWS:
        for key, cap in PAGES:
            cols = []
            for layout, name in (("centered", "Centered MVP+"), ("wide", "Wide MVP+")):
                p = HERE / "screens" / "layout" / f"{layout}-{w}-{key}.png"
                if not p.exists():
                    continue
                cols.append(f'<div class="lcol"><div class="lname">{name}</div><div class="lframe">'
                            f'<img loading="lazy" alt="{name} {w}×{h} {E(cap)}" '
                            f'src="data:image/png;base64,{base64.b64encode(p.read_bytes()).decode()}"></div></div>')
            figs.append(f'<figure class="lshot" data-w="{w}" data-p="{key}"><figcaption>{E(cap)}・{w}×{h}</figcaption>'
                        f'<div class="lpair">{"".join(cols)}</div></figure>')
    wbtn = "".join(f'<button type="button" data-w="{w}"{" class=on" if i == 1 else ""}>{w}×{h}</button>'
                   for i, (w, h) in enumerate(WINDOWS))
    pbtn = "".join(f'<button type="button" data-p="{k}"{" class=on" if i == 0 else ""}>{E(c)}</button>'
                   for i, (k, c) in enumerate(PAGES))
    return ('<div class="layouts"><div class="lbar"><span><b>視窗</b> ' + wbtn + '</span><span><b>畫面</b> ' + pbtn +
            '</span></div><p class="lhint">完整頁面截圖；橘色虛線是該視窗的首屏底部。每張圖可以在框內捲動。'
            '截圖仍是現行的 TX-APP-IDLE 文字（F-9）。</p>' + "".join(figs) + "</div>")


CSS = """
:root{--bg:#F4F2EE;--ink:#1B2328;--mut:#5E676B;--line:#DDD7CC;--acc:#A24B0E;--sig:#FFB547;--dark:#0D1417}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.75 "Microsoft JhengHei","PingFang TC","Noto Sans TC",sans-serif}
header{background:var(--dark);color:#ECF1F2;padding:34px 0 26px;border-bottom:3px solid var(--sig)}
.wrap{max-width:1080px;margin:0 auto;padding:0 24px}
.eyebrow{font:600 12px/1 Bahnschrift,"Segoe UI",sans-serif;letter-spacing:.14em;color:var(--sig)}
header h1{font-size:28px;line-height:1.35;margin:10px 0 12px}
.badges span{display:inline-block;font-size:13px;padding:3px 10px;margin:0 6px 6px 0;border:1px solid #2B3B41;color:#C9D6D9}
.badges .warn{border-color:var(--sig);color:var(--sig)}
nav{position:sticky;top:0;z-index:3;background:#F4F2EEf2;border-bottom:1px solid var(--line);backdrop-filter:blur(4px)}
nav .wrap{display:flex;gap:2px;overflow-x:auto;padding-top:7px;padding-bottom:7px}
nav a{white-space:nowrap;font-size:13.5px;color:#3A4348;text-decoration:none;padding:3px 9px;border-radius:4px}
nav a:hover{background:#0000000d}
main{padding:10px 0 60px}
h2{font-size:22px;margin:42px 0 12px;padding-top:8px;border-top:1px solid var(--line)}
h3{font-size:18px;margin:26px 0 8px}
.note{background:#fff;border-left:4px solid var(--acc);padding:12px 16px;margin:18px 0;color:#30393D}
code{font:13.5px Consolas,monospace;background:#E9E5DD;padding:1px 5px;border-radius:3px}
.tw{overflow-x:auto;margin:12px 0}
table{border-collapse:collapse;width:100%;background:#fff;font-size:14.5px;line-height:1.6}
th,td{border:1px solid var(--line);padding:7px 10px;vertical-align:top;text-align:left}
th{background:#ECE8E0;font-weight:700}
td:first-child{white-space:nowrap}
ul,ol{padding-left:24px}li{margin:3px 0}
.gallery{margin:18px 0}
.gbar{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px}
.gbar label{font-size:14px;cursor:pointer}
.shot{margin:14px 0;background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px}
.shot figcaption{font-weight:700;font-size:14.5px;margin-bottom:8px}
.pair{display:flex;gap:10px;justify-content:center;align-items:flex-start}
.pair img{display:block;max-width:100%;height:auto;border:1px solid var(--line)}
.std{max-width:620px}.low{display:none;max-width:520px}
body.showlow .low{display:block}body.showlow .std{max-width:520px}
.layouts{margin:14px 0 22px}
.lbar{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;position:sticky;top:44px;z-index:2;background:#F4F2EEf2;padding:6px 0}
.lbar button{font:13px "Microsoft JhengHei",sans-serif;border:1px solid var(--line);background:#fff;padding:3px 10px;margin:2px;border-radius:4px;cursor:pointer}
.lbar button.on{background:var(--dark);color:#fff;border-color:var(--dark)}
.lhint{font-size:13.5px;color:var(--mut);margin:4px 0 8px}
.lshot{display:none;margin:0;background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px}
.lshot.show{display:block}
.lshot figcaption{font-weight:700;font-size:14.5px;margin-bottom:8px}
.lpair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.lname{font:700 13px/1.4 Bahnschrift,"Segoe UI",sans-serif;letter-spacing:.06em;margin-bottom:4px}
.lframe{max-height:900px;overflow:auto;border:1px solid var(--line);background:var(--dark)}
.lframe img{display:block;width:100%;height:auto}
@media (max-width:760px){.lpair{grid-template-columns:1fr}}
pre.checks{white-space:pre-wrap;font:12.5px/1.5 Consolas,monospace;background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px;max-height:460px;overflow:auto}
footer{font-size:13px;color:var(--mut);border-top:1px solid var(--line);padding:18px 0 40px}
@media print{nav,.gbar label{display:none}body{background:#fff}.shot{break-inside:avoid}}
"""


JS = """document.getElementById('lowtoggle')?.addEventListener('change',e=>document.body.classList.toggle('showlow',e.target.checked));
(()=>{const st={w:'1366',p:'initial'};const show=()=>{document.querySelectorAll('.lshot').forEach(f=>f.classList.toggle('show',f.dataset.w===st.w&&f.dataset.p===st.p));
document.querySelectorAll('.lbar button').forEach(b=>b.classList.toggle('on',(b.dataset.w&&b.dataset.w===st.w)||(b.dataset.p&&b.dataset.p===st.p)));};
document.querySelectorAll('.lbar button').forEach(b=>b.addEventListener('click',()=>{if(b.dataset.w)st.w=b.dataset.w;if(b.dataset.p)st.p=b.dataset.p;show();}));show();})();"""


def build() -> str:
    title, body, toc = convert(SRC.read_text(encoding="utf-8"))
    body = body.replace("__SHOTS__", shots(), 1).replace("__LAYOUTS__", layouts(), 1)
    checks = HERE / "checks.txt"
    if checks.exists():
        body += ('<h2 id="checks">附錄：一致性與限制的檢查 <small>（check_ridgeline.py 的輸出）</small></h2>'
                 f'<pre class="checks">{E(checks.read_text(encoding="utf-8"))}</pre>')
        toc.append(("checks", "附錄 檢查輸出"))
    nav = "".join(f'<a href="#{h}">{E(re.sub(r"[（(].*$", "", t).strip())}</a>' for h, t in toc)
    return f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><style>{CSS}</style></head><body>
<header><div class="wrap"><div class="eyebrow">CR-02 / MVP+ / PROPOSAL FOR PROJECT OWNER REVIEW</div>
<h1>{inline(title)}</h1>
<div class="badges"><span class="warn">ACCEPTED：Wide MVP+（D13）；已批准 Production Implementation</span><span>B4 Freeze 有效；不修改 src/、app/、tests/</span><span>資料全部是示範的合成資料</span><span>2026-12-12</span></div></div></header>
<nav><div class="wrap">{nav}</div></nav>
<main><div class="wrap">
{body}
</div></main>
<footer><div class="wrap">由 docs/cr/CR-02-mvp-plus.md 產生（build_mvp_plus.py）；Markdown 是正本。本頁不需要其他檔案即可開啟，圖片以內嵌方式提供。</div></footer>
<script>{JS}</script>
</body></html>"""


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print("wrote", OUT, OUT.stat().st_size, "bytes")
