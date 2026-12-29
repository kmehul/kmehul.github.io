"""Put the three designs, website and README, into one file to click through. Needs Pillow. In this folder, after ../make.py:
python frames.py pages && node look.js pages shots 960 720 readme && node look.js pages shots 1280 860 site && python make.py preview.html"""
import base64
import io
import json
import sys
from pathlib import Path

from PIL import Image

import frames as F

ABOUT = {
    "linear": "Your work as an app window, charts in indigo and orange, table diagrams on a dotted canvas.",
    "editorial": "A printed page: serif type, ruled tables, an engraved map, and the day's rides drawn as a clock.",
    "vercel": "Black, white and one blue on a ruled grid. Rides, minutes and months are counted in squares."}
KINDS = [("site", "light", "Website, light"), ("site", "dark", "Website, dark"), ("readme", "light", "GitHub README, light"), ("readme", "dark", "GitHub README, dark")]


def shot(name):
    im = Image.open(F.HERE / "shots" / f"{name}.png").convert("RGB")
    im = im.resize((800, 600), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=82, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


grid = ['<h1>Three designs, each as a website and a GitHub README</h1>', '<p class="lead">Open any picture to use the page. Your live site and GitHub profile have not changed.</p>']
for d, name in F.DESIGNS.items():
    cells = "".join(f'<button class="shot" type="button" data-v="{d}-{p}-{t}"><img src="{shot(f"{d}-{p}-{t}")}" width="800" height="600" alt="{name}, {label}"><span>{label}</span></button>' for p, t, label in KINDS)
    grid.append(f'<section><h2>{name}</h2><p>{ABOUT[d]}</p><div class="row">{cells}</div></section>')
data = {"fonts": {}, "site": {}, "readme": {}, "cards": {}, "cardFonts": {}}
for d in F.DESIGNS:
    data["fonts"][d], data["site"][d], data["readme"][d] = F.font_css(d), F.website(d), F.readme(d)
    data["cards"][d], data["cardFonts"][d] = F.cards(d)
page = (F.HERE / "app.html").read_text().replace("{{GRID}}", "\n".join(grid)).replace("{{DATA}}", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"))
Path(sys.argv[1]).write_text(page)
print(sys.argv[1], len(page.encode()) // 1024, "KB")
