"""Shared parts for the README card sets: real font metrics, text, the site's own drawings and colours.

Card wording is read from the profile repo's scripts/build_assets.py, so it is the same text as today.
Colours and drawing styles are read from the site design's CSS, so a card and its page always match.
"""
import base64
import io
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True  # the two folders imported below stay as they are
from functools import lru_cache
from html import escape, unescape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = Path(__file__).resolve().parent
SITE = HERE.parent.parent
FONTS = HERE / "fonts"  # filled by fonts.py
PROFILE = Path(os.environ.get("PROFILE", SITE.parent / "kmehul-profile"))  # a checkout of kmehul/kmehul
sys.path[:0] = [str(SITE / "tools"), str(PROFILE / "scripts")]
import build as site  # noqa: E402  (ride counts)
import build_assets as BA  # noqa: E402  (card wording)
import visuals as V  # noqa: E402  (drawings)

DESK, MOB = 840, 360

# ---------------------------------------------------------------- wording, unchanged
BA.content_card = lambda t, mobile, spec, label, defs="": (spec, label)
_t = BA.THEMES["light"]
SPEC = {"experience": BA.experience(_t, False), "citibike": BA.citibike(_t, False), "tracker": BA.tracker(_t, False),
        "imdb": (BA.PROJECTS["imdb"], BA.PROJECTS["imdb"]["label"]), "food": (BA.PROJECTS["food"], BA.PROJECTS["food"]["label"])}
HELLO, NAME, ROLE, TAGLINE = "Hello, I'm", "Kumar Mehul", "Data Analyst", "I turn messy data into decisions people trust."
SKILLS = ["SQL", "Python", "Tableau", "Power BI"]
QUERY = [[("SELECT", 1), (" *", 0)], [("FROM", 1), (" analysts", 0)], [("WHERE", 1), (" github = ", 0), ("'kmehul'", 2), (";", 0)]]
TOOLS = [(head, [name for name, _ in items]) for head, items in BA.TOOLS]

# ---------------------------------------------------------------- fonts
FACES = {"in": ("inter", "IN", "normal", "Inter,-apple-system,'Segoe UI',sans-serif"), "gs": ("geist", "GS", "normal", "Geist,-apple-system,'Segoe UI',sans-serif"),
         "gm": ("geistmono", "GM", "normal", "ui-monospace,Menlo,Consolas,monospace"), "lf": ("franklin", "LF", "normal", "'Libre Franklin',Arial,sans-serif"),
         "nr": ("newsreader", "NR", "normal", "Newsreader,Georgia,serif"), "ni": ("newsreader-i", "NR", "italic", "Newsreader,Georgia,serif")}
_CACHE = Path(__file__).with_name(".advances.json")
_adv = json.loads(_CACHE.read_text()) if _CACHE.exists() else {}


@lru_cache(maxsize=None)
def advances(face, wght, opsz):
    key = f"{face}|{wght}|{opsz}"
    if key not in _adv:
        f = TTFont(FONTS / f"{FACES[face][0]}.woff2")
        axes = {a.axisTag: (a.minValue, a.maxValue) for a in f["fvar"].axes}
        loc = {k: min(max(v, axes[k][0]), axes[k][1]) for k, v in (("wght", wght), ("opsz", opsz)) if k in axes}
        f = instancer.instantiateVariableFont(f, loc)
        cmap, hmtx, upm = f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm
        _adv[key] = {str(c): round(hmtx[g][0] * 1000 / upm, 2) for c, g in cmap.items() if c < 0x2300}
        _CACHE.write_text(json.dumps(_adv))
    return {int(k): v for k, v in _adv[key].items()}


def width(s, size, face, wght=400, track=0.0):
    a = advances(face, wght, round(size) if face != "gs" else 0)
    return sum(a.get(ord(c), a.get(32, 300)) for c in s) * size / 1000 + track * len(s)


