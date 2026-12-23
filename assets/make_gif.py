"""Record assets/demo.gif from the real page, one frame at a time.

Needs `pip install playwright`, Google Chrome and ffmpeg. Run from the project
folder after `python -m src.charts`:  python assets/make_gif.py
"""
import functools
import subprocess
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FPS, SECONDS = 15, 6.4
WIDTH = 900  # page width in the recording, shrunk to 720 in the GIF

# The page plays everything at once. For the GIF the chart goes first, then the answer.
SETUP = """() => {
  const all = document.getAnimations();
  all.forEach(a => a.pause());
  const isPen = a => a.effect.target.classList.contains('pen');
  window.pens = all.filter(isPen);
  window.chart = all.filter(a => !isPen(a));
  window.late = [...document.querySelectorAll('#asof, #reason')];
}"""
STEP = """t => {
  chart.forEach(a => a.currentTime = t * 1000 * 0.9);
  pens.forEach(a => a.currentTime = Math.max(0, t - 2.5) * 1000);
  late.forEach(e => e.style.opacity = Math.min(1, Math.max(0, (t - 3.4) / 0.3)));
}"""


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=ROOT))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": WIDTH, "height": 900})
        page.goto(f"http://127.0.0.1:{server.server_port}/index.html")
        page.wait_for_selector("#history .jump", state="attached")
        page.wait_for_selector(".pen", state="attached")
        page.evaluate(SETUP)
        box = page.locator("figure").bounding_box()
        clip = {"x": 0, "y": 0, "width": WIDTH, "height": round(box["y"] + box["height"] + 20)}
        for i in range(int(FPS * SECONDS)):
            page.evaluate(STEP, i / FPS)
            page.screenshot(path=f"{folder}/{i:03}.png", clip=clip)
        browser.close()
        colours = "scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i",
                        f"{folder}/%03d.png", "-vf", colours, str(ROOT / "assets/demo.gif")], check=True)
    size = (ROOT / "assets/demo.gif").stat().st_size / 1e6
    print(f"wrote assets/demo.gif ({size:.1f} MB)")


if __name__ == "__main__":
    main()
