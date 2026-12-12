"""D13: Centered vs Wide MVP+ at two browser windows, full-page screenshots and layout measures.

usage: py -3 docs/cr/CR-02-art-direction/capture_layouts.py <outdir>
Needs the two PoC servers: app_mvp.py (centered) on 8512 and app_wide.py (wide) on 8513, synthetic
demo data only. For each layout and each window (1920x1080, 1366x768): the Initial Page, then S-01
and S-06 (Trip Result and Validation & Replanning). Each screenshot is the whole page at the window's
width; a dashed line marks the bottom of the first screen. Writes `layouts.json` with, per state:
- page height, and horizontal scrolling (scrollWidth > clientWidth);
- core: from the top of the tab panel to the bottom of the last core element (status badge,
  Departure Clock, the four metric cards, Daylight Window), in px from the page top;
- core_in_first_screen: the core ends inside the first screen (no scrolling at all);
- with_button: the 規劃 button and the core fit in one screen (top of one to bottom of the other);
- scroll_to_core: how far the page must scroll from the top to show the whole core.
Reuses the CDP helper of docs/final/ui-guide/capture_ui_guide.py.
"""
import asyncio, base64, json, os, subprocess, sys
import aiohttp
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "final", "ui-guide"))
import capture_ui_guide as G  # noqa: E402

G.DSF = 1.0
CDP_PORT = 9338
LAYOUTS = [("centered", "http://localhost:8512/"), ("wide", "http://localhost:8513/"),
           ("sidebar", "http://localhost:8514/")]


async def _fit(self):
    """As G.Cdp.fit, but also as tall as the sidebar (it scrolls on its own and may be the longer one)."""
    h = await self.js("""(() => { const m = document.querySelector('[data-testid=stMain]');
        const s = document.querySelector('[data-testid=stSidebarContent]');
        return Math.max(m ? m.scrollHeight : document.body.scrollHeight, s ? s.scrollHeight : 0); })()""")
    h = int(h) + 40
    await self.call("Emulation.setDeviceMetricsOverride", width=G.W, height=h, deviceScaleFactor=G.DSF, mobile=False)
    await asyncio.sleep(1.2)
    return h


G.Cdp.fit = _fit
WINDOWS = [(1920, 1080), (1366, 768)]
CASES = [("s01", "示範：可行的計畫（附上 Planner 的補充說明）"), ("s06", "示範：重新規劃兩次之後仍然不可行")]

MEASURE = """(() => {
  const de = document.documentElement;
  const vis = e => e && e.getBoundingClientRect().height > 0;
  const panel = [...document.querySelectorAll('[role=tabpanel]')].find(p => !p.hidden && vis(p));
  const btn = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === '規劃');
  const box = e => { const r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom)]; };
  const out = {hscroll: de.scrollWidth > de.clientWidth, scrollWidth: de.scrollWidth, clientWidth: de.clientWidth,
               height: Math.round((document.querySelector('[data-testid=stMain]') || document.body).scrollHeight),
               button: btn ? box(btn) : null, button_in_sidebar: !!(btn && btn.closest('[data-testid=stSidebar]'))};
  if (panel) {
    const core = [];
    const clock = panel.querySelector('img.rg-clock'), day = panel.querySelector('img.rg-day');
    const metrics = [...panel.querySelectorAll('[data-testid=stMetric]')].filter(vis);
    if (clock) core.push(box(clock.closest('.rg-panel')));
    if (metrics.length) core.push(box(metrics[metrics.length - 1]));
    const mx = panel.querySelector('.rg-mx');
    out.panel_top = box(panel)[0];
    out.decision = core.length ? [out.panel_top, Math.max(...core.map(c => c[1]))] : null;
    if (day) core.push(box(day.closest('.rg-panel')));
    out.core = core.length ? [out.panel_top, Math.max(...core.map(c => c[1]))] : null;
    out.matrix = mx ? box(mx.closest('.rg-panel')) : null;
    out.metrics = metrics.length;
  }
  return out;
})()"""


