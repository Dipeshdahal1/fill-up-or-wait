"""Record assets/demo.gif from the online demo, with its simulated prices.

Needs `pip install playwright pillow` and `playwright install chromium`. Run from
the project folder after `python -m src.sample`:  python assets/make_gif.py
"""
import functools
import io
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    handler = functools.partial(SimpleHTTPRequestHandler, directory=ROOT)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    frames, times = [], []

    with sync_playwright() as p:
        page = p.chromium.launch().new_page(viewport={"width": 390, "height": 844})

        def shoot(milliseconds):
            image = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
            frames.append(image.quantize(128, dither=Image.Dither.NONE))
            times.append(milliseconds)

        page.route("**/assets/app.json", lambda route: route.fulfill(status=404))
        page.goto(f"http://127.0.0.1:{server.server_port}")
        page.wait_for_function("data && document.fonts.status === 'loaded'")
        page.wait_for_timeout(1200)
        page.evaluate("document.getElementById('track').style.transition = 'none'")
        for i in range(1, 16):  # the dial sweeping up
            page.evaluate("t => drawDial(data.week[0].chance * (1 - (1 - t) ** 3),"
                          " risky(data.week[0].chance) ? 'risk' : 'calm')", i / 15)
            shoot(60)
        times[-1] = 2200
        page.evaluate("openTab(1)")
        shoot(1200)
        page.click("#cells .average")
        shoot(1500)
        page.click("[data-guess=true]")
        shoot(1500)
        page.evaluate("openTab(2)")
        for _ in range(30):  # the drop riding the price line
            page.wait_for_timeout(60)
            shoot(150)
    server.shutdown()
    frames[0].save(ROOT / "assets" / "demo.gif", save_all=True, append_images=frames[1:],
                   duration=times, loop=0)


if __name__ == "__main__":
    main()
