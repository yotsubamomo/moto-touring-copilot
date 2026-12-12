"""W-MVP-IMPL evidence: drive the real demo entry (`app/demo.py`, synthetic data, no API) in headless
Chrome and record screenshots, layout measures and page-text checks (derivation-mvp-plus-impl §5.1:
AC-12, V-1, V-7).

usage: py -3 docs/cr/CR-02-mvp-plus-impl/capture_mvp_impl.py <mode> <url> <outdir> <profile-dir> [tag]
  mode layout  AC-12: 1920x1080 and 1366x768, Initial, S-01 and S-06 (both tabs); full-page
               screenshots with the first-screen line, and `<tag>-layouts.json` (the measures of
               docs/cr/CR-02-art-direction/capture_layouts.py).
  mode narrow  V-7: 375 px wide, Initial, S-01 and S-06: no horizontal scrolling, Mission Input above
               Trip Result, every visual image loaded (naturalWidth > 0); `<tag>-narrow.json`.
  mode ops     V-1: the operations of §5.1 V-1 at 1366x768, one screenshot per step and
               `<tag>-ops.json` with each check's result.
  mode low     AC-9: S-01 and S-06 (both tabs) at 1366x768 under the low-contrast filter of
               docs/cr/CR-02-art-direction/capture_mvp.py (an approximation of a projector).
Start the demo entry first from the repository root (it reads the root `.streamlit/config.toml`):
`PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py --server.port 8520`.
The Chrome profile goes to <profile-dir> (outside the evidence folder). Every PNG is written again
by PIL with no metadata chunk. The JSON files hold no local path. Reuses the CDP helper of
docs/final/ui-guide/capture_ui_guide.py and the measure of capture_layouts.py (not changed).
"""
import asyncio, base64, json, os, subprocess, sys

import aiohttp
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "final", "ui-guide"))
sys.path.insert(0, os.path.join(HERE, "..", "CR-02-art-direction"))
import capture_ui_guide as G  # noqa: E402
import capture_layouts as L  # noqa: E402

G.DSF = 1.0
CDP_PORT = 9341
CASES = [("s01", "示範：可行的計畫（附上 Planner 的補充說明）"), ("s06", "示範：重新規劃兩次之後仍然不可行")]
LABEL = {
    "s03": "示範：來回行程的休息需要選擇方向（同一座加油站在去程與回程）",
    "s04": "示範：同一輪追問起點、行程型態與休息地點",
    "s05": "示範：重新規劃後找到可行的出發時間",
    "s06": CASES[1][1],
    "s08": "示範：沒有對應的路線快照",
    "s11": "示範：Planner 拒絕回覆",
    "s01": CASES[0][1],
}
IDLE = "尚未規劃。填好 Trip Planner 的條件後按「規劃」。"
NO_PLAN = "這次沒有產生計畫，原因見 Trip Planner 的訊息。"
STALE_START = "結果已過期"
INCOMPLETE = "還有必須回答的題目沒有回答。"

ZONES = """(() => {
  const vis = e => e && e.getBoundingClientRect().height > 0;
  const ta = document.querySelector('textarea');
  const tabs = document.querySelector('[role=tablist]');
  const box = e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top),
                                                                  Math.round(r.right), Math.round(r.bottom)]; };
  const col = e => e && e.closest('[data-testid=stColumn]');
  const mission = col(ta), result = col(tabs);
  const imgs = [...document.querySelectorAll('img.rg-clock, img.rg-day, img.rg-topo, img.rg-logo, img.rg-strip, img.rg-idleart')];
  return {mission: mission ? box(mission) : null, result: result ? box(result) : null,
          same_column: !!(mission && result && mission === result),
          textarea: ta ? box(ta) : null, tablist: tabs ? box(tabs) : null,
          images: imgs.filter(vis).map(i => [i.className, i.naturalWidth]),
          hscroll: document.documentElement.scrollWidth > document.documentElement.clientWidth,
          scrollWidth: document.documentElement.scrollWidth, clientWidth: document.documentElement.clientWidth};
})()"""

PANEL_TEXT = """(() => { const p = [...document.querySelectorAll('[role=tabpanel]')].find(p => !p.hidden &&
    p.getBoundingClientRect().height > 0); return p ? p.innerText : null; })()"""