def fold(path, h, label):
    """Draw the bottom of the first screen on the full-page screenshot."""
    im = Image.open(path).convert("RGB")
    if im.height > h:
        d = ImageDraw.Draw(im)
        for x in range(0, im.width, 18):
            d.line([(x, h), (x + 10, h)], fill=(255, 181, 71), width=3)
        d.rectangle([im.width - 236, h - 30, im.width - 8, h - 4], fill=(13, 20, 23))
        d.text((im.width - 228, h - 26), label, fill=(255, 181, 71))
    im.save(path)


async def shot_full(c, path, w):
    h = await c.fit()
    r = await c.call("Page.captureScreenshot", format="png", captureBeyondViewport=True,
                     clip={"x": 0, "y": 0, "width": w, "height": h - 40, "scale": 1})
    with open(path, "wb") as f:
        f.write(base64.b64decode(r["data"]))


async def state(c, outdir, name, w, h, results):
    m = await c.js(MEASURE)                    # measured at the full-page height: positions from the top
    for key in ("decision", "core"):
        if m.get(key):
            top, bottom = m[key]
            m[f"{key}_in_first_screen"] = bottom <= h
            m[f"scroll_to_{key}"] = max(0, bottom - h)
            if m["button"]:
                m[f"{key}_with_button"] = max(bottom, m["button"][1]) - min(top, m["button"][0]) <= h
                # After 規劃: the page is where the button was clicked (its bottom 16 px above the
                # bottom of the screen); a sidebar scrolls on its own, so the page is still at the top.
                y = 0 if m["button_in_sidebar"] else max(0, m["button"][1] + 16 - h)
                m[f"after_click_{key}"] = (-(y - top) if top < y else bottom - (y + h) if bottom > y + h else 0)
    results[name] = m
    path = os.path.join(outdir, name + ".png")
    await shot_full(c, path, w)
    fold(path, h, f"first screen {w}x{h}")
    await c.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
    await asyncio.sleep(0.5)


async def run(c, outdir, layout, url, w, h, results):
    G.W = w
    await c.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
    await c.call("Page.navigate", url=url)
    for _ in range(100):
        await asyncio.sleep(0.3)
        if await c.js("!!document.querySelector('input[role=combobox]')"):
            break
    await c.idle(2.0)
    tag = f"{layout}-{w}"
    await state(c, outdir, f"{tag}-initial", w, h, results)
    for sid, label in CASES:
        await G.pick_scenario(c, label)
        await c.fit()
        await c.click_button("規劃")
        await c.idle(2.5)
        await c.fit()
        if await c.js("!![...document.querySelectorAll('button')].find(b => b.innerText.trim() === '回覆並繼續規劃')"):
            await G.answer_questions(c, sid)
            await c.click_button("回覆並繼續規劃")
            await c.idle(2.5)
            await c.fit()
        if not await c.js("!!document.querySelector('img.rg-clock')"):
            raise RuntimeError(f"no result drawn for {tag} {sid}")
        await c.click_tab("Trip Result")
        await c.idle(1.0)
        await state(c, outdir, f"{tag}-{sid}-trip", w, h, results)
        await c.fit()
        await c.click_tab("Validation")
        await c.idle(1.0)
        if not await c.js("!![...document.querySelectorAll('[role=tabpanel]')].find(p => !p.hidden && p.querySelector('.rg-mx'))"):
            raise RuntimeError(f"validation tab not shown for {tag} {sid}")
        await state(c, outdir, f"{tag}-{sid}-validation", w, h, results)
        await c.fit()
        await c.click_tab("Trip Result")
        await c.idle(0.8)
        await c.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
        await c.js("window.scrollTo(0, 0)")


async def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    proc = subprocess.Popen([G.CHROME, "--headless=new", f"--remote-debugging-port={CDP_PORT}",
                             f"--user-data-dir={os.path.join(outdir, '_profile')}", "--no-first-run",
                             "--hide-scrollbars", "--window-size=1920,1080", "about:blank"])
    results = {}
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
                for layout, url in LAYOUTS:
                    for w, h in WINDOWS:
                        await run(c, outdir, layout, url, w, h, results)
                task.cancel()
    finally:
        proc.terminate()
    with open(os.path.join(outdir, "layouts.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    for k, m in results.items():
        print(k, {x: m.get(x) for x in ("hscroll", "height", "button", "decision", "scroll_to_decision",
                                         "after_click_decision", "core", "scroll_to_core", "after_click_core",
                                         "matrix") if m.get(x) is not None})


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
