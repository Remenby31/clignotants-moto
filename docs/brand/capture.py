"""Capture les bannières du kit de marque depuis banniere.html.

Usage (racine du dépôt) : uv run --with playwright python docs/brand/capture.py
Sorties : docs/brand/banniere-readme.png (1600×560), docs/brand/social-preview.png (1280×640, à charger dans Settings › Social preview).
Variable CHROME : chemin d'un Chromium déjà installé (sinon celui de Playwright).
"""
import asyncio, functools, http.server, os, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


async def main():
    port = serve()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {}
        b = await p.chromium.launch(**kw)
        for t, w, h, out in (("readme", 1600, 560, "banniere-readme.png"), ("social", 1280, 640, "social-preview.png")):
            pg = await b.new_page(viewport={"width": w, "height": h})
            await pg.goto(f"http://127.0.0.1:{port}/docs/brand/banniere.html?type={t}")
            await pg.wait_for_function("window.__ready===true", polling=200)
            await pg.screenshot(path=str(HERE / out))
            print(out)
        await b.close()


asyncio.run(main())
