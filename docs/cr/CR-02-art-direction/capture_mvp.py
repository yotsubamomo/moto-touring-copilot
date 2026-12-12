"""Full-page screenshots of the MVP+ PoC (poc-streamlit/app_mvp.py on port 8512), synthetic data only.

usage: py -3 docs/cr/CR-02-art-direction/capture_mvp.py <outdir>
Initial page, then S-01 and S-06 (each: Trip Result and Validation & Replanning), then the same two
result pages under a low-contrast filter (D7: a washed-out projector, simulated in the browser only).
Also writes the visible text of each state (<name>.txt) for the wording scan. Reuses the CDP helper
of docs/final/ui-guide/capture_ui_guide.py.
"""
import asyncio, os, subprocess, sys
import aiohttp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "final", "ui-guide"))
import capture_ui_guide as G  # noqa: E402

G.DSF = 1.0
PORT, URL = 9337, "http://localhost:8512/"
CASES = [("s01", "示範：可行的計畫（附上 Planner 的補充說明）"), ("s06", "示範：重新規劃兩次之後仍然不可行")]
# contrast(.6) lifts black to about #333 and brightness(1.15) flattens the top: a projector in a lit room.
LOW = "document.documentElement.style.filter = 'contrast(0.6) brightness(1.15)'"
OFF = "document.documentElement.style.filter = ''"


async def full(c, path):
    await c.fit()
    await c.dump(path[:-4] + ".txt")
    await c.shot(path, 0, None)
    await c.call("Emulation.setDeviceMetricsOverride", width=G.W, height=G.H0, deviceScaleFactor=G.DSF, mobile=False)
    await asyncio.sleep(0.6)


async def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    proc = subprocess.Popen([G.CHROME, "--headless=new", f"--remote-debugging-port={PORT}",
                             f"--user-data-dir={os.path.join(outdir, '_profile')}", "--no-first-run",
                             "--hide-scrollbars", f"--window-size={G.W},{G.H0}", "about:blank"])
    try:
        async with aiohttp.ClientSession() as s:
            for _ in range(60):
                try:
                    async with s.get(f"http://127.0.0.1:{PORT}/json") as r:
                        tabs = await r.json()
                    break
                except aiohttp.ClientError:
                    await asyncio.sleep(0.3)
            ws_url = [t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"]
            async with s.ws_connect(ws_url, max_msg_size=0) as ws:
                c = G.Cdp(ws)
                task = asyncio.create_task(c.reader())
                await c.call("Page.enable")
                await c.call("Emulation.setDeviceMetricsOverride", width=G.W, height=G.H0, deviceScaleFactor=G.DSF, mobile=False)
                await c.call("Page.navigate", url=URL)
                for _ in range(100):
                    await asyncio.sleep(0.3)
                    if await c.js("!!document.querySelector('input[role=combobox]')"):
                        break
                await c.idle(1.5)
                await full(c, os.path.join(outdir, "mvp-initial.png"))
                for sid, label in CASES:
                    await G.pick_scenario(c, label)
                    await c.fit()                      # the 規劃 button must be inside the viewport
                    await c.click_button("規劃")
                    await c.idle(2.5)
                    await c.fit()
                    if await c.js("!![...document.querySelectorAll('button')].find(b => b.innerText.trim() === '回覆並繼續規劃')"):
                        await G.answer_questions(c, sid)
                        await c.click_button("回覆並繼續規劃")
                        await c.idle(2.5)
                        await c.fit()
                    if not await c.js("!!document.querySelector('img.rg-clock')"):
                        raise RuntimeError("no result drawn for " + sid)
                    await c.click_tab("Trip Result")
                    await c.idle(1.0)
                    await full(c, os.path.join(outdir, f"mvp-{sid}-trip.png"))
                    await c.fit()                      # the tabs must be inside the viewport
                    await c.click_tab("Validation")
                    await c.idle(1.0)
                    if not await c.js("!![...document.querySelectorAll('img.rg-clock, .rg-mx')].find(e => e.closest('[role=tabpanel]') && !e.closest('[hidden]') && e.classList.contains('rg-mx'))"):
                        raise RuntimeError("validation tab not shown for " + sid)
                    await full(c, os.path.join(outdir, f"mvp-{sid}-validation.png"))
                    await c.js(LOW)
                    await asyncio.sleep(0.4)
                    await full(c, os.path.join(outdir, f"mvp-{sid}-validation-low.png"))
                    await c.fit()
                    await c.click_tab("Trip Result")
                    await c.idle(1.0)
                    await full(c, os.path.join(outdir, f"mvp-{sid}-trip-low.png"))
                    await c.js(OFF)
                    await c.js("window.scrollTo(0, 0)")
                task.cancel()
    finally:
        proc.terminate()
    print("done")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
