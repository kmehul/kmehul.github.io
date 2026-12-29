"""Write the README cards of one or more designs. Needs fontTools and brotli, and fonts.py run once.
usage: python make.py out linear editorial vercel"""
import sys, time
from xml.dom.minidom import parseString
from pathlib import Path
from kit import BA, font_css
out, names = Path(sys.argv[1]), sys.argv[2:]
for d in names:
    t0 = time.time()
    mod = __import__(d)
    S = getattr(mod, d.capitalize())
    cards = {}
    for theme in ("light", "dark"):
        for mob in (False, True):
            for k, s in S(theme, mob).all().items():
                cards[f"{'m/' if mob else ''}{k}-{theme}.svg"] = s
        for slug, (label, primary) in BA.BUTTONS.items():
            cards[f"btn-{slug}-{theme}.svg"] = S.button(theme, label, primary)
    (out / d / "m").mkdir(parents=True, exist_ok=True)
    fonts = font_css(cards.values())
    (out / d / "fonts.css").write_text(fonts)
    for f, s in cards.items():
        parseString(s)  # an <img> draws nothing at all if the file is not valid XML
        (out / d / f).write_text(s)
    raw = sum(len(s) for s in cards.values())
    print(d, len(cards), "files", raw // 1024, "KB, fonts", len(fonts) // 1024, "KB", round(time.time() - t0, 1), "s")
