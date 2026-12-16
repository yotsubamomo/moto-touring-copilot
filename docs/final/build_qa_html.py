"""Build the offline Q&A pages from the merged Q&A preparation
docs/final/final-slides-qa.md:

- docs/final/final-slides-qa.html: the full page (all 135 questions);
- docs/final/final-slides-qa-core.html: the core page: the wording rules
  (principle 6), the quick reference S1-S15 and, for each row, the full
  question of the first number in its "詳見" cell (a number already shown
  under an earlier row is not repeated). The selection is fixed by this rule,
  not picked by hand.

Run from the repository root (one run writes both pages):
    py -3 docs/final/build_qa_html.py

Needs markdown-it-py (not a project dependency; only its inline renderer is
used). Each page is one self-contained file: CSS and JavaScript are inline and
nothing is loaded from the network. Every text comes from the Markdown file
unchanged; the script only adds interface labels (filter, page navigation,
expand/collapse, links). The colours are the constants of
build_final_slides.py. Contracts: W-QA-HTML (D-107), worklog
docs/governance/records/worklog/20261216-qa-html.md; W-QA-CORE (D-108),
worklog docs/governance/records/worklog/20261216-qa-core.md.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "docs" / "final" / "final-slides-qa.md"
OUT = ROOT / "docs" / "final" / "final-slides-qa.html"
OUT_CORE = ROOT / "docs" / "final" / "final-slides-qa-core.html"

# Colours of docs/final/build_final_slides.py.
ASPHALT = "#1F2A30"
INK = "#22313A"
MUTED = "#5E6B73"
CARD = "#F1F4F5"
LINE = "#D5DCDF"
ORANGE = "#E8762C"
TEAL = "#3F7F86"

MD = MarkdownIt("commonmark", {"html": True})

UPDATED = "〔已更新〕"
PENDING = "待確認"


def inline(text: str) -> str:
    """Render one line of inline Markdown and mark the pending keyword."""
    out = MD.renderInline(text)
    return out.replace(PENDING, f'<span class="pend">{PENDING}</span>')


def split_row(line: str) -> list[str]:
    cells = line.strip()
    if cells.startswith("|"):
        cells = cells[1:]
    if cells.endswith("|"):
        cells = cells[:-1]
    return [c.strip() for c in cells.split("|")]


def is_sep(line: str) -> bool:
    return bool(re.fullmatch(r"\|(\s*-+\s*\|)+", line.strip()))


# ---------------------------------------------------------------- blocks


def parse_blocks(lines: list[str]) -> list[tuple]:
    """Split Markdown lines into (kind, payload) blocks."""
    blocks: list[tuple] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        m = re.match(r"^(#{1,4}) (.*)$", line)
        if m:
            blocks.append(("h", len(m.group(1)), m.group(2)))
            i += 1
            continue
        m = re.match(r'^<a id="([^"]+)"></a>$', s)
        if m:
            blocks.append(("anchor", m.group(1)))
            i += 1
            continue
        if s == "---":
            blocks.append(("hr",))
            i += 1
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not is_sep(lines[i]):
                    rows.append(split_row(lines[i]))
                i += 1
            blocks.append(("table", rows[0], rows[1:]))
            continue
        if re.match(r"^(\d+\.|-) ", line):
            ordered = bool(re.match(r"^\d+\. ", line))
            items: list[list] = []
            while i < len(lines) and lines[i].strip():
                cur = lines[i]
                top = re.match(r"^(?:\d+\.|-) (.*)$", cur)
                sub = re.match(r"^\s+- (.*)$", cur)
                if sub and items:
                    items[-1][1].append(sub.group(1))
                elif top:
                    items.append([top.group(1), []])
                else:
                    break
                i += 1
            blocks.append(("list", ordered, items))
            continue
        para = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(
            r"^(#|\||- |\d+\. |<a id=|---)", lines[i].strip()
        ):
            para.append(lines[i].strip())
            i += 1
        blocks.append(("p", " ".join(para)))
    return blocks


def render_table(head: list[str], rows: list[list[str]], cls: str = "",
                 unit: bool = True) -> str:
    labels = [MD.renderInline(h) for h in head]
    out = [f'<div class="tw"><table class="{cls}"><thead><tr>']
    out += [f"<th scope=\"col\">{h}</th>" for h in labels]
    out.append("</tr></thead><tbody>")
    for row in rows:
        attr = " data-unit" if unit else ""
        text = " ".join(row)
        pend = " pend-row" if PENDING in text else ""
        out.append(f'<tr class="{pend.strip()}"{attr}>')
        for label, cell in zip(labels, row):
            plain = re.sub(r"<[^>]+>", "", label)
            out.append(
                f'<td data-label="{html.escape(plain, quote=True)}">'
                f"{inline(cell)}</td>"
            )
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def render_list(ordered: bool, items: list[list], unit: bool = True) -> str:
    tag = "ol" if ordered else "ul"
    out = [f"<{tag}>"]
    for text, subs in items:
        cls = ' class="redline" id="redline"' if text.startswith(
            "**用語紅線**") else ""
        attr = " data-unit" if unit else ""
        out.append(f"<li{cls}{attr}>{inline(text)}")
        if subs:
            out.append("<ul>")
            out += [f"<li>{inline(s)}</li>" for s in subs]
            out.append("</ul>")
        out.append("</li>")
    out.append(f"</{tag}>")
    return "".join(out)


def render_generic(blocks: list[tuple], unit: bool = True) -> str:
    out = []
    for b in blocks:
        if b[0] == "h":
            out.append(f"<h{b[1]}>{inline(b[2])}</h{b[1]}>")
        elif b[0] == "p":
            out.append(f"<p>{inline(b[1])}</p>")
        elif b[0] == "table":
            out.append(render_table(b[1], b[2], "data", unit))
        elif b[0] == "list":
            out.append(render_list(b[1], b[2], unit))
        elif b[0] == "hr":
            out.append("<hr>")
        else:
            raise ValueError(f"unexpected block {b!r}")
    return "".join(out)


# ---------------------------------------------------------------- questions


def render_question(qid: str, heading: str, items: list[list]) -> str:
    fields = {}
    for text, _subs in items:
        m = re.match(r"^\*\*(問題|建議回答|依據)\*\*：(.*)$", text)
        if not m:
            raise ValueError(f"{qid}: unexpected item {text!r}")
        fields[m.group(1)] = m.group(2)
    if set(fields) != {"問題", "建議回答", "依據"}:
        raise ValueError(f"{qid}: missing fields {fields.keys()}")
    upd = heading.endswith(UPDATED)
    title = heading[: -len(UPDATED)] if upd else heading
    badge = f'<span class="badge">{UPDATED}</span>' if upd else ""
    alltext = "".join(fields.values())
    classes = ["q"] + (["upd"] if upd else []) + (
        ["has-pend"] if PENDING in alltext else [])
    return (
        f'<details class="{" ".join(classes)}" id="{qid}" open data-unit>'
        f'<summary><span class="qid">{html.escape(title)}{badge}</span>'
        f'<span class="qq"><span class="lbl">問題</span>：'
        f'{inline(fields["問題"])}</span></summary>'
        f'<div class="qb"><p class="ans"><span class="lbl">建議回答</span>：'
        f'{inline(fields["建議回答"])}</p>'
        f'<p class="basis"><span class="lbl">依據</span>：'
        f'{inline(fields["依據"])}</p></div></details>'
    )


def render_pages(blocks: list[tuple]) -> tuple[str, list[int], int]:
    out = []
    pages: list[int] = []
    count = 0
    anchor = None
    heading = None
    open_page = False
    for b in blocks:
        if b[0] == "h" and b[1] == 3:
            m = re.match(r"^第 (\d+) 頁：", b[2])
            if not m:
                raise ValueError(f"unexpected page heading {b[2]!r}")
            n = int(m.group(1))
            pages.append(n)
            if open_page:
                out.append("</section>")
            out.append(
                f'<section class="page" id="p{n}" data-sec>'
                f"<h3>{inline(b[2])}</h3>"
            )
            open_page = True
        elif b[0] == "anchor":
            anchor = b[1]
        elif b[0] == "h" and b[1] == 4:
            heading = b[2]
        elif b[0] == "list":
            if not (anchor and heading):
                raise ValueError("question without anchor or heading")
            out.append(render_question(anchor, heading, b[2]))
            count += 1
            anchor = heading = None
        else:
            raise ValueError(f"unexpected block in pages {b!r}")
    if open_page:
        out.append("</section>")
    return "".join(out), pages, count


# ---------------------------------------------------------------- page


def section_slices(blocks: list[tuple]) -> dict[str, list[tuple]]:
    """Group blocks by their level-2 heading text (key "" before the first)."""
    groups: dict[str, list[tuple]] = {"": []}
    key = ""
    for b in blocks:
        if b[0] == "h" and b[1] == 2:
            key = b[2]
            groups[key] = []
        groups[key].append(b)
    return groups


CSS = f"""
:root {{ --asphalt:{ASPHALT}; --ink:{INK}; --muted:{MUTED}; --card:{CARD};
  --line:{LINE}; --orange:{ORANGE}; --teal:{TEAL}; --pend-bg:#FCE6D6;
  --hdr:140px; }}
