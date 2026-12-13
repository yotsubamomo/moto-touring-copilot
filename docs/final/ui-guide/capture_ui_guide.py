"""Capture screenshots of the demo entry for the UI guide (docs/final/ui-guide/index.html).

Start the demo entry first (`PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py`,
port 8501). It shows synthetic data only and calls no API. Needs Chrome and aiohttp.

usage: py -3 docs/final/ui-guide/capture_ui_guide.py <outdir>
Writes PNG files and one .txt text dump per state into <outdir>.
"""
import asyncio, base64, json, os, subprocess, sys, time
import aiohttp

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9334
W, H0, DSF = 1100, 900, 1.5
URL = os.environ.get("UI_GUIDE_URL", "http://localhost:8501/")

SCENARIOS = [
    ("s01", "示範：可行的計畫（附上 Planner 的補充說明）"),
    ("s02", "示範：有條件可行（補充說明沒有通過規則 5）"),
    ("s03", "示範：來回行程的休息需要選擇方向（同一座加油站在去程與回程）"),
    ("s04", "示範：同一輪追問起點、行程型態與休息地點"),
    ("s05", "示範：重新規劃後找到可行的出發時間"),
    ("s06", "示範：重新規劃兩次之後仍然不可行"),
    ("s07", "示範：行程描述中的地點不在清單內"),
    ("s08", "示範：沒有對應的路線快照"),
    ("s09", "示範：評估在中途失敗"),
    ("s10", "示範：路線目錄無法建立"),
    ("s11", "示範：Planner 拒絕回覆"),
    ("s12", "示範：行程描述指定了加油的地點"),
    ("s13", "示範：休息無法排入（方向題不回答）"),
    ("s14", "示範：行程描述含門牌的寫法"),
    ("s15", "示範：目標路線 GPX 的來回行程"),
    ("s16", "示範：配速資料沒有涵蓋這條路線"),
    ("s17", "示範：配速表使用預設的安全餘裕"),
]

FIND_JS = """(t, nth) => {
  const root = document.querySelector('[data-testid="stMainBlockContainer"]') || document.body;
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  let n, k = nth || 0;
  while ((n = w.nextNode())) {
    if (!n.textContent.trim() || !n.textContent.includes(t)) continue;
    const p = n.parentElement; if (!p.getClientRects().length || p.getBoundingClientRect().height === 0) continue;
    if (k-- === 0) return p; }
  return null; }"""

# Per-feature crops: (file suffix, start text, end text or None for the end of the page).
CROPS = {
    "s01": {
        "result": [("r1-route", "來回，示範出發點 →", "Validation & Replanning"),
                   ("r2-status", "FEASIBLE", "說明"),
                   ("r3-explain", "說明", "採用的條件"),
                   ("r4-conditions", "採用的條件", "加油安排"),
                   ("r5-fuel", "加油安排", "天氣"),
                   ("r6-weather", "天氣", "來源證據"),
                   ("r7-evidence", "來源證據", None)],
        "validation": [("v1-rules", "逐條規則結果", "全部候選"),
                       ("v3-replan", "重新規劃紀錄", None)],
        "candidates": [("v2-candidates", "全部候選", "重新規劃紀錄")],
    },
    "s02": {"validation": [("v1-rule5", "最終輸出的驗證", "全部候選")]},
    "s06": {"validation": [("v1-reason", "原因摘要", "代表性失敗候選"),
                           ("v2-failcand", "代表性失敗候選", "全部候選"),
                           ("v3-replan", "重新規劃紀錄", None)]},
    "s15": {"result": [("r1-route", "來回，目標路線 GPX", "Validation & Replanning")]},
}


