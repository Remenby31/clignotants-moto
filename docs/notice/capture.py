"""Capture les images de la notice depuis rendu.html (vraies pièces 3D) puis les recadre.

Usage (depuis la racine du dépôt) :
    uv run --with playwright python docs/notice/capture.py            # tout
    uv run --with playwright python docs/notice/capture.py tige fini  # quelques étapes
Variable CHROME : chemin d'un Chromium déjà installé (sinon celui de Playwright). ImageMagick (magick) recadre les images.
"""
import asyncio, functools, http.server, os, subprocess, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "img"
PIECES = ["p_body", "p_cover", "p_lens", "p_comb", "p_stem", "p_washer", "p_nut", "p_plate", "p_pcb", "p_pcbdos", "p_pads", "p_wires"]
ETAPES = ["fils", "test_pos", "test_amb", "polir", "sec", "tige", "lentille", "passer", "peigne", "pate", "carte", "ouvert",
          "pads", "colle", "ferme", "fini", "fini_amb", "eteint", "moto", "fini:arriere", "test_pos:arriere", "p_lens:arriere", "p_comb:arriere"]


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    h = functools.partial(Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


async def main(names):
    port = serve()
    OUT.mkdir(exist_ok=True)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {}
        b = await p.chromium.launch(args=["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"], **kw)
        for e in names:
            name, _, var = e.partition(":")
            piece = name.startswith("p_")
            pg = await b.new_page(viewport={"width": 700, "height": 520} if piece else {"width": 1500, "height": 860})
            pg.on("pageerror", lambda x: print("ERREUR", e, x))
            await pg.goto(f"http://127.0.0.1:{port}/docs/notice/rendu.html?etape={name}&variante={var or 'avant'}")
            await pg.wait_for_function("window.__ready===true", timeout=60000, polling=250)
            f = OUT / f"{name}{'-' + var if var else ''}.png"
            await pg.screenshot(path=str(f), omit_background=True)
            subprocess.run(["magick", str(f), "-trim", "+repage", "-bordercolor", "none", "-border", "24", "-resize", "1500x>", str(f)], check=True)
            print(f.name)
        await b.close()


asyncio.run(main(sys.argv[1:] or PIECES + ETAPES))
