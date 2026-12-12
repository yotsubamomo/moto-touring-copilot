"""Full-page screenshots of the three concepts and of the Streamlit feasibility proof.

usage: py -3 docs/cr/CR-02-art-direction/capture_art.py <outdir>
Needs the comparison page served on http://localhost:8510/ (python -m http.server, this folder) and
the PoC on http://localhost:8511/. Reuses the CDP helper of docs/final/ui-guide/capture_ui_guide.py.
Synthetic data only.
"""
import asyncio, base64, os, subprocess, sys
import aiohttp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "final", "ui-guide"))
import capture_ui_guide as G  # noqa: E402

PORT = 9336
FRAMES = [f"{c}-{s}" for c in "ABC" for s in ("S-01", "S-06")]


async def shot(c, path, w, height_js, dsf=1.0):
    h = int(await c.js(height_js))
    await c.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=dsf, mobile=False)
    await asyncio.sleep(1.2)
    r = await c.call("Page.captureScreenshot", format="png")
    with open(path, "wb") as f:
        f.write(base64.b64decode(r["data"]))
    await c.call("Emulation.setDeviceMetricsOverride", width=w, height=900, deviceScaleFactor=dsf, mobile=False)


async def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    proc = subprocess.Popen([G.CHROME, "--headless=new", f"--remote-debugging-port={PORT}",
                             f"--user-data-dir={os.path.join(outdir, '_profile')}", "--no-first-run",
                             "--hide-scrollbars", "--window-size=1280,900", "about:blank"])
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
                for f in FRAMES:
                    await c.call("Emulation.setDeviceMetricsOverride", width=1280, height=900, deviceScaleFactor=1, mobile=False)
                    await c.call("Page.navigate", url=f"http://localhost:8510/index.html?solo={f}")
                    await asyncio.sleep(1.5)
                    await shot(c, os.path.join(outdir, f"{f.lower()}.png"), 1280,
                               "document.querySelector('#solo .frame').offsetHeight")
                await c.call("Emulation.setDeviceMetricsOverride", width=1100, height=900, deviceScaleFactor=1, mobile=False)
                await c.call("Page.navigate", url="http://localhost:8511/")
                await asyncio.sleep(7)
                await c.idle(2)
                main_h = "document.querySelector('[data-testid=stMain]').scrollHeight + 20"
                await shot(c, os.path.join(outdir, "poc-s01.png"), 1100, main_h)
                await c.click_el("[...document.querySelectorAll('button')].find(b => b.innerText.trim() === 'S-06')", "S-06")
                await asyncio.sleep(2)
                await c.idle(1.5)
                await shot(c, os.path.join(outdir, "poc-s06.png"), 1100, main_h)
                task.cancel()
    finally:
        proc.terminate()
    print("done")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