class Cdp:
    def __init__(self, ws):
        self.ws, self.n, self.pending = ws, 0, {}

    async def reader(self):
        async for msg in self.ws:
            d = json.loads(msg.data)
            if "id" in d and d["id"] in self.pending:
                self.pending.pop(d["id"]).set_result(d)

    async def call(self, method, **params):
        self.n += 1
        fut = asyncio.get_event_loop().create_future()
        self.pending[self.n] = fut
        await self.ws.send_str(json.dumps({"id": self.n, "method": method, "params": params}))
        d = await asyncio.wait_for(fut, 90)
        if "error" in d:
            raise RuntimeError(f"{method}: {d['error']}")
        return d.get("result", {})

    async def js(self, expr):
        r = await self.call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", "js error"))
        return r["result"].get("value")

    async def click_xy(self, x, y):
        for t in ("mouseMoved", "mousePressed", "mouseReleased"):
            await self.call("Input.dispatchMouseEvent", type=t, x=x, y=y, button="left", clickCount=1)

    async def rect_of(self, sel_js):
        return await self.js(f"""(() => {{ const e = {sel_js}; if (!e) return null;
            const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }})()""")

    async def click_el(self, sel_js, what):
        r = await self.rect_of(sel_js)
        if not r:
            raise RuntimeError("not found: " + what)
        await self.click_xy(r[0] + r[2] / 2, r[1] + r[3] / 2)

    async def click_button(self, label):
        await self.click_el(f"[...document.querySelectorAll('button')].find(b => b.innerText.trim() === {json.dumps(label)})", label)

    async def click_tab(self, label):
        await self.click_el(f"[...document.querySelectorAll('[role=tab]')].find(b => b.innerText.includes({json.dumps(label)}))", label)

    async def fit(self):
        """Grow the viewport to the page height so nothing scrolls, then return that height."""
        h = await self.js("(() => { const m = document.querySelector('[data-testid=stMain]'); return m ? m.scrollHeight : document.body.scrollHeight; })()")
        h = int(h) + 40
        await self.call("Emulation.setDeviceMetricsOverride", width=W, height=h, deviceScaleFactor=DSF, mobile=False)
        await asyncio.sleep(1.2)
        return h

    async def idle(self, extra=0.8):
        for _ in range(150):
            busy = await self.js("!!document.querySelector('[data-testid=stStatusWidget]')")
            if not busy:
                break
            await asyncio.sleep(0.2)
        await asyncio.sleep(extra)

    async def y_of_text(self, text, nth=0, edge="top"):
        return await self.js(f"""(() => {{ const e = ({FIND_JS})({json.dumps(text)}, {nth}); if (!e) return null;
            const r = e.getBoundingClientRect(); return {'r.top' if edge == 'top' else 'r.bottom'}; }})()""")

    async def shot(self, path, y0, y1, pad=14):
        bx = await self.js("""(() => { const b = document.querySelector('[data-testid=stMainBlockContainer]').getBoundingClientRect();
            return [b.left, b.width, b.bottom]; })()""")
        x = max(0, bx[0] - 24)
        w = min(W - x, bx[1] + 48)
        y0 = max(0, y0 - pad)
        y1 = min(bx[2], y1 + pad) if y1 is not None else bx[2]
        r = await self.call("Page.captureScreenshot", format="png", captureBeyondViewport=True,
                            clip={"x": x, "y": y0, "width": w, "height": max(10, y1 - y0), "scale": 1})
        with open(path, "wb") as f:
            f.write(base64.b64decode(r["data"]))

    async def dump(self, path):
        txt = await self.js("document.querySelector('[data-testid=stMainBlockContainer]').innerText")
        with open(path, "w", encoding="utf-8") as f:
            f.write(txt)


async def crops(c, sid, kind, P):
    for suffix, t0, t1 in CROPS.get(sid, {}).get(kind, []):
        y0 = await c.y_of_text(t0)
        y1 = await c.y_of_text(t1) if t1 else None
        if y0 is None or (t1 and y1 is None):
            raise RuntimeError(f"crop anchor not found: {sid} {suffix}")
        await c.shot(P(f"{sid}-{suffix}.png"), y0 - 6, (y1 - 12) if y1 is not None else None)


async def message_above(c, sid, P):
    """Messages shown under the trip description, above the 規劃 button (off-screen after planning)."""
    msgs = await c.js("""(() => { const ta = document.querySelector('textarea'); const b = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === '規劃');
        if (!ta || !b) return [];
        const t0 = ta.getBoundingClientRect().bottom, t1 = b.getBoundingClientRect().top;
        return [...document.querySelectorAll('[data-testid=stAlert]')].filter(a => { const r = a.getBoundingClientRect(); return r.height > 0 && r.top > t0 && r.bottom < t1 && a.innerText.trim(); })
          .map(a => [a.innerText.trim(), a.getBoundingClientRect().top, a.getBoundingClientRect().bottom]); })()""")
    if msgs:
        y0 = await c.y_of_text("行程描述")
        await c.shot(P(f"{sid}-c0-message.png"), y0 - 6, max(m[2] for m in msgs) + 6)
    return [m[0] for m in msgs]