def wrap(s, size, maxw, face, wght=400, track=0.0):
    words, i = [w for w in s.split(" ") if w], 0
    while i < len(words) - 1:  # a one-letter word travels with the word after it
        if len(words[i]) == 1 and words[i].isalpha():
            words[i:i + 2] = [words[i] + " " + words[i + 1]]
        i += 1
    lines, cur = [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if cur and width(trial, size, face, wght, track) * 1.01 > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    if len(lines) > 1 and " " not in lines[-1] and lines[-2].count(" ") >= 2:  # no lone last word
        head, moved = lines[-2].rsplit(" ", 1)
        if width(f"{moved} {lines[-1]}", size, face, wght, track) <= maxw:
            lines[-2:] = [head, f"{moved} {lines[-1]}"]
    return lines


# ---------------------------------------------------------------- svg pieces
def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def at(cls, delay):
    return f' class="{cls}" style="animation-delay:{delay:.2f}s"'


def text(x, y, s, size, fill, face, wght=400, anchor="", track=0.0, delay=0.2, cls="a", extra=""):
    return (f'<text x="{n(x)}" y="{n(y)}" font-size="{size}" fill="{fill}"' + (f' font-weight="{wght}"' if wght != 400 else "")
            + (f' text-anchor="{anchor}"' if anchor else "") + (f' letter-spacing="{track:.2f}"' if track else "")
            + f'{at(f"{face} {cls}", delay)}{extra}>{escape(s)}</text>')


def para(x, y, s, size, fill, face, maxw, lh, wght=400, delay=0.2, track=0.0, anchor=""):
    lines = wrap(s, size, maxw, face, wght, track)
    return "".join(text(x, y + i * lh, l, size, fill, face, wght, anchor, track, delay + i * .04) for i, l in enumerate(lines)), y + (len(lines) - 1) * lh


def rect(x, y, w, h, fill="none", stroke="", rx=0, extra=""):
    return (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{fill}"' + (f' rx="{n(rx)}"' if rx else "") + (f' stroke="{stroke}"' if stroke else "") + f'{extra}/>')


def line(x1, y1, x2, y2, stroke, w=1, extra=""):
    return f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{stroke}" stroke-width="{w}"{extra}/>'


def move(x, y, body):
    return f'<g transform="translate({n(x)} {n(y)})">{body}</g>'


def lgrad(gid, stops, x2=1, y2=0):
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</linearGradient>"


MOTION = """
.a{animation:up .7s cubic-bezier(.2,.8,.2,1) both}
.f{animation:fade .35s ease both}
.gx{transform-box:fill-box;transform-origin:0 50%;animation:gx 1.1s cubic-bezier(.2,.8,.2,1) both}
.d{animation:draw 1.4s ease both}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 1.8s ease-out infinite}
@keyframes up{from{opacity:0;transform:translateY(10px)}}
@keyframes fade{from{opacity:0}}
@keyframes gx{from{transform:scaleX(0)}}
@keyframes draw{from{stroke-dashoffset:var(--l)}}
@keyframes pulse{from{transform:scale(1);opacity:.55}to{transform:scale(3.2);opacity:0}}
@keyframes blink{0%{opacity:1}50%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def svg(w, h, body, label, defs="", css=""):
    fam = "".join(f".{k}{{font-family:{v[1]},{v[3]};font-style:{v[2]}}}" for k, v in FACES.items() if f"{k} " in body or f'{k}"' in body or f".{k}" in css)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h:.0f}" viewBox="0 0 {w} {h:.0f}" role="img" aria-label="{escape(label)}">'
            f'<title>{escape(label)}</title><defs><style>/*FONTS*/{MOTION}{fam}{css}</style>{defs}</defs>{body}</svg>\n')


def typed(query, x, y, lh, size, face, colors, cover, W, edge=2, clock=0.5, per=0.05):
    """The query types itself: a cover slides right one character at a time, then rests off the card."""
    out, cw = [], width("m", size, face)
    for i, parts in enumerate(query):
        s = "".join(p for p, _ in parts)
        full, dur = width(s, size, face, 500) + 8, len(s) * per
        spans = "".join(f'<tspan fill="{colors[c]}"{" font-weight=\"600\"" if c == 1 else ""}>{escape(p)}</tspan>' for p, c in parts)
        yy = y + i * lh
        out.append(f'<text x="{n(x)}" y="{n(yy)}" font-size="{size}" class="{face}" xml:space="preserve">{spans}</text>'
                   f'<style>@keyframes t{i}{{from{{transform:translateX(0);animation-timing-function:steps({len(s)},end)}}99%{{transform:translateX({full:.1f}px);animation-timing-function:step-end}}to{{transform:translateX({W}px)}}}}</style>'
                   f'<g transform="translate({W} 0)" style="animation:t{i} {dur:.2f}s linear {clock:.2f}s both">{rect(x - 1, yy - size - 2, full, size + 9, cover)}</g>')
        clock += dur + .15
    clip = rect(x - 2, y - size - 4, W - edge - x + 2, lh * len(query) + 12)  # the cover never reaches the card's edge
    return f'<clipPath id="typed">{clip}</clipPath><g clip-path="url(#typed)">{"".join(out)}</g>', clock


# ---------------------------------------------------------------- colours and drawing styles from the site's CSS
def _tokens(design, theme):
    css = (SITE / "css" / f"{design}.css").read_text()
    native = "dark" if design == "linear" else "light"
    grab = lambda sel: dict(re.findall(r"(--[\w-]+):\s*([^;]+);", re.search(re.escape(sel) + r"\s*\{(.*?)\n\}", css, re.S).group(1)))
    t = grab(":root")
    if theme != native:
        t.update(grab(f':root[data-theme="{theme}"]'))
    return css, t


def _hex(c):
    c = c.lstrip("#")
    c = "".join(x * 2 for x in c) if len(c) == 3 else c
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def mix(a, b, p):
    """p percent of a over b, both hex."""
    return "#" + "".join(f"{round(x * p / 100 + y * (100 - p) / 100):02x}" for x, y in zip(_hex(a), _hex(b)))


def tokens(design, theme):
    """The design's colours as plain hex; see-through ones are flattened onto the card colour."""
    _, t = _tokens(design, theme)
    base = {"linear": t.get("--surface"), "editorial": t["--bg"], "vercel": t["--bg"]}[design]
    out = {}
    for k, v in t.items():
        m = re.fullmatch(r"rgba\((\d+), (\d+), (\d+), ([\d.]+)\)", v.strip())
        if m:
            r, g, b, a = m.groups()
            v = mix("#%02x%02x%02x" % (int(r), int(g), int(b)), base, float(a) * 100)
        if re.fullmatch(r"#[0-9a-fA-F]{3,6}", v.strip()):
            out[k[2:]] = v.strip()
    return out


def rules(design, theme, *prefixes):
    """The site's CSS rules for a drawing (".model", ".rose"), with every colour written out."""
    css, _ = _tokens(design, theme)
    shared = (SITE / "css" / "visuals.css").read_text()
    t = tokens(design, theme)
    out = []
    for src in (shared, css):
        src = re.sub(r"/\*.*?\*/", "", src, flags=re.S).split("@media")[0]
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", src):
            sel = sel.strip()
            if any(p in sel for p in prefixes) and "figcaption" not in sel and (".key" not in sel or ".col.key" in sel):
                out.append(f"{sel}{{{body.strip()}}}")
    s = "".join(out)
    face = {"--font-sans": {"linear": "IN", "editorial": "LF", "vercel": "GS"}[design], "--font-mono": "GM", "--font-display": "NR"}
    s = re.sub(r"var\((--[\w-]+)\)", lambda m: face.get(m.group(1)) or t[m.group(1)[2:]], s)
    return re.sub(r"color-mix\(in srgb, (#\w+) (\d+)%, (#\w+)\)", lambda m: mix(m.group(1), m.group(3), int(m.group(2))), s)


def drawing(markup, x, y, w, cls=""):
    """Place one of the site's own SVG drawings on a card at the given width."""
    vb, body = re.search(r'<svg[^>]*viewBox="([^"]+)"[^>]*>(.*?)</svg>', markup, re.S).groups()
    x0, y0, vw, vh = map(float, vb.split())
    h = w * vh / vw
    return f'<svg x="{n(x)}" y="{n(y)}" width="{n(float(w))}" height="{n(h)}" viewBox="{vb}" class="{cls}">{body}</svg>', h


# ---------------------------------------------------------------- the station map, cropped around the stations
MAP_BOX = (330, 46, 1268, 1044)  # left, top, right and bottom that the crop must keep, in map units
MAP_NAMES = [("Oakland Ave", "end", 833, 285), ("McGinley Square", "end", 629, 503), ("River St & Newark St", "middle", 1104, 428), ("City Hall", "middle", 943, 722)]


def city_map(design, t, w, h, face, wght, halo=False):
    M = V.MAP
    left, top, right, bottom = MAP_BOX  # every station and name inside, and never past the edge of the map itself
    vw = max(right - left, (bottom - top) * w / h)
    vh = vw * h / w
    if vh > M["h"] - 6:
        vh = M["h"] - 6
        vw = vh * w / h
    x0, y0 = left + (right - left - vw) / 2, min(max(3, top + (bottom - top - vh) / 2), M["h"] - 3 - vh)
    out = []
    if design == "vercel":
        out.append(f'<path d="{M["dots"]}" fill="none" stroke="{t["map-dot"]}" stroke-width="5" stroke-linecap="round" stroke-dasharray="0 15"/>')
    else:
        out.append(rect(0, -80, M["w"], 1240, t["map-water"]))
        if design == "editorial":
            out += [f'<path d="{d}" fill="none" stroke="{t["map-line"]}" stroke-width="2" opacity="{o}"/>' for d, o in zip(M["waterlines"][:5], (.6, .46, .34, .24, .16))]
        out.append(f'<path d="{M["land"]}" fill="{t["map-land"]}" stroke="{t["map-shore"]}" stroke-width="{3 if design == "editorial" else 2.4}"/>')
    ring = t["map-halo"]
    st = sorted((s for s in M["stations"]), key=lambda s: -abs(s["f"] or 0))
    for s in st:
        if s["f"] is None:
            out.append(f'<circle cx="{s["x"]}" cy="{s["y"]}" r="7" fill="none" stroke="{t["c-axis"]}" stroke-width="2.6"/>')
    for i, s in enumerate(s for s in st if s["f"] is not None):
        col = t["c-drain"] if s["f"] > 0 else t["c-surplus"]
        r = max(8.5, 13.4 * math.sqrt(abs(s["f"])))
        d = f'animation-delay:{.5 + min(i, 24) * .03:.2f}s'
        if halo and abs(s["f"]) >= 1:
            out.append(f'<circle cx="{s["x"]}" cy="{s["y"]}" r="{r * 1.9:.1f}" fill="{col}" opacity=".17"/>')
        out.append(f'<circle cx="{s["x"]}" cy="{s["y"]}" r="{r:.1f}" fill="{col}"' + (' fill-opacity=".86"' if design == "editorial" else "") + f' stroke="{ring}" stroke-width="3.4" class="f" style="{d}"/>')
    for name, a, x, y in MAP_NAMES:
        for paint in (f'fill="{ring}" stroke="{ring}" stroke-width="9" stroke-linejoin="round"', f'fill="{t["c-ink"]}"'):  # the outline, then the letters (see visuals.outlined)
            out.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="30" font-weight="{wght}" {paint} class="{face} f" style="animation-delay:1.1s">{escape(name)}</text>')
    return f'<svg x="0" y="0" width="{n(float(w))}" height="{n(float(h))}" viewBox="{x0:.0f} {y0:.0f} {vw:.0f} {vh:.0f}">{"".join(out)}</svg>'


# ---------------------------------------------------------------- fonts for a finished set
def font_css(svgs):
    """One @font-face block per face, holding only the characters the given cards use."""
    joined = "".join(svgs)
    chars = "".join(sorted(set(unescape("".join(re.findall(r">([^<>]+)<", joined))) + " ")))
    out = []
    for cls, (file, fam, style, _) in FACES.items():
        if not re.search(rf'class="(?:[\w ]* )?{cls}[ "]', joined) and f"font-family: {fam}" not in joined:
            continue
        f = TTFont(FONTS / f"{file}.woff2")
        if "wght" in {a.axisTag for a in f["fvar"].axes}:
            if file in ("inter", "geist", "franklin"):
                f = instancer.instantiateVariableFont(f, {"wght": (400, 700)})
                f.flavor, buf = None, io.BytesIO()
                f.save(buf)
                f = TTFont(io.BytesIO(buf.getvalue()))
        o = subset.Options()
        o.flavor, o.layout_features = "woff2", ["kern", "liga", "calt", "tnum", "lnum", "locl", "ccmp", "mark"]
        sub = subset.Subsetter(o)
        sub.populate(text=chars)
        sub.subset(f)
        f.flavor = "woff2"
        buf = io.BytesIO()
        f.save(buf)
        out.append(f'@font-face{{font-family:{fam};font-style:{style};font-weight:100 900;src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format("woff2")}}')
    return "".join(out)
