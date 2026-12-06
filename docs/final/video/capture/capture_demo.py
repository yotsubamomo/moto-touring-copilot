"""Drive headless Chrome over CDP to capture 1920x1080 frames of the local Streamlit demo entry.

Start the demo entry first (`PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py`,
port 8501). It shows synthetic data only. Needs Chrome and aiohttp (installed with edge-tts).
The frames used in the video are copied by hand into ../demo-frames/:
feasible.json a0_loaded -> d1, a2_result -> d2; feasible-validation.json a4_validation -> d3;
infeasible.json b3_reason -> d4, b5_replan -> d5.

usage: py -3 capture_demo.py <outdir> <spec.json>
spec: {"scenario": "<option text>", "steps": [ {"op": ..., ...}, ... ]}
ops: dump (writes text), shot {"name", "scroll_text"?, "offset"?}, click_text {"text", "role"?}, wait {"s"}
"""
import asyncio, base64, json, os, subprocess, sys, time
import aiohttp

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9333
W, H, DSF = 1120, 630, 1920 / 1120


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
        d = await asyncio.wait_for(fut, 60)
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

    async def click_text(self, text, role=None):
        sel = f"[role={role}]" if role else "button, [role=option], [role=tab], p, span, div, label"
        pos = await self.js(f"""(() => {{
          const els = [...document.querySelectorAll({json.dumps(sel)})].filter(e => e.innerText && e.innerText.trim() === {json.dumps(text)});
          const e = els[els.length - 1]; if (!e) return null;
          e.scrollIntoView({{block: 'center'}}); const r = e.getBoundingClientRect();
          return [r.x + r.width / 2, r.y + r.height / 2];
        }})()""")
        if not pos:
            raise RuntimeError(f"not found: {text}")
        await asyncio.sleep(0.3)
        pos = await self.js(f"""(() => {{
          const els = [...document.querySelectorAll({json.dumps(sel)})].filter(e => e.innerText && e.innerText.trim() === {json.dumps(text)});
          const r = els[els.length - 1].getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2];
        }})()""")
        await self.click_xy(*pos)


async def main(outdir, spec):
    os.makedirs(outdir, exist_ok=True)
    prof = os.path.join(outdir, "_profile")
    proc = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={PORT}", f"--user-data-dir={prof}",
                             "--no-first-run", "--hide-scrollbars", f"--window-size={W},{H}", "about:blank"])
    try:
        async with aiohttp.ClientSession() as s:
            for _ in range(50):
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
                await c.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=DSF, mobile=False)
                await c.call("Page.navigate", url="http://localhost:8501/")
                await asyncio.sleep(6)
                if spec.get("scenario"):
                    pos = await c.js("""(() => { const e = document.querySelector('[role=combobox]'); e.scrollIntoView({block:'center'});
                        const r = e.getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2]; })()""")
                    await c.click_xy(*pos)
                    await asyncio.sleep(0.8)
                    await c.click_text(spec["scenario"], role="option")
                    await asyncio.sleep(0.8)
                    await c.click_text("載入情境")
                    await asyncio.sleep(3)
                for st in spec["steps"]:
                    op = st["op"]
                    if op == "wait":
                        await asyncio.sleep(st["s"])
                    elif op == "click_text":
                        await c.click_text(st["text"], st.get("role"))
                        await asyncio.sleep(st.get("after", 2.5))
                    elif op == "dump":
                        txt = await c.js("document.querySelector('main') ? document.querySelector('main').innerText : document.body.innerText")
                        with open(os.path.join(outdir, st.get("name", "dump") + ".txt"), "w", encoding="utf-8") as f:
                            f.write(txt)
                    elif op == "shot":
                        if st.get("scroll_text"):
                            ok = await c.js(f"""(() => {{
                              const t = {json.dumps(st['scroll_text'])};
                              const w = document.createTreeWalker(document.querySelector('main') || document.body, NodeFilter.SHOW_TEXT);
                              let n, hit = null; let k = {int(st.get('nth', 0))};
                              while ((n = w.nextNode())) {{ if (n.textContent.includes(t)) {{ if (k-- === 0) {{ hit = n.parentElement; break; }} }} }}
                              if (!hit) return false; hit.scrollIntoView({{block: 'start'}});
                              const sc = [...document.querySelectorAll('*')].find(e => e.scrollTop > 0) ;
                              window.scrollBy(0, {int(st.get('offset', -20))}); if (sc) sc.scrollTop += {int(st.get('offset', -20))};
                              return true; }})()""")
                            if not ok:
                                raise RuntimeError("scroll text not found: " + st["scroll_text"])
                            await asyncio.sleep(1.0)
                        r = await c.call("Page.captureScreenshot", format="png")
                        with open(os.path.join(outdir, st["name"] + ".png"), "wb") as f:
                            f.write(base64.b64decode(r["data"]))
                rd.cancel()
    finally:
        proc.terminate()
        time.sleep(1)


if __name__ == "__main__":
    out, specf = sys.argv[1], sys.argv[2]
    with open(specf, encoding="utf-8") as f:
        spec = json.load(f)
    asyncio.run(main(out, spec))
    print("done")