* {{ box-sizing:border-box; }}
html {{ -webkit-text-size-adjust:100%; }}
body {{ margin:0; color:var(--ink); background:#fff;
  font-family:"Microsoft JhengHei","PingFang TC","Noto Sans TC",sans-serif;
  font-size:18px; line-height:1.6; overflow-wrap:anywhere; }}
code {{ font-family:Consolas,"Cascadia Mono","Courier New",monospace;
  font-size:.95em; background:var(--card); border:1px solid var(--line);
  border-radius:4px; padding:0 .25em; }}
a {{ color:var(--teal); }}
a:focus-visible, summary:focus-visible, button:focus-visible,
input:focus-visible {{ outline:3px solid var(--orange); outline-offset:2px; }}
[id] {{ scroll-margin-top:calc(var(--hdr) + 8px); }}
.topbar {{ position:sticky; top:0; z-index:10; background:var(--asphalt);
  color:#fff; padding:.5rem 1rem .4rem; box-shadow:0 2px 6px rgba(0,0,0,.25); }}
.topbar h1 {{ font-size:1.05rem; margin:0 0 .35rem; line-height:1.4; }}
.controls {{ display:flex; flex-wrap:wrap; gap:.4rem .6rem; align-items:center; }}
.controls label {{ font-size:16px; }}
.fbox {{ display:flex; flex:1 1 16rem; min-width:0; }}
#filter {{ flex:1; min-width:0; font:inherit; font-size:17px; padding:.3rem .5rem;
  border:2px solid var(--line); border-radius:6px 0 0 6px; }}