PANEL_HAS = """((sel) => { const p = [...document.querySelectorAll('[role=tabpanel]')].find(p => !p.hidden &&
    p.getBoundingClientRect().height > 0); return p ? p.querySelectorAll(sel).length : -1; })"""


def strip_png(path):
    """Write the PNG again with pixels only (no tEXt, iTXt, eXIf, ...); colours quantised to 256."""
    im = Image.open(path).convert("RGB")
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT).save(path, optimize=True)


async def shot(c, path, w, h, line=True):
    G.W = w
    hh = await c.fit()
    r = await c.call("Page.captureScreenshot", format="png", captureBeyondViewport=True,
                     clip={"x": 0, "y": 0, "width": w, "height": hh - 40, "scale": 1})
    with open(path, "wb") as f:
        f.write(base64.b64decode(r["data"]))
    if line:
        L.fold(path, h, f"first screen {w}x{h}")
    strip_png(path)
    await c.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=w < 768)
    await asyncio.sleep(0.5)


async def open_page(c, url, w, h):
    G.W = w
    await c.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=w < 768)
    await c.call("Page.navigate", url=url)
    for _ in range(100):
        await asyncio.sleep(0.3)
        if await c.js("!!document.querySelector('input[role=combobox]')"):
            break
    await c.idle(2.0)


async def plan_case(c, sid, w):
    G.W = w
    await G.pick_scenario(c, LABEL[sid])
    await c.fit()
    await c.click_button("規劃")
    await c.idle(2.5)
    await c.fit()


async def reply_if_asked(c, sid):
    await c.fit()                              # every element inside the viewport before a click
    if await c.js("!![...document.querySelectorAll('button')].find(b => b.innerText.trim() === '回覆並繼續規劃')"):
        await G.answer_questions(c, sid)
        await c.click_button("回覆並繼續規劃")
        await c.idle(2.5)
        await c.fit()


async def layout(c, url, outdir, tag):
    results = {}
    for w, h in L.WINDOWS:
        G.W = w
        await open_page(c, url, w, h)
        name = f"{tag}-{w}"
        await L.state(c, outdir, f"{name}-initial", w, h, results)
        strip_png(os.path.join(outdir, f"{name}-initial.png"))
        for sid, _ in CASES:
            await plan_case(c, sid, w)
            await reply_if_asked(c, sid)
            if not await c.js("!!document.querySelector('img.rg-clock')"):
                raise RuntimeError(f"no result drawn for {name} {sid}")
            for tab, part in (("Trip Result", "trip"), ("Validation", "validation")):
                await c.click_tab(tab)
                await c.idle(1.0)
                await L.state(c, outdir, f"{name}-{sid}-{part}", w, h, results)
                strip_png(os.path.join(outdir, f"{name}-{sid}-{part}.png"))
                await c.fit()
            await c.click_tab("Trip Result")
            await c.idle(0.8)
            await c.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
            await c.js("window.scrollTo(0, 0)")
    return results


async def narrow(c, url, outdir, tag):
    w, h = 375, 812
    out = {}
    await open_page(c, url, w, h)
    for sid in ("initial", "s01", "s06"):
        if sid != "initial":
            await plan_case(c, sid, w)
            await reply_if_asked(c, sid)
            await c.click_tab("Trip Result")
            await c.idle(1.0)
        await c.fit()
        z = await c.js(ZONES)
        z["mission_above_result"] = bool(z["mission"] and z["result"] and z["mission"][3] <= z["result"][1])
        z["images_loaded"] = bool(z["images"]) and all(n > 0 for _, n in z["images"])
        z["no_hscroll"] = not z["hscroll"]
        z["pass"] = z["mission_above_result"] and z["images_loaded"] and z["no_hscroll"]
        out[sid] = z
        await shot(c, os.path.join(outdir, f"{tag}-375-{sid}.png"), w, h, line=False)
    return out


def check(log, name, ok, detail=None):
    log.append({"check": name, "pass": bool(ok), "detail": detail})
    print(("PASS " if ok else "FAIL ") + name, "" if detail is None else detail)


async def panel_text(c, tab):
    await c.click_tab(tab)
    await c.idle(0.8)
    return await c.js(PANEL_TEXT) or ""


async def panel_count(c, sel):
    return await c.js(f"({PANEL_HAS})({json.dumps(sel)})")


