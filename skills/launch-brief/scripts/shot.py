"""Usage (from work folder): python3 <skill>/scripts/shot.py out/<slug>.html [width] [light|dark]"""
import sys, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image

src = pathlib.Path(sys.argv[1]).resolve()
width = int(sys.argv[2]) if len(sys.argv) > 2 else 1440
scheme = sys.argv[3] if len(sys.argv) > 3 else "light"
dst = pathlib.Path.cwd() / "out" / "shots"
dst.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    chrome = pathlib.Path("/usr/bin/google-chrome")
    b = p.chromium.launch(executable_path=str(chrome)) if chrome.exists() else p.chromium.launch()
    pg = b.new_page(viewport={"width": width, "height": 900}, color_scheme=scheme)
    errs = []
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(src.as_uri())
    pg.wait_for_timeout(600)
    full = dst / f"full_{width}_{scheme}.png"
    pg.screenshot(path=str(full), full_page=True)
    b.close()
im = Image.open(full)
n = 0
for y in range(0, im.height, 1800):
    im.crop((0, y, im.width, min(y + 1800, im.height))).convert("RGB").save(dst / f"p{width}_{scheme}_{n}.jpg", quality=80)
    n += 1
print(im.size, n, "parts", "errors:", errs)
