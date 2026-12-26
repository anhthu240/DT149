"""Record a short demo of the running dashboard (real app, XML source) as an animated GIF.

Start the app first, in another terminal:
    $env:DT149_DATA_SOURCE = "xml"; python -m streamlit run src/app.py --server.port 8510 --server.headless true
Then:
    python presentation/final/record_demo.py      # writes presentation/DT149_demo.gif

Drives a headless Microsoft Edge through the Chrome DevTools Protocol (local only, localhost:8510),
clicks the sidebar like a viewer would, and saves a frame after every step. Nothing is typed into the app.
"""

from __future__ import annotations

import asyncio
import base64
import io
import json
import shutil
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

import websockets
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
APP = "http://localhost:8510"
OUT = ROOT / "presentation" / "DT149_demo.gif"
FRAMES_DIR = ROOT / "presentation" / "final" / "demo_frames"
W, H = 1600, 900

# (radio label to click, seconds to wait after click, seconds this frame is shown in the GIF)
STEPS = [
    ("A – Cơ bản (thông tin kỹ thuật)", 4, 3.0),
    ("B – KPI, rủi ro và ngưỡng chấp nhận", 4, 3.0),
    ("C – KPI, khuyến nghị, giải thích và truy vết", 4, 3.0),
]


async def main() -> None:
    port = 9333
    prof = tempfile.mkdtemp(prefix="dt149_edge_")
    edge = subprocess.Popen([EDGE, "--headless=new", f"--remote-debugging-port={port}", f"--user-data-dir={prof}",
                             f"--window-size={W},{H}", "--no-first-run", "about:blank"])
    try:
        for _ in range(50):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json"))
                ws_url = next(t["webSocketDebuggerUrl"] for t in tabs if t["type"] == "page")
                break
            except Exception:
                time.sleep(0.2)
        async with websockets.connect(ws_url, max_size=2**26) as ws:
            n = 0

            async def cdp(method, **params):
                nonlocal n
                n += 1
                await ws.send(json.dumps({"id": n, "method": method, "params": params}))
                while True:
                    msg = json.loads(await ws.recv())
                    if msg.get("id") == n:
                        return msg.get("result", {})

            await cdp("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=False)
            await cdp("Page.navigate", url=APP)
            await asyncio.sleep(8)
            frames, durations = [], []

            async def shot(label):
                r = await cdp("Page.captureScreenshot", format="png")
                img = Image.open(io.BytesIO(base64.b64decode(r["data"]))).convert("RGB")
                FRAMES_DIR.mkdir(parents=True, exist_ok=True)
                img.save(FRAMES_DIR / f"{len(frames) + 1:02d}_{label}.png")
                frames.append(img)

            async def click_label(text):
                js = ("(() => { const t = %s; const el = [...document.querySelectorAll('label, p, span')]"
                      ".find(e => e.textContent.trim() === t); if (!el) return false; el.click(); return true; })()") % json.dumps(text)
                return (await cdp("Runtime.evaluate", expression=js, returnByValue=True))["result"].get("value")

            async def wait_idle(min_wait):
                await asyncio.sleep(min_wait)
                js = "!!document.querySelector('[data-testid=stStatusWidget]') && document.querySelector('[data-testid=stStatusWidget]').innerText.includes('Stop')"
                for _ in range(120):
                    if not (await cdp("Runtime.evaluate", expression=js, returnByValue=True))["result"].get("value"):
                        break
                    await asyncio.sleep(0.5)
                await asyncio.sleep(1.5)

            await wait_idle(2)
            for label, wait, show in STEPS:
                if label and not await click_label(label):
                    raise SystemExit(f"không tìm thấy nhãn: {label}")
                await wait_idle(wait)
                await shot((label or "mo_dau").split(" ")[0])
                durations.append(int(show * 1000))
                # walk through the pages of this level
                pages = json.loads((await cdp("Runtime.evaluate", returnByValue=True, expression=(
                    "JSON.stringify([...document.querySelectorAll('[data-testid=stSidebar] [role=radiogroup]')][1]"
                    "?.querySelectorAll('label') ? [...[...document.querySelectorAll('[data-testid=stSidebar] [role=radiogroup]')][1]"
                    ".querySelectorAll('label')].map(l => l.textContent.trim()) : [])")))["result"]["value"])
                for p in pages[1:]:
                    if p.startswith("Kiểm tra") or p.startswith("Danh mục"):
                        continue
                    await click_label(p)
                    await wait_idle(2)
                    await shot(p.split(" ")[0])
                    durations.append(2500)
            frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True)
            print(f"{len(frames)} khung hình → {OUT}")
    finally:
        edge.terminate()
        edge.wait(timeout=10)
        time.sleep(1)
        shutil.rmtree(prof, ignore_errors=True)


if __name__ == "__main__":
    asyncio.run(main())