async def ops(c, url, outdir, tag):
    w, h = 1366, 768
    log = []
    P = lambda n: os.path.join(outdir, f"{tag}-ops-{n}.png")  # noqa: E731
    await open_page(c, url, w, h)
    z = await c.js(ZONES)
    check(log, "initial: two zones side by side (Mission Input left of Trip Result)",
          z["mission"] and z["result"] and z["mission"][2] <= z["result"][0], z)
    text = await panel_text(c, "Trip Result")
    check(log, "initial: Trip Result shows the idle art and TX-APP-IDLE", IDLE in text and
          await panel_count(c, "img.rg-idleart") == 1)
    await shot(c, P("0-initial"), w, h)
    # 1. plan
    await plan_case(c, "s01", w)
    text = await panel_text(c, "Trip Result")
    check(log, "1 plan: Departure Clock, four cards and Daylight Window",
          await panel_count(c, "img.rg-clock") == 1 and await panel_count(c, "[data-testid=stMetric]") == 4
          and await panel_count(c, "img.rg-day") == 1 and await panel_count(c, "img.rg-idleart") == 0)
    await shot(c, P("1-plan"), w, h)
    # 4. the route block is in the left zone
    route = await c.js("""(() => { const m = [...document.querySelectorAll('[data-testid=stMetric]')]
        .find(e => e.innerText.includes('里程')); const col = e => e && e.closest('[data-testid=stColumn]');
        const ta = document.querySelector('textarea'); return !!(m && col(m) && col(ta) &&
        col(m).contains(ta) && m.getBoundingClientRect().top > ta.getBoundingClientRect().bottom); })()""")
    check(log, "4 route block: in Mission Input, after the form", route)
    # 2. change a field -> stale notice above the tabs, old result kept
    before = await c.js("document.querySelector('img.rg-clock').src.length")
    await c.fit()
    await c.click_el("(() => { const n = [...document.querySelectorAll('[data-testid=stNumberInput]')]"
                     ".find(n => n.innerText.includes('出發油量')); return n && n.querySelector("
                     "'[data-testid=stNumberInputStepUp]'); })()", "fuel +")
    await c.idle(1.5)
    stale = await c.js(f"""(() => {{ const a = [...document.querySelectorAll('[data-testid=stAlert]')]
        .find(a => a.innerText.trim().startsWith({json.dumps(STALE_START)})); const t = document.querySelector('[role=tablist]');
        const col = e => e && e.closest('[data-testid=stColumn]');
        return a ? [a.innerText.trim(), a.getBoundingClientRect().bottom <= t.getBoundingClientRect().top,
                    col(a) === col(t)] : null; }})()""")
    kept = await c.js("document.querySelector('img.rg-clock') ? document.querySelector('img.rg-clock').src.length : -1")
    check(log, "2 change a field: TX-APP-STALE above the tabs in Trip Result, names the field, result kept",
          stale and stale[1] and stale[2] and "出發油量" in stale[0] and kept == before, stale)
    await shot(c, P("2-stale"), w, h)
    # 3. plan again -> the notice goes, the result is new
    await c.fit()
    await c.click_button("規劃")
    await c.idle(2.5)
    gone = await c.js(f"![...document.querySelectorAll('[data-testid=stAlert]')].some(a => a.innerText.trim().startsWith({json.dumps(STALE_START)}))")
    check(log, "3 plan again: the stale notice is gone and a result is shown",
          gone and await c.js("!!document.querySelector('img.rg-clock')"))
    await shot(c, P("3-replanned"), w, h)
    # 5. clarification: incomplete, then answered
    await plan_case(c, "s04", w)
    await c.fit()
    await c.click_button("回覆並繼續規劃")
    await c.idle(2.0)
    incomplete = await c.js(f"[...document.querySelectorAll('[data-testid=stAlert]')].some(a => a.innerText.includes({json.dumps(INCOMPLETE)}))")
    chat_left = await c.js("""(() => { const m = document.querySelector('[data-testid=stChatMessage]');
        const col = e => e && e.closest('[data-testid=stColumn]'); const ta = document.querySelector('textarea');
        return !!(m && col(m) && col(m).contains(ta)); })()""")
    check(log, "5 clarification: left unanswered gives TX-APP-CLARIFY-INCOMPLETE; the questions are in Mission Input",
          incomplete and chat_left)
    await shot(c, P("5a-incomplete"), w, h)
    await reply_if_asked(c, "s04")
    check(log, "5 clarification: answered and replied gives a result",
          await c.js("!!document.querySelector('img.rg-clock')"))
    await shot(c, P("5b-answered"), w, h)
    # 6. replanning: replan-found and replan-infeasible
    for sid in ("s05", "s06"):
        await plan_case(c, sid, w)
        await reply_if_asked(c, sid)
        text = await panel_text(c, "Validation")
        check(log, f"6 replanning {sid}: Validation Matrix, Mission Validation and the replanning record",
              await panel_count(c, ".rg-mx") == 1 and await panel_count(c, ".rg-lights") == 1
              and "重新規劃紀錄" in text)
        await shot(c, P(f"6-{sid}-validation"), w, h)
        await c.click_tab("Trip Result")
        await c.idle(0.8)
    # no plan: planner-unavailable -> TX-APP-NO-PLAN in both tabs; no visual result component
    await plan_case(c, "s11", w)
    t1 = await panel_text(c, "Trip Result")
    t2 = await panel_text(c, "Validation")
    check(log, "no plan (planner-unavailable): TX-APP-NO-PLAN in both tabs",
          NO_PLAN in t1 and NO_PLAN in t2 and await c.js("!document.querySelector('img.rg-clock, img.rg-day, .rg-mx, .rg-lights, img.rg-idleart')"))
    await c.click_tab("Trip Result")
    await shot(c, P("7-no-plan"), w, h)
    # route error: snapshot-missing -> no visual result component
    await plan_case(c, "s08", w)
    check(log, "route error (snapshot-missing): no Departure Clock, Daylight Window, matrix or lights",
          await c.js("!document.querySelector('img.rg-clock, img.rg-day, .rg-mx, .rg-lights, img.rg-idleart')"))
    await shot(c, P("8-route-error"), w, h)
    return log


