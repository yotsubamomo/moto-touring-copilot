"""Full-page screenshots of the 方案 B mockup (mockup_b.py on port 8503), both demo states and both tabs.

usage: py -3 docs/cr/CR-02-appendix/poc-layout-b/capture_mockup.py <outdir> [width]
Reuses the CDP helper of docs/final/ui-guide/capture_ui_guide.py. Synthetic data only.
"""
import asyncio, base64, json, os, subprocess, sys
import aiohttp

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "final", "ui-guide"))
import capture_ui_guide as G  # noqa: E402

PORT, URL = 9335, "http://localhost:8503/"
STATES = [("b-s01", "S-01 可行的計畫"), ("b-s06", "S-06 重新規劃兩次之後仍然不可行")]


async def full(c, path, w):
    h = await c.js("(() => { const m = document.querySelector('[data-testid=stMain]'); return m.scrollHeight; })()")
    await c.call("Emulation.setDeviceMetricsOverride", width=w, height=int(h) + 30, deviceScaleFactor=1.25, mobile=False)
    await asyncio.sleep(1.5)
    r = await c.call("Page.captureScreenshot", format="png")
    with open(path, "wb") as f:
        f.write(base64.b64decode(r["data"]))


async def main(outdir, w):
    os.makedirs(outdir, exist_ok=True)
    proc = subprocess.Popen([G.CHROME, "--headless=new", f"--remote-debugging-port={PORT}",
                             f"--user-data-dir={os.path.join(outdir, '_profile')}", "--no-first-run",
                             "--hide-scrollbars", f"--window-size={w},900", "about:blank"])
    try:
        async with aiohttp.ClientSession() as s:
            for _ in range(50):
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
                await c.call("Emulation.setDeviceMetricsOverride", width=w, height=900, deviceScaleFactor=1.25, mobile=False)
                await c.call("Page.navigate", url=URL)
                await asyncio.sleep(6)
                await c.idle(2)
                for sid, label in STATES:
                    await c.click_el("document.querySelector('input[role=combobox]')", "combobox")
                    await asyncio.sleep(0.6)
                    await c.click_el(f"[...document.querySelectorAll('[role=option]')].find(o => o.innerText.trim() === {json.dumps(label)})", label)
                    await c.idle(1.5)
                    await c.click_tab("Trip Result")
                    await c.idle(1.0)
                    await full(c, os.path.join(outdir, f"{sid}-trip.png"), w)
                    await c.call("Emulation.setDeviceMetricsOverride", width=w, height=900, deviceScaleFactor=1.25, mobile=False)
                    await c.click_tab("Validation")
                    await c.idle(1.0)
                    await full(c, os.path.join(outdir, f"{sid}-validation.png"), w)
                    await c.call("Emulation.setDeviceMetricsOverride", width=w, height=900, deviceScaleFactor=1.25, mobile=False)
                    await asyncio.sleep(0.8)
                task.cancel()
    finally:
        proc.terminate()
    print("done")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1440))
