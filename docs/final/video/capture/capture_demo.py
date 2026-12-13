"""Drive headless Chrome over CDP to capture 1920x1080 frames of the local Streamlit demo entry.

The page is the MVP+ Wide layout (SPEC-APP v1.1 §14): the header row and the brand strip, then
Mission Input on the left and the Trip Result zone (two tabs) on the right. One frame is one
viewport of the page, scrolled to a text.

Start the demo entry first, from the repository root so that it reads the root `.streamlit/config.toml`:
`PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py` (port 8501). It shows synthetic
data only and calls no API. The formal entry `app/main.py` is never opened. Needs Chrome, aiohttp and
Pillow (installed for `py -3`).

usage: py -3 docs/final/video/capture/capture_demo.py <outdir> <spec.json>
Writes PNG files (pixels only, no metadata chunk), the text dumps and capture-<spec>.json (scenario,
viewport, scale, commit; no local path) into <outdir>. The frames used in the video are copied by hand
into ../demo-frames/ (they keep their names: feasible.json -> d1, d2, d3; infeasible.json -> d4, d5, d6).

spec: {"steps": [ {"op": ..., ...}, ... ]}
ops: scenario {"label"}; button {"text"}; tab {"text"}; top;
     scroll {"text", "zone"?, "nth"?, "offset"?} or scroll {"selector", "offset"?};
     shot {"name"}; dump {"name"}; wait {"s"}
"""
import asyncio, base64, json, os, subprocess, sys, time
import aiohttp

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9333
URL = os.environ.get("DEMO_URL", "http://localhost:8501/")
# 1280 x 720 CSS pixels at scale 1.5 gives exactly 1920 x 1080; the Wide layout keeps its two zones
# side by side at this width (its breakpoint is far below), and the text is larger than at 1366.
W, H, DSF = 1280, 720, 1.5

# A visible element whose text contains t, optionally inside one zone (the column of the trip
# description or the column of the tabs); exact matches first.
FIND_JS = """((t, zone, nth) => {
  const col = e => e && e.closest('[data-testid=stColumn]');
  let root = document.querySelector('[data-testid=stMainBlockContainer]') || document.body;
  if (zone === 'mission') root = col(document.querySelector('textarea')) || root;
  if (zone === 'result') root = col(document.querySelector('[role=tablist]')) || root;
  for (const exact of [true, false]) {
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n, k = nth || 0;
    while ((n = w.nextNode())) { const s = n.textContent.trim();
      if (!s || (exact ? s !== t : !s.includes(t))) continue;
      const p = n.parentElement; const b = p.getBoundingClientRect(); if (b.height === 0) continue;
      if (k-- === 0) return p; } }
  return null; })"""

# The element that scrolls the page (Streamlit scrolls its main section, not the window).
SCROLLER_JS = """(() => { const m = document.querySelector('[data-testid=stMain]');
  if (m && m.scrollHeight > m.clientHeight + 2) return m;
  return document.scrollingElement || document.documentElement; })()"""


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

    async def click_el(self, sel_js, what):
        """Scroll the element into view, then click its centre."""
        r = await self.js(f"""(() => {{ const e = {sel_js}; if (!e) return null; e.scrollIntoView({{block: 'center'}});
            const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }})()""")
        if not r:
            raise RuntimeError("not found: " + what)
        await asyncio.sleep(0.4)
        r = await self.js(f"""(() => {{ const r = ({sel_js}).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }})()""")
        await self.click_xy(*r)

    async def idle(self, extra=0.8):
        for _ in range(150):
            if not await self.js("!!document.querySelector('[data-testid=stStatusWidget]')"):
                break
            await asyncio.sleep(0.2)
        await asyncio.sleep(extra)

    async def scroll_to(self, text, zone=None, nth=0, offset=-20, selector=None):
        find = (f"document.querySelector({json.dumps(selector)})" if selector
                else f"({FIND_JS})({json.dumps(text)}, {json.dumps(zone)}, {int(nth)})")
        ok = await self.js(f"""(() => {{ const e = {find};
            if (!e) return false; const s = {SCROLLER_JS};
            s.scrollTop += e.getBoundingClientRect().top + ({int(offset)}); return true; }})()""")
        if not ok:
            raise RuntimeError("scroll target not found: " + (selector or text))
        await asyncio.sleep(1.0)

    async def top(self):
        await self.js(f"(() => {{ {SCROLLER_JS}.scrollTop = 0; window.scrollTo(0, 0); }})()")
        await asyncio.sleep(1.0)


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
    await c.click_el("[...document.querySelectorAll('button')].find(b => b.innerText.trim() === '載入情境')", "載入情境")
    await c.idle(1.5)