#clear {{ border-radius:0 6px 6px 0; }}
button {{ font:inherit; font-size:16px; cursor:pointer; background:var(--card);
  color:var(--ink); border:1px solid var(--line); border-radius:6px;
  padding:.25rem .65rem; }}
button:hover {{ background:#fff; }}
#count {{ font-size:16px; color:#fff; white-space:nowrap; }}
nav.pages {{ display:flex; flex-wrap:wrap; gap:.3rem; margin-top:.45rem; }}
nav.pages a {{ display:inline-block; min-width:2.1rem; text-align:center;
  font-size:16px; line-height:1.5; padding:.05rem .35rem; border-radius:5px;
  background:rgba(255,255,255,.1); color:#fff; text-decoration:none;
  border:1px solid rgba(255,255,255,.25); }}
nav.pages a.sec {{ background:var(--teal); border-color:var(--teal); }}
nav.pages a.red {{ background:var(--orange); border-color:var(--orange);
  color:var(--asphalt); font-weight:700; }}
nav.pages a.cur {{ background:#fff; color:var(--asphalt); font-weight:700; }}
nav.pages a.dim {{ opacity:.35; }}
main {{ max-width:1000px; margin:0 auto; padding:.75rem 1rem 4rem; }}
.intro {{ color:var(--muted); margin:.25rem 0 .5rem; }}
details.sec {{ margin:1rem 0; border:1px solid var(--line); border-radius:8px;
  background:#fff; }}
details.sec > summary {{ cursor:pointer; padding:.5rem .8rem; background:var(--card);
  border-radius:8px; list-style-position:inside; }}
details.sec > summary h2, details.sec > summary .st {{ display:inline; font-size:1.25rem;
  margin:0; }}
details.sec > .sb {{ padding:.25rem .9rem .6rem; }}
details.meta > summary {{ font-size:16px; color:var(--muted); }}
#quick {{ border-color:var(--teal); border-width:2px; }}
#pending {{ border-color:var(--orange); border-width:2px; }}
#pending > summary {{ background:var(--pend-bg); }}
h2.pt {{ font-size:1.35rem; margin:1.6rem 0 .4rem; padding-bottom:.2rem;
  border-bottom:3px solid var(--asphalt); }}
h3 {{ font-size:1.15rem; margin:1.6rem 0 .5rem; padding:.3rem .6rem;
  background:var(--asphalt); color:#fff; border-radius:6px; }}
.sb h3 {{ background:none; color:var(--ink); padding:0; border-bottom:1px solid var(--line); }}
li.redline {{ background:var(--pend-bg); border-left:6px solid var(--orange);
  padding:.4rem .7rem; margin:.4rem 0; border-radius:4px; }}
li.redline > strong:first-child {{ color:#9A3E0B; font-size:1.1em; }}
.tw {{ width:100%; overflow-x:auto; }}
table.data {{ border-collapse:collapse; width:100%; font-size:17px; margin:.4rem 0; }}
table.data th, table.data td {{ border:1px solid var(--line); padding:.35rem .5rem;
  vertical-align:top; text-align:left; }}
table.data th {{ background:var(--card); }}
table.data tr.pend-row td {{ background:#FFF6EF; }}
details.q {{ border:1px solid var(--line); border-left:6px solid var(--line);
  border-radius:8px; margin:.6rem 0; background:#fff; }}
details.q.upd {{ border-left-color:var(--teal); }}
details.q.has-pend {{ border-left-color:var(--orange); }}
details.q > summary {{ cursor:pointer; padding:.45rem .75rem; list-style:none; }}
details.q > summary::-webkit-details-marker {{ display:none; }}
details.q > summary::before {{ content:"\\25B8"; float:left; margin-right:.4rem;
  color:var(--muted); }}
details.q[open] > summary::before {{ content:"\\25BE"; }}
.qid {{ display:block; font-size:16px; color:var(--muted); font-weight:700; }}
.qq {{ display:block; font-weight:700; }}
.qb {{ padding:0 .9rem .6rem 1.6rem; }}
.qb p {{ margin:.3rem 0; }}
.basis {{ font-size:16px; color:var(--muted); border-top:1px dashed var(--line);
  padding-top:.3rem; }}
.basis code {{ font-size:1em; }}
.lbl {{ font-weight:700; color:var(--asphalt); }}
.basis .lbl {{ color:var(--muted); }}
.badge {{ display:inline-block; margin-left:.4rem; padding:0 .4rem;
  font-size:16px; background:var(--teal); color:#fff; border-radius:4px;
  font-weight:700; vertical-align:1px; }}
.pend {{ background:var(--pend-bg); border-bottom:2px solid var(--orange);
  color:#7A3208; font-weight:700; padding:0 .1em; }}
mark {{ background:#FFE58A; color:inherit; padding:0; }}
.f-hidden {{ display:none !important; }}
#nomatch {{ display:none; margin:1rem 0; padding:.6rem .8rem; background:var(--card);
  border-radius:6px; }}
hr {{ border:0; border-top:1px solid var(--line); margin:2rem 0; }}
@media (max-width:640px) {{
  body {{ font-size:17px; }}
  .topbar {{ padding:.4rem .6rem; }}
  .topbar h1 {{ font-size:16px; }}
  main {{ padding:.5rem .6rem 3rem; }}
  nav.pages {{ flex-wrap:nowrap; overflow-x:auto; padding-bottom:.2rem; }}
  nav.pages a {{ flex:0 0 auto; }}
  .qb {{ padding-left:.9rem; }}
  table.data, table.data thead, table.data tbody, table.data tr,
  table.data td {{ display:block; width:100%; }}
  table.data thead {{ position:absolute; left:-9999px; }}
  table.data tr {{ border:1px solid var(--line); border-radius:6px; margin:.5rem 0; }}
  table.data td {{ border:0; border-top:1px solid var(--line); }}
  table.data td:first-child {{ border-top:0; }}
  table.data td::before {{ content:attr(data-label); display:block; font-size:16px;
    color:var(--muted); font-weight:700; }}
}}
@media print {{
  .topbar {{ position:static; box-shadow:none; background:#fff; color:var(--ink);
    padding:0; }}
  .controls, nav.pages, #nomatch {{ display:none !important; }}
  .f-hidden {{ display:block !important; }}
  tr.f-hidden {{ display:table-row !important; }}
  li.f-hidden {{ display:list-item !important; }}
  details > summary::before {{ content:"" !important; }}
  details.q, table.data tr {{ break-inside:avoid; }}
  main {{ max-width:none; padding:0; }}
  body {{ font-size:12pt; }}
  a {{ color:var(--ink); text-decoration:none; }}
}}
"""

JS = r"""
(function () {
  var bar = document.querySelector('.topbar');
  function setHdr() {
    document.documentElement.style.setProperty('--hdr', bar.offsetHeight + 'px');
  }
  setHdr();
  window.addEventListener('resize', setHdr);

  var input = document.getElementById('filter');
  var count = document.getElementById('count');
  var nomatch = document.getElementById('nomatch');
  var units = Array.prototype.slice.call(document.querySelectorAll('[data-unit]'));
  var qs = units.filter(function (u) { return u.classList.contains('q'); });
  var quickRows = Array.prototype.slice.call(document.querySelectorAll('#quick tr[data-unit]'));
  var secs = Array.prototype.slice.call(document.querySelectorAll('[data-sec]'));
  var plain = document.querySelectorAll('[data-plain]');
  units.forEach(function (u) { u._t = u.textContent.toLowerCase(); });
  var baseCount = count.textContent;

  function unmark() {
    var ms = document.querySelectorAll('main mark');
    for (var i = 0; i < ms.length; i++) {
      var m = ms[i], p = m.parentNode;
      p.replaceChild(document.createTextNode(m.textContent), m);
      p.normalize();
    }
  }
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function mark(root, re) {
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    var nodes = [], n;
    while ((n = w.nextNode())) { if (re.test(n.nodeValue)) nodes.push(n); re.lastIndex = 0; }
    nodes.forEach(function (node) {
      var frag = document.createDocumentFragment(), s = node.nodeValue, last = 0, m;
      re.lastIndex = 0;
      while ((m = re.exec(s))) {
        if (m.index > last) frag.appendChild(document.createTextNode(s.slice(last, m.index)));
        var mk = document.createElement('mark');
        mk.textContent = m[0];
        frag.appendChild(mk);
        last = m.index + m[0].length;
        if (m[0].length === 0) re.lastIndex++;
      }
      if (last < s.length) frag.appendChild(document.createTextNode(s.slice(last)));
      node.parentNode.replaceChild(frag, node);
    });
  }

  function apply() {
    unmark();
    var q = input.value.trim().toLowerCase();
    var terms = q ? q.split(/\s+/) : [];
    var on = terms.length > 0;
    document.body.classList.toggle('filtering', on);
    units.forEach(function (u) {
      var hit = !on || terms.every(function (t) { return u._t.indexOf(t) >= 0; });
      u.classList.toggle('f-hidden', !hit);
      if (on && hit && u.tagName === 'DETAILS') u.open = true;
    });
    for (var i = 0; i < plain.length; i++) plain[i].classList.toggle('f-hidden', on);
    secs.forEach(function (s) {
      var us = s.querySelectorAll('[data-unit]');
      var vis = false;
      for (var i = 0; i < us.length; i++) { if (!us[i].classList.contains('f-hidden')) { vis = true; break; } }
      s.classList.toggle('f-hidden', on && !vis);
      if (on && vis && s.tagName === 'DETAILS') s.open = true;
    });
    var navs = document.querySelectorAll('nav.pages a[data-p]');
    for (var j = 0; j < navs.length; j++) {
      var t = document.getElementById(navs[j].getAttribute('data-p'));
      navs[j].classList.toggle('dim', on && t && t.classList.contains('f-hidden'));
    }
    if (on) {
      var nq = qs.filter(function (u) { return !u.classList.contains('f-hidden'); }).length;
      var nr = quickRows.filter(function (u) { return !u.classList.contains('f-hidden'); }).length;
      count.textContent = '符合：題目 ' + nq + '／' + qs.length + '・速查 ' + nr + '／' + quickRows.length;
      var anyVis = units.some(function (u) { return !u.classList.contains('f-hidden'); });
      nomatch.style.display = anyVis ? 'none' : 'block';
      var re = new RegExp(terms.map(esc).join('|'), 'gi');
      units.forEach(function (u) { if (!u.classList.contains('f-hidden')) mark(u, re); });
    } else {
      count.textContent = baseCount;
      nomatch.style.display = 'none';
    }
    setHdr();
  }
  var timer = null;
  input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(apply, 120); });
  input.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { input.value = ''; apply(); }
  });
  document.getElementById('clear').addEventListener('click', function () {
    input.value = ''; apply(); input.focus();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== input &&
        !/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)) {
      e.preventDefault(); input.focus(); input.select();
    }
  });

  function setAll(open) {
    qs.forEach(function (d) { d.open = open; });
  }
  document.getElementById('expand').addEventListener('click', function () { setAll(true); });
  document.getElementById('collapse').addEventListener('click', function () { setAll(false); });

  function reveal(id) {
    var t = document.getElementById(id);
    if (!t) return;
    var hidden = false;
    for (var e = t; e; e = e.parentElement) {
      if (e.classList && e.classList.contains('f-hidden')) hidden = true;
    }
    if (hidden) { input.value = ''; apply(); }
    for (var e2 = t; e2; e2 = e2.parentElement) {
      if (e2.tagName === 'DETAILS') e2.open = true;
    }
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (a) reveal(decodeURIComponent(a.getAttribute('href').slice(1)));
  });
  if (location.hash) { reveal(decodeURIComponent(location.hash.slice(1))); var t0 = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (t0) t0.scrollIntoView(); }

  var openState = null;
  window.addEventListener('beforeprint', function () {
    openState = Array.prototype.map.call(document.querySelectorAll('details'), function (d) { return d.open; });
    Array.prototype.forEach.call(document.querySelectorAll('details'), function (d) { d.open = true; });
  });
  window.addEventListener('afterprint', function () {
    if (!openState) return;
    Array.prototype.forEach.call(document.querySelectorAll('details'), function (d, i) { d.open = openState[i]; });
  });

  if ('IntersectionObserver' in window) {
    var links = {};
    Array.prototype.forEach.call(document.querySelectorAll('nav.pages a[data-p]'), function (a) {
      links[a.getAttribute('data-p')] = a;
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && links[en.target.id]) {
          Object.keys(links).forEach(function (k) { links[k].classList.remove('cur'); });
          links[en.target.id].classList.add('cur');
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    document.querySelectorAll('section.page').forEach(function (s) { io.observe(s); });
  }
})();
"""


def build() -> tuple[str, dict]:
    lines = SRC.read_text(encoding="utf-8").splitlines()
    blocks = parse_blocks(lines)
    groups = section_slices(blocks)
    keys = list(groups)
    expected = ["", "通用應對原則", "現場最可能被問（速查）", "逐頁題目",
                "待確認清單", "與 Part A／B 的差異"]
    if keys != expected:
        raise ValueError(f"unexpected sections {keys}")

    head = groups[""]
    if not (head[0][0] == "h" and head[0][1] == 1):
        raise ValueError("first block is not the title")
    title = head[0][2]
    meta = [b for b in head[1:] if b[0] == "table"]
    intro = [b for b in head[1:] if b[0] == "p"]
    if len(meta) != 1 or len(intro) != 1 or len(head) != 3:
        raise ValueError("unexpected file header")

    k_pri, k_quick, k_pages, k_pend, k_diff = expected[1:]
    principles = groups[k_pri][1:]
    quick = groups[k_quick][1:]
    page_blocks = groups[k_pages][1:]
    # The Markdown ends the page section with a horizontal rule ("---").
    if page_blocks and page_blocks[-1][0] == "hr":
        page_blocks = page_blocks[:-1]
    pages_html, pages, nq = render_pages(page_blocks)
    pend_blocks = groups[k_pend][1:]
    diff_blocks = groups[k_diff][1:]

    quick_table = [b for b in quick if b[0] == "table"][0]
    quick_html = "".join(
        f"<p>{inline(b[1])}</p>" if b[0] == "p" else
        render_table(b[1], b[2], "data quick") for b in quick)

    nav = ['<nav class="pages" aria-label="頁碼與區段導覽">',
           '<a class="sec" href="#quick" data-p="quick">速查</a>',
           '<a class="red" href="#redline">用語紅線</a>',
           '<a class="sec" href="#principles" data-p="principles">原則</a>']
    nav += [f'<a href="#p{n}" data-p="p{n}" aria-label="第 {n} 頁">{n}</a>'
            for n in pages]
    nav += ['<a class="sec" href="#pending" data-p="pending">待確認</a>',
            '<a class="sec" href="#diff" data-p="diff">差異</a>', "</nav>"]

    body = [
        "<!DOCTYPE html>",
        '<html lang="zh-Hant">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{html.escape(title)}</title>",
        f"<style>{CSS}</style>",
        "</head>",
        "<body>",
        '<header class="topbar">',
        f"<h1>{inline(title)}</h1>",
        '<div class="controls" role="search">',
        '<label for="filter">篩選</label>',
        '<span class="fbox"><input id="filter" type="search" '
        'autocomplete="off" placeholder="關鍵字（空白分隔，全部符合）" '
        'aria-describedby="count">'
        '<button id="clear" type="button" aria-label="清除篩選">清除</button></span>',
        f'<span id="count" aria-live="polite">共 {nq} 題・速查 '
        f"{len(quick_table[2])} 題</span>",
        '<button id="expand" type="button">全部展開</button>',
        '<button id="collapse" type="button">全部收合</button>',
        "</div>",
        "".join(nav),
        "</header>",
        "<main>",
        f'<p class="intro" data-plain>{inline(intro[0][1])}</p>',
        '<details class="sec meta" data-sec><summary><span class="st">'
        "檔案資訊</span></summary><div class=\"sb\">"
        + render_table(meta[0][1], meta[0][2], "data", True) + "</div></details>",
        '<details class="sec" id="quick" open data-sec><summary>'
        f"<h2>{inline(k_quick)}</h2></summary>"
        f'<div class="sb">{quick_html}</div></details>',
        '<details class="sec" id="principles" open data-sec><summary>'
        f"<h2>{inline(k_pri)}</h2></summary>"
        f'<div class="sb">{render_generic(principles)}</div></details>',
        f'<h2 class="pt" id="pages" data-plain>{inline(k_pages)}</h2>',
        pages_html,
        '<div id="nomatch" role="status">沒有符合的內容</div>',
        "<hr>",
        '<details class="sec" id="pending" open data-sec><summary>'
        f"<h2>{inline(k_pend)}</h2></summary>"
        f'<div class="sb">{render_generic(pend_blocks)}</div></details>',
        '<details class="sec" id="diff" data-sec><summary>'
        f"<h2>{inline(k_diff)}</h2></summary>"
        f'<div class="sb">{render_generic(diff_blocks)}</div></details>',
        "</main>",
        f"<script>{JS}</script>",
        "</body>",
        "</html>",
        "",
    ]
    stats = {"questions": nq, "pages": pages, "quick": len(quick_table[2])}
    return "\n".join(body), stats


# ---------------------------------------------------------------- core page

CORE_TITLE = "期末簡報問答 核心版"
REF = re.compile(r"\[(Q\d+-\d+)\]\(#(q\d+-\d+)\)")

CORE_CSS = CSS + """
.srow { background:var(--card); border-left:6px solid var(--teal);
  border-radius:8px; padding:.45rem .8rem; margin:.5rem 0; }
.srow p { margin:.25rem 0; }
.srow .sq { font-weight:700; }
.srow .sd { font-size:16px; color:var(--muted); }
.srow .sd .lbl { color:var(--muted); }
p.dup { margin:.4rem 0; padding:.35rem .75rem; border:1px dashed var(--line);
  border-radius:8px; color:var(--muted); }
@media print {
  .srow { break-inside:avoid; }
}
"""

QUICK_SEL = "#quick tr[data-unit]"
if JS.count(QUICK_SEL) != 1:
    raise ValueError("JS selector for quick rows not found")
CORE_JS = JS.replace(QUICK_SEL, ".srow[data-unit]")


def collect_questions(page_blocks: list[tuple]) -> dict[str, tuple[str, list]]:
    """Map each question anchor (q<page>-<n>) to its heading and items."""
    found: dict[str, tuple[str, list]] = {}
    anchor = heading = None
    for b in page_blocks:
        if b[0] == "anchor":
            anchor = b[1]
        elif b[0] == "h" and b[1] == 4:
            heading = b[2]
        elif b[0] == "list":
            if not (anchor and heading) or anchor in found:
                raise ValueError(f"bad question block at {anchor!r}")
            found[anchor] = (heading, b[2])
            anchor = heading = None
    return found


def build_core() -> tuple[str, dict]:
    lines = SRC.read_text(encoding="utf-8").splitlines()
    groups = section_slices(parse_blocks(lines))
    k_pri, k_quick, k_pages = "通用應對原則", "現場最可能被問（速查）", "逐頁題目"

    lists = [b for b in groups[k_pri] if b[0] == "list"]
    if len(lists) != 1 or len(lists[0][2]) < 6:
        raise ValueError("unexpected principles list")
    red = lists[0][2][5]
    if not red[0].startswith("**用語紅線**"):
        raise ValueError("principle 6 is not the wording rules")

    tables = [b for b in groups[k_quick] if b[0] == "table"]
    if len(tables) != 1:
        raise ValueError("unexpected quick reference")
    head, rows = tables[0][1], tables[0][2]
    if head != ["#", "可能的問題", "一兩句的回答", "詳見"]:
        raise ValueError(f"unexpected quick header {head}")

    questions = collect_questions(groups[k_pages][1:])
    total = len(questions)

    shown: dict[str, str] = {}  # anchor -> S number that shows it
    secs = []
    nav = ['<nav class="pages" aria-label="區段導覽">',
           '<a class="red" href="#redline">用語紅線</a>']
    for row in rows:
        sid, ask, answer, see = row
        if not re.fullmatch(r"S\d+", sid):
            raise ValueError(f"unexpected quick id {sid!r}")
        refs = REF.findall(see)
        if not refs or REF.sub("", see).replace("、", "").strip():
            raise ValueError(f"{sid}: unexpected 詳見 cell {see!r}")
        for _label, anchor in refs:
            if anchor not in questions:
                raise ValueError(f"{sid}: {anchor} not found")
        first_label, first = refs[0]
        dup = shown.get(first)
        links = [f'<a href="#{first}">{first_label}</a>（'
                 + (f"同 {dup}" if dup else "下方") + "）"]
        links += [f'<a href="final-slides-qa.html#{a}">{lab}</a>（完整版）'
                  for lab, a in refs[1:]]
        sk = sid.lower()
        part = [
            f'<section class="page" id="{sk}" data-sec>',
            f"<h3>{sid}</h3>",
            '<div class="srow" data-unit>',
            f'<p class="sq"><span class="lbl">可能的問題</span>：{inline(ask)}</p>',
            f'<p class="sa"><span class="lbl">一兩句的回答</span>：{inline(answer)}</p>',
            f'<p class="sd"><span class="lbl">詳見</span>：{"、".join(links)}</p>',
            "</div>",
        ]
        if dup:
            part.append(f'<p class="dup">同 {dup} 的 '
                        f'<a href="#{first}">{first_label}</a></p>')
        else:
            heading, items = questions[first]
            part.append(render_question(first, heading, items))
            shown[first] = sid
        part.append("</section>")
        secs.append("".join(part))
        nav.append(f'<a href="#{sk}" data-p="{sk}">{sid}</a>')
    nav += ['<a class="sec" href="final-slides-qa.html">完整版</a>', "</nav>"]

    nq = len(shown)
    body = [
        "<!DOCTYPE html>",
        '<html lang="zh-Hant">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{CORE_TITLE}</title>",
        f"<style>{CORE_CSS}</style>",
        "</head>",
        "<body>",
        '<header class="topbar">',
        f"<h1>{CORE_TITLE}</h1>",
        '<div class="controls" role="search">',
        '<label for="filter">篩選</label>',
        '<span class="fbox"><input id="filter" type="search" '
        'autocomplete="off" placeholder="關鍵字（空白分隔，全部符合）" '
        'aria-describedby="count">'
        '<button id="clear" type="button" aria-label="清除篩選">清除</button></span>',
        f'<span id="count" aria-live="polite">速查 {len(rows)} 題・主要題目 '
        f"{nq} 題</span>",
        '<button id="expand" type="button">全部展開</button>',
        '<button id="collapse" type="button">全部收合</button>',
        "</div>",
        "".join(nav),
        "</header>",
        "<main>",
        f'<p class="intro" data-plain>速查 {len(rows)} 題與其主要題目；完整 '
        f'{total} 題見<a href="final-slides-qa.html">完整版</a></p>',
        '<details class="sec" id="rules" open data-sec><summary>'
        '<span class="st">用語紅線</span></summary>'
        f'<div class="sb">{render_list(False, [red])}</div></details>',
        "".join(secs),
        '<div id="nomatch" role="status">沒有符合的內容</div>',
        "</main>",
        f"<script>{CORE_JS}</script>",
        "</body>",
        "</html>",
        "",
    ]
    stats = {"quick": len(rows), "questions": nq, "total": total,
             "selected": list(shown)}
    return "\n".join(body), stats


def main() -> None:
    page, stats = build()
    OUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(page.encode('utf-8'))} bytes, "
          f"{stats['questions']} questions on {len(stats['pages'])} pages, "
          f"{stats['quick']} quick rows")
    core, cstats = build_core()
    OUT_CORE.write_text(core, encoding="utf-8", newline="\n")
    print(f"wrote {OUT_CORE.relative_to(ROOT)}: {len(core.encode('utf-8'))} "
          f"bytes, {cstats['quick']} quick rows, {cstats['questions']} "
          f"questions: {', '.join(cstats['selected'])}")


if __name__ == "__main__":
    main()