# AC-9's low-contrast screenshots: the filter of docs/cr/CR-02-art-direction/capture_mvp.py (D7: a
# washed-out projector in a lit room, simulated in the browser only; an approximation, not a projector).
LOW = "document.documentElement.style.filter = 'contrast(0.6) brightness(1.15)'"
OFF = "document.documentElement.style.filter = ''"


async def low(c, url, outdir, tag):
    w, h = 1366, 768
    await open_page(c, url, w, h)
    done = []
    for sid, _ in CASES:
        await plan_case(c, sid, w)
        await reply_if_asked(c, sid)
        for tab, part in (("Trip Result", "trip"), ("Validation", "validation")):
            await c.click_tab(tab)
            await c.idle(1.0)
            await c.js(LOW)
            await asyncio.sleep(0.5)
            await shot(c, os.path.join(outdir, f"{tag}-{w}-{sid}-{part}-low.png"), w, h, line=False)
            await c.js(OFF)
            done.append(f"{sid}-{part}")
        await c.click_tab("Trip Result")
        await c.idle(0.8)
    return done


async def main(mode, url, outdir, profile, tag):
    os.makedirs(outdir, exist_ok=True)
    proc = subprocess.Popen([G.CHROME, "--headless=new", f"--remote-debugging-port={CDP_PORT}",
                             f"--user-data-dir={profile}", "--no-first-run", "--hide-scrollbars",
                             "--window-size=1920,1080", "about:blank"])
    try:
        async with aiohttp.ClientSession() as s:
            for _ in range(60):
                try:
                    async with s.get(f"http://127.0.0.1:{CDP_PORT}/json") as r:
                        tabs = await r.json()
                    break
                except aiohttp.ClientError:
                    await asyncio.sleep(0.3)
            ws_url = [t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"]
            async with s.ws_connect(ws_url, max_msg_size=0) as ws:
                c = G.Cdp(ws)
                task = asyncio.create_task(c.reader())
                await c.call("Page.enable")
                result = await {"layout": layout, "narrow": narrow, "ops": ops, "low": low}[mode](c, url, outdir, tag)
                task.cancel()
    finally:
        proc.terminate()
    with open(os.path.join(outdir, f"{tag}-{mode}.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print(json.dumps(result, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    args = sys.argv[1:]
    asyncio.run(main(args[0], args[1], args[2], args[3], args[4] if len(args) > 4 else args[0]))