async def pick_scenario(c, label):
    """The option list renders only the visible rows, so type part of the label to filter it first."""
    await c.click_el("document.querySelector('input[role=combobox]')", "combobox")
    await asyncio.sleep(0.6)
    await c.call("Input.insertText", text=label.replace("示範：", "")[:12])
    await asyncio.sleep(0.8)
    await c.click_el(f"[...document.querySelectorAll('[role=option]')].find(o => o.innerText.trim() === {json.dumps(label)})", label)
    await asyncio.sleep(0.8)
    shown = await c.js("document.querySelector('[data-testid=stSelectbox] input').value")
    if label not in shown:
        raise RuntimeError("scenario not selected: " + label)
    await c.click_button("載入情境")
    await c.idle(1.5)


async def answer_questions(c, sid):
    """Answer the clarification radios with their first option (來回 for the trip type), except where the
    scenario is about not answering the direction question."""
    groups = await c.js("[...document.querySelectorAll('[role=radiogroup]')].map(g => [...g.querySelectorAll('label')].map(l => l.innerText.trim()))")
    answers = []
    for gi, opts in enumerate(groups):
        if gi == 0:  # the form's trip type, not a question
            continue
        if sid == "s13" and "去程" in opts:
            continue
        choice = "來回" if "來回" in opts else opts[0]
        answers.append(choice)
        await c.click_el(f"[...[...document.querySelectorAll('[role=radiogroup]')][{gi}].querySelectorAll('label')].find(l => l.innerText.trim() === {json.dumps(choice)})", choice)
        await c.idle(0.6)
    return answers