def strip_png(path):
    """Write the PNG again with pixels only (no tEXt, iTXt, zTXt or eXIf chunk)."""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.save(path, optimize=True)


def _git(*args):
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True).stdout.strip()
    except OSError:
        return None


async def main(outdir, specf):
    with open(specf, encoding="utf-8") as f:
        spec = json.load(f)
    os.makedirs(outdir, exist_ok=True)
    # absolute: with a relative --user-data-dir Chrome hands the launch to a running instance (exit 21)
    prof = os.path.abspath(os.path.join(outdir, "_profile"))
    diff = subprocess.run(["git", "diff", "--quiet", "85a5c5a", "HEAD", "--", "src", "app", "tests",
                           "pyproject.toml", ".streamlit"]).returncode
    log = {"spec": os.path.basename(specf), "viewport": [W, H], "device_scale_factor": DSF,
           "url_port": URL.rsplit(":", 1)[-1].strip("/"), "head": _git("rev-parse", "HEAD"),
           "code_equals_85a5c5a_exit": diff, "entry": "app/demo.py (synthetic data, scripted Planner)",
           "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "steps": []}
    proc = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={PORT}", f"--user-data-dir={prof}",
                             "--no-first-run", "--hide-scrollbars", f"--window-size={W},{H}", "about:blank"])
    try:
        async with aiohttp.ClientSession() as s:
            page = None
            for _ in range(200):
                try:
                    async with s.get(f"http://127.0.0.1:{PORT}/json", timeout=aiohttp.ClientTimeout(total=3)) as r:
                        tabs = await r.json()
                    page = next(t for t in tabs if t["type"] == "page")
                    break
                except Exception:
                    await asyncio.sleep(0.3)
            if page is None:
                raise RuntimeError("headless Chrome did not answer on the debugging port")
            async with s.ws_connect(page["webSocketDebuggerUrl"], max_msg_size=0) as ws:
                c = Cdp(ws)
                rd = asyncio.ensure_future(c.reader())
                await c.call("Page.enable")
                await c.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=DSF, mobile=False)
                await c.call("Page.navigate", url=URL)
                for _ in range(100):
                    await asyncio.sleep(0.3)
                    if await c.js("!!document.querySelector('input[role=combobox]')"):
                        break
                await c.idle(2.0)
                for st in spec["steps"]:
                    op = st["op"]
                    log["steps"].append(st)
                    if op == "wait":
                        await asyncio.sleep(st["s"])
                    elif op == "scenario":
                        await pick_scenario(c, st["label"])
                    elif op == "button":
                        await c.click_el(f"[...document.querySelectorAll('button')].find(b => b.innerText.trim() === {json.dumps(st['text'])})", st["text"])
                        await c.idle(st.get("after", 2.0))
                    elif op == "tab":
                        await c.click_el(f"[...document.querySelectorAll('[role=tab]')].find(b => b.innerText.includes({json.dumps(st['text'])}))", st["text"])
                        await c.idle(st.get("after", 1.5))
                    elif op == "top":
                        await c.top()
                    elif op == "scroll":
                        await c.scroll_to(st.get("text"), st.get("zone"), st.get("nth", 0), st.get("offset", -20),
                                          st.get("selector"))
                    elif op == "dump":
                        txt = await c.js("document.querySelector('[data-testid=stMainBlockContainer]').innerText")
                        with open(os.path.join(outdir, st["name"] + ".txt"), "w", encoding="utf-8") as f:
                            f.write(txt)
                    elif op == "shot":
                        r = await c.call("Page.captureScreenshot", format="png")
                        path = os.path.join(outdir, st["name"] + ".png")
                        with open(path, "wb") as f:
                            f.write(base64.b64decode(r["data"]))
                        strip_png(path)
                        vis = await c.js("document.body.innerText.includes('模擬')")
                        st["page_has_simulated_label"] = bool(vis)
                    else:
                        raise RuntimeError("unknown op: " + op)
                rd.cancel()
    finally:
        proc.terminate()
        time.sleep(1)
        log["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        name = os.path.splitext(os.path.basename(specf))[0]
        with open(os.path.join(outdir, f"capture-{name}.json"), "w", encoding="utf-8") as f:
            json.dump(log, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
    print("done")