async def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    prof = os.path.join(outdir, "_profile")
    proc = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={PORT}", f"--user-data-dir={prof}",
                             "--no-first-run", "--hide-scrollbars", f"--window-size={W},{H0}", "about:blank"])
    log = {}
    try:
        async with aiohttp.ClientSession() as s:
            for _ in range(60):
                try:
                    async with s.get(f"http://127.0.0.1:{PORT}/json") as r:
                        tabs = await r.json()
                    page = next(t for t in tabs if t["type"] == "page")
                    break
                except Exception:
                    await asyncio.sleep(0.3)
            async with s.ws_connect(page["webSocketDebuggerUrl"], max_msg_size=0) as ws:
                c = Cdp(ws)
                rd = asyncio.ensure_future(c.reader())
                await c.call("Page.enable")
                await c.call("Emulation.setDeviceMetricsOverride", width=W, height=H0, deviceScaleFactor=DSF, mobile=False)
                await c.call("Page.navigate", url=URL)
                for _ in range(100):
                    await asyncio.sleep(0.3)
                    if await c.js("!!document.querySelector('input[role=combobox]')"):
                        break
                await c.idle(1.5)
                P = lambda n: os.path.join(outdir, n)

                # 1. Initial page, then each expander opened.
                await c.fit()
                await c.dump(P("f00-initial.txt"))
                await c.shot(P("f00-initial.png"), 0, None)
                y = await c.y_of_text("示範情境（模擬）")
                await c.shot(P("f01-header.png"), 0, y - 4)
                y2 = await c.y_of_text("Trip Planner")
                await c.shot(P("f02-scenario.png"), y, y2 - 10)
                await c.click_el("[...document.querySelectorAll('[data-testid=stExpander] summary')].find(s => s.innerText.includes('騎士 Profile'))", "profile")
                await c.idle(1.0)
                await c.fit()
                await c.dump(P("f03-profile.txt"))
                y = await c.y_of_text("騎士 Profile 與歷史 GPX")
                y2 = await c.y_of_text("Trip Planner")
                await c.shot(P("f03-profile.png"), y - 6, y2 - 10)
                await c.click_el("[...document.querySelectorAll('[data-testid=stExpander] summary')].find(s => s.innerText.includes('騎士 Profile'))", "profile close")
                await c.idle(0.8)
                await c.click_el("[...document.querySelectorAll('[data-testid=stExpander] summary')].find(s => s.innerText.includes('可用的公路與地標'))", "vocab")
                await c.idle(1.0)
                await c.fit()
                await c.dump(P("f04-vocab.txt"))
                y = await c.y_of_text("可用的公路與地標")
                y2 = await c.y_of_text("日期")
                await c.shot(P("f04-vocab.png"), y - 6, y2 - 10)
                await c.click_el("[...document.querySelectorAll('[data-testid=stExpander] summary')].find(s => s.innerText.includes('可用的公路與地標'))", "vocab close")
                await c.idle(0.8)
                await c.fit()
                y = await c.y_of_text("Trip Planner")
                await c.shot(P("f05-form.png"), y - 6, None)

                # 2. Every scenario: load, plan, answer questions if asked, capture both tabs.
                for sid, label in SCENARIOS:
                    entry = {"label": label}
                    await c.call("Emulation.setDeviceMetricsOverride", width=W, height=H0, deviceScaleFactor=DSF, mobile=False)
                    await asyncio.sleep(0.5)
                    await c.click_tab("Trip Result") if await c.js("!!document.querySelector('[role=tab]')") else None
                    await c.idle(0.5)
                    await pick_scenario(c, label)
                    await c.fit()
                    entry["desc"] = await c.js("document.querySelector('textarea') ? document.querySelector('textarea').value : ''")
                    y = await c.y_of_text("Trip Planner")
                    await c.shot(P(f"{sid}-a-input.png"), y - 6, None)
                    await c.click_button("規劃")
                    await c.idle(2.0)
                    await c.fit()
                    has_q = await c.js("!![...document.querySelectorAll('button')].find(b => b.innerText.trim() === '回覆並繼續規劃')")
                    entry["asked"] = bool(has_q)
                    if has_q:
                        await c.dump(P(f"{sid}-b-questions.txt"))
                        yb = await c.js("(() => { const b = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === '規劃'); return b.getBoundingClientRect().bottom; })()")
                        yq = await c.js("(() => { const b = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === '回覆並繼續規劃'); return b.getBoundingClientRect().bottom; })()")
                        await c.shot(P(f"{sid}-b-questions.png"), yb + 4, yq + 4)
                        entry["answers"] = await answer_questions(c, sid)
                        await c.click_button("回覆並繼續規劃")
                        await c.idle(2.0)
                        await c.fit()
                    await c.dump(P(f"{sid}-c-result.txt"))
                    entry["message_above"] = await message_above(c, sid, P)
                    yb = await c.js("(() => { const b = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === '規劃'); return b.getBoundingClientRect().bottom; })()")
                    await c.shot(P(f"{sid}-c-result.png"), yb + 4, None)
                    await crops(c, sid, "result", P)
                    if sid == "s01":
                        await c.click_el("[...document.querySelectorAll('details summary')].find(s => s.innerText.includes('規劃結束'))", "status")
                        await c.idle(0.8)
                        await c.fit()
                        y0 = await c.y_of_text("規劃結束")
                        y1 = await c.js("(() => { const d = [...document.querySelectorAll('details')].find(d => d.innerText.includes('規劃結束')); return d.getBoundingClientRect().bottom; })()")
                        await c.shot(P("s01-r0-status-open.png"), y0 - 20, y1 + 4)
                        await c.click_el("[...document.querySelectorAll('details summary')].find(s => s.innerText.includes('規劃結束'))", "status close")
                        await c.idle(0.8)
                        await c.fit()
                    if await c.js("!!document.querySelector('[role=tab]')"):
                        await c.click_tab("Validation")
                        await c.idle(1.0)
                        await c.fit()
                        await c.dump(P(f"{sid}-d-validation.txt"))
                        yt = await c.js("(() => { const t = document.querySelector('[role=tablist]'); return t ? t.getBoundingClientRect().top : null; })()")
                        await c.shot(P(f"{sid}-d-validation.png"), yt - 4, None)
                        await crops(c, sid, "validation", P)
                        if CROPS.get(sid, {}).get("candidates"):
                            await c.click_el("[...document.querySelectorAll('details summary')].find(s => s.innerText.includes('全部候選'))", "candidates")
                            await c.idle(1.0)
                            await c.fit()
                            await crops(c, sid, "candidates", P)
                            await c.click_el("[...document.querySelectorAll('details summary')].find(s => s.innerText.includes('全部候選'))", "candidates close")
                            await c.idle(0.8)
                        await c.click_tab("Trip Result")
                        await c.idle(0.8)
                    log[sid] = entry
                    print(sid, "asked" if entry["asked"] else "", flush=True)
                rd.cancel()
    finally:
        proc.terminate()
        time.sleep(1)
        with open(os.path.join(outdir, "capture-log.json"), "w", encoding="utf-8") as f:
            json.dump(log, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
    print("done")
