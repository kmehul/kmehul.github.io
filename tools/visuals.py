"""Visuals drawn for one design each: hero art, station map, charts and data models.

build.py calls these for the linear, editorial and vercel designs. Colours come from the
design's CSS tokens, so every drawing follows light and dark mode without a second copy.
Map data (tools/citibike_map.json): station coordinates and flows from the project's Tableau
workbook, shoreline traced from the public Terrain Tiles elevation set.
"""
import html
import json
import math
from pathlib import Path

MAP = json.loads((Path(__file__).resolve().parent / "citibike_map.json").read_text())


def esc(s):
    return html.escape(s, quote=True)


def hour(h):
    return "12am" if h == 0 else f"{h}am" if h < 12 else "12pm" if h == 12 else f"{h - 12}pm"


def signed(v):
    return ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):.2f}"


# ---------------------------------------------------------------- station map

# Label positions that clear all 108 stations: name, anchor, x, y. Phones get fewer, larger ones
MAP_LABELS = [("Oakland Ave", "middle", 866, 290), ("McGinley Square", "start", 718, 483), ("River St & Newark St", "middle", 1165, 386),
              ("City Hall", "end", 956, 649), ("Glenwood Ave", "end", 640, 493), ("Newport PATH", "start", 1116, 494)]
MAP_LABELS_PHONE = [("Oakland Ave", "end", 833, 285), ("McGinley Square", "end", 629, 503), ("River St & Newark St", "middle", 1118, 430),
                    ("City Hall", "middle", 943, 726)]
PLACES = [("water", "Hudson River", 1262, 620, -84, ""), ("water", "Newark Bay", 150, 800, 0, "wide"),
          ("land", "Hoboken", 1065, 30, 0, ""), ("land", "Jersey City", 772, 850, 0, ""), ("land", "Manhattan", 1452, 420, 0, "wide")]


def outlined(cls, attrs, inner):
    """Text over a drawing, as two copies: the outline, then the letters. On a single copy WebKit outlines
    letter by letter, so each outline cuts into the letter before it."""
    return f'<text class="{cls} o" {attrs}>{inner}</text><text class="{cls}" {attrs}>{inner}</text>'


def station_map(design, link):
    W, H = MAP["w"], MAP["h"]
    st = sorted(MAP["stations"], key=lambda s: (s["f"] is None, -(s["f"] or 0)))
    side = lambda s: "low" if s["f"] is None else "drain" if s["f"] > 0 else "surplus"
    rad = lambda s: 5 if s["f"] is None else max(6, 10.6 * math.sqrt(abs(s["f"])))
    order = sorted(range(len(st)), key=lambda i: -rad(st[i]) if st[i]["f"] is not None else -99)
    dots = []
    for i in order:
        s, r = st[i], rad(st[i])
        if design == "linear" and s["f"] is not None and abs(s["f"]) >= 1:
            dots.append(f'<circle class="halo {side(s)}" cx="{s["x"]}" cy="{s["y"]}" r="{r * 2.1:.1f}"/>')
        dots.append(f'<circle class="st {side(s)}" data-i="{i}" cx="{s["x"]}" cy="{s["y"]}" r="{r:.1f}" style="--r:{r:.1f}px"/>')
    base = {
        "linear": f'<defs><pattern id="mgrid" width="60" height="60" patternUnits="userSpaceOnUse"><path d="M60 0H0V60"/></pattern></defs><path class="shore" d="{MAP["land"]}"/><rect class="mgrid" width="{W}" height="{H}" fill="url(#mgrid)"/>',
        "editorial": "".join(f'<path class="wl" style="--o:{o}" d="{d}"/>' for d, o in zip(MAP["waterlines"], (.62, .5, .38, .28, .2, .13))) + f'<path class="shore" d="{MAP["land"]}"/>',
        "vercel": f'<path class="ldots" d="{MAP["dots"]}"/>',
    }[design]
    turn = lambda a, x, y: f' transform="rotate({a} {x} {y})"' if a else ""
    over = {"linear": (), "editorial": ("water",), "vercel": ("water", "land")}[design]  # place names that sit on lines or dots
    places = "".join(outlined(f"place {k} {c}".strip(), f'x="{x}" y="{y}"{turn(a, x, y)}', n) if k in over else f'<text class="place {k} {c}" x="{x}" y="{y}"{turn(a, x, y)}>{n}</text>' for k, n, x, y, a, c in PLACES)
    by = {s["n"]: s for s in st}
    labels = "".join(outlined("lab", f'x="{x}" y="{y}" text-anchor="{a}"', f'{esc(n)} <tspan class="v">{signed(by[n]["f"])}</tspan>') for n, a, x, y in MAP_LABELS)
    small = "".join(outlined("lab", f'x="{x}" y="{y}" text-anchor="{a}"', esc(n)) for n, a, x, y in MAP_LABELS_PHONE)
    rows = "".join(f'<tr><th scope="row">{esc(s["n"])}</th>' + (f'<td>{signed(s["f"])}</td><td>{s["i"]:.1f}%</td><td>{s["d"]}</td></tr>' if s["f"] is not None else '<td>-</td><td>-</td><td>under 6</td></tr>') for s in st)
    return f'''<figure class="fig fig-hero chart map">
        <div class="chart-head">
          <p class="chart-title">Net bike flow per day</p>
          <ul class="chart-legend"><li><i class="key drain"></i>Draining (more departures)</li><li><i class="key surplus"></i>Surplus (more arrivals)</li><li><i class="key low"></i>Lower volume</li></ul>
        </div>
        <div class="map-box"><svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Map of all 108 CitiBike stations in Jersey City and Hoboken. Color shows whether a station drains or gains bikes, size shows how many a day.">{base}{places}<g>{"".join(dots)}</g><g class="labs">{labels}</g><g class="labs-sm">{small}</g></svg><div class="chart-tip map-tip" role="status" aria-live="polite"></div></div>
        <figcaption>All 108 stations by average daily bike flow. Color shows direction (drain or surplus), size shows magnitude, and the 27 lower-volume stations use a separate marker. {link}</figcaption>
        <details class="chart-data"><summary>View data</summary><div class="table-scroll"><table><thead><tr><th scope="col">Station</th><th scope="col">Bikes a day</th><th scope="col">Imbalance</th><th scope="col">Qualifying days</th></tr></thead><tbody>{rows}</tbody></table></div></details>
      </figure>'''


# ---------------------------------------------------------------- rides by hour

def hourly_chart(design, member, casual):
    ymax = 8000
    y = lambda v: 100 - v / ymax * 100
    path = lambda vals: "M" + "L".join(f"{h * 10} {y(v):.3f}" for h, v in enumerate(vals))
    area = lambda vals: path(vals) + "L230 100L0 100Z"
    grid = "".join(f'<line x1="0" y1="{y(t):.3f}" x2="230" y2="{y(t):.3f}"/>' for t in range(0, ymax + 1, 2000))
    unit = " rides" if design == "editorial" else ""
    yticks = "".join(f'<span style="top:{y(t):.3f}%">{t:,}{unit if t == ymax else ""}</span>' for t in range(0, ymax + 1, 2000))
    xticks = "".join(f'<span class="{"" if h % 6 == 0 else "minor"}" style="left:{h / 23 * 100:.3f}%">{hour(h)}</span>' for h in range(0, 24, 3))
    note = (lambda h: f' <em>at {hour(h)}</em>') if design == "editorial" else (lambda h: "")
    peaks = "".join(f'<span class="lc-peak {s}" style="left:{h / 23 * 100:.3f}%;top:{y(v):.3f}%"><i></i><b>{v:,}{note(h)}</b></span>'
                    for s, h, v in (("member", 8, member[8]), ("member", 17, member[17]), ("casual", 17, casual[17])))
    fills = lines = tags = ""
    if design in ("linear", "vercel"):
        fills = (f'<defs><linearGradient id="hc-m" x1="0" y1="0" x2="0" y2="1"><stop class="g0" offset="0"/><stop class="g1" offset="1"/></linearGradient>'
                 f'<linearGradient id="hc-c" x1="0" y1="0" x2="0" y2="1"><stop class="g0" offset="0"/><stop class="g1" offset="1"/></linearGradient></defs>'
                 f'<path class="lc-area member" d="{area(member)}" fill="url(#hc-m)"/><path class="lc-area casual" d="{area(casual)}" fill="url(#hc-c)"/>')
    if design == "linear":
        lines = f'<path class="lc-glow casual" d="{path(casual)}"/><path class="lc-glow member" d="{path(member)}"/>'
    if design == "editorial":
        fills = f'<path class="lc-area member" d="{area(member)}"/>'
        tags = "".join(f'<span class="lc-tag" style="--x:{11.1 / 23 * 100:.2f}%;--y:{y(v[11]) - 6.3:.2f}%;--ys:{y(under):.2f}%"><i class="key {k}"></i>{t}</span>'
                       for k, t, v, under in (("member", "Members", member, 2620), ("casual", "Casual riders", casual, 420)))
    legend = "" if design == "editorial" else '<ul class="chart-legend"><li><i class="key member"></i>Members</li><li><i class="key casual"></i>Casual riders</li></ul>'
    rows = "".join(f'<tr><th scope="row">{hour(h)}</th><td>{m:,}</td><td>{c:,}</td></tr>' for h, (m, c) in enumerate(zip(member, casual)))
    return f'''<figure class="fig chart lc" data-member="{",".join(map(str, member))}" data-casual="{",".join(map(str, casual))}" data-ymax="{ymax}">
          <div class="chart-head">
            <p class="chart-title">Rides by hour of day</p>
            {legend}
          </div>
          <div class="lc-body">
            <div class="lc-y" aria-hidden="true"><div class="lc-in">{yticks}</div></div>
            <div class="lc-plot" tabindex="0" role="group" aria-label="Rides by hour of day for members and casual riders. Use the left and right arrow keys to read each hour.">
              <div class="lc-in">
                <svg class="lc-svg" viewBox="0 0 230 100" preserveAspectRatio="none" aria-hidden="true"><g class="lc-grid">{grid}</g>{fills}{lines}<path class="lc-line casual" d="{path(casual)}"/><path class="lc-line member" d="{path(member)}"/></svg>
                <div aria-hidden="true">{tags}{peaks}</div>
                <span class="lc-cross" aria-hidden="true"></span><span class="lc-hdot member" aria-hidden="true"></span><span class="lc-hdot casual" aria-hidden="true"></span>
                <div class="chart-tip lc-tip" role="status" aria-live="polite"></div>
              </div>
            </div>
          </div>
          <div class="lc-x" aria-hidden="true">{xticks}</div>
          <figcaption>Members peak twice, at 8am ({member[8]:,} rides) and 5pm ({member[17]:,}); casual riders build to a single peak at 5pm ({casual[17]:,}). <span class="src">Source: Citi Bike System Data, May 2026.</span></figcaption>
          <details class="chart-data"><summary>View data</summary><table><thead><tr><th scope="col">Hour</th><th scope="col">Members</th><th scope="col">Casual riders</th></tr></thead><tbody>{rows}</tbody></table></details>
        </figure>'''


# ---------------------------------------------------------------- flow by station

ICON_OUT = '<svg class="dv-ico" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="7"/><path d="M6 10l4-4M6.6 6H10v3.4"/></svg>'
ICON_IN = '<svg class="dv-ico" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="7"/><path d="M10 6l-4 4M9.4 10H6V6.6"/></svg>'


def flow_chart(design, stations):
    """linear and vercel: two groups that share one zero line on the left, bar length = bikes a day.
    editorial: diverging bars around a zero line, each side named above its half."""
    grouped = design != "editorial"
    full = 8 if grouped else 10  # bikes a day across the whole track, or at each end of the axis
    names = {"drain": "Draining (more departures)", "surplus": "Surplus (more arrivals)"}
    rows, table, last = [], [], None
    ordered = stations if not grouped else [s for s in stations if s[1] > 0] + sorted((s for s in stations if s[1] < 0), key=lambda s: s[1])
    for name, v, days, imb in ordered:
        side = "drain" if v > 0 else "surplus"
        n = html.escape(name)
        head, _, tail = n.rpartition(" ")
        label = f"{head}&nbsp;{tail}" if head else n
        if grouped and side != last:
            k = sum((s[1] > 0) == (v > 0) for s in stations)
            rows.append(f'<li class="dv-group {side}">{ICON_OUT if side == "drain" else ICON_IN}<span>{names[side]}</span><em>{k}</em></li>')
            last = side
        w = abs(v) / full * (100 if grouped else 50)
        rows.append(f'<li class="dv-row {side}" tabindex="0"><span class="dv-name">{label}</span>'
                    f'<span class="dv-track"><span class="dv-bar {side}" style="--w:{w:.2f}%;--v:{abs(v)}"><span class="dv-val">{signed(v)}</span></span></span>'
                    f'<span class="chart-tip dv-tip" aria-hidden="true"><strong>{signed(v)} bikes a day</strong><span class="tip-name">{n}</span>'
                    f'<span>{imb:.1f}% imbalance &middot; {days} qualifying days</span></span></li>')
    for name, v, days, imb in stations:
        table.append(f'<tr><th scope="row">{html.escape(name)}</th><td>{signed(v)}</td><td>{imb:.1f}%</td><td>{days}</td></tr>')
    if grouped:
        ticks = "".join(f'<span style="left:{t / full * 100:.2f}%">{t}</span>' for t in range(0, full + 1, 2))
        legend = ""
    else:
        ticks = "".join(f'<span style="left:{50 + t / full * 50:.2f}%">{"0" if t == 0 else signed(t).rstrip("0").rstrip(".")}</span>' for t in (-10, -5, 0, 5, 10))
        legend = (f'<div class="dv-heads" aria-hidden="true"><span></span><span class="dv-sides"><span><i class="key surplus"></i>{names["surplus"]}</span>'
                  f'<span><i class="key drain"></i>{names["drain"]}</span></span></div>')
    return f'''<figure class="fig chart dv{" dv-grouped" if grouped else ""}">
          <div class="chart-head"><p class="chart-title">Average daily bike flow by station</p></div>
          {legend}<ol class="dv-rows">{"".join(rows)}</ol>
          <div class="dv-axis" aria-hidden="true"><span></span><span class="dv-ticks">{ticks}</span></div>
          <figcaption>Departures minus arrivals, averaged over days with more than 25 rides at stations with at least 6 such days. <span class="src">Source: Citi Bike System Data, May 2026.</span></figcaption>
          <details class="chart-data"><summary>View data</summary><table><thead><tr><th scope="col">Station</th><th scope="col">Bikes a day</th><th scope="col">Imbalance</th><th scope="col">Qualifying days</th></tr></thead><tbody>{"".join(table)}</tbody></table></details>
        </figure>'''


# ---------------------------------------------------------------- data models
# Tables, keys and joins as in the E/R Studio models (assets/imdb-model.png, assets/food-model.png)

MODELS = {
    "imdb": dict(
        size=(420, 292), node=(120, 46),
        nodes={"Profession": ("dim", 0, 0), "Genre": ("dim", 1, 0), "Region": ("dim", 2, 0),
               "PersonProfession": ("bridge", 0, 1), "MovieGenre": ("bridge", 1, 1), "MovieRegion": ("bridge", 2, 1),
               "Person": ("dim", 0, 2), "Movies": ("dim", 1, 2), "Ratings": ("fact", 2, 2),
               "TitlePrincipal": ("bridge", 0, 3), "MovieRevenue": ("fact", 1, 3), "Date": ("dim", 2, 3)},
        edges=[("Profession", "PersonProfession"), ("Person", "PersonProfession"), ("Person", "TitlePrincipal"), ("Movies", "TitlePrincipal"),
               ("Genre", "MovieGenre"), ("Movies", "MovieGenre"), ("Region", "MovieRegion"), ("Movies", "MovieRegion"),
               ("Movies", "Ratings"), ("Movies", "MovieRevenue"), ("Date", "MovieRevenue")],
        label="Diagram of the 12-table IMDB warehouse: 6 dimensions, 2 fact tables and 4 bridge tables, joined through Movies and Person."),
    "food": dict(
        size=(420, 292),
        boxes={"Business": ("dim", 6, 8, 114, ["Business_SK", "Name", "City", "ZipCode"]),
               "Date": ("dim", 6, 176, 114, ["Date_SK", "Date", "Month", "Quarter"]),
               "InspectionViolation": ("fact", 141, 92, 138, ["Business_SK", "Date_SK", "Violation_SK", "Inspection_SK"]),
               "Inspection": ("fact", 300, 8, 114, ["Inspection_SK", "InspectionType", "TotalScore", "InspectionResult"]),
               "Violation": ("dim", 300, 176, 114, ["Violation_SK", "ViolationCodes", "ViolationCategory", "ViolationScore"])},
        edges=[("Business", "InspectionViolation"), ("Date", "InspectionViolation"), ("Inspection", "InspectionViolation"), ("Violation", "InspectionViolation")],
        label="Diagram of the 5-table star schema: business, date and violation dimensions around two inspection fact tables."),
}


def _elbow(design, x1, y1, x2, y2, horizontal):
    if design == "linear":
        if horizontal:
            m = (x1 + x2) / 2
            return f"M{x1:.0f} {y1:.0f}C{m:.0f} {y1:.0f} {m:.0f} {y2:.0f} {x2:.0f} {y2:.0f}"
        return f"M{x1:.0f} {y1:.0f}L{x2:.0f} {y2:.0f}"
    if horizontal and abs(y1 - y2) > 1:
        m = (x1 + x2) / 2
        return f"M{x1:.0f} {y1:.0f}H{m:.0f}V{y2:.0f}H{x2:.0f}"
    return f"M{x1:.0f} {y1:.0f}L{x2:.0f} {y2:.0f}"


def _foot(x, y, dx, dy):
    """Crow's foot at the many side of a join, pointing along (dx, dy) into the table."""
    if dx:
        return f'<path class="foot" d="M{x - 8 * dx:.0f} {y:.0f}L{x:.0f} {y - 5:.0f}M{x - 8 * dx:.0f} {y:.0f}L{x:.0f} {y + 5:.0f}"/>'
    return f'<path class="foot" d="M{x:.0f} {y - 8 * dy:.0f}L{x - 5:.0f} {y:.0f}M{x:.0f} {y - 8 * dy:.0f}L{x + 5:.0f} {y:.0f}"/>'


def model_diagram(design, key):
    m = MODELS[key]
    W, H = m["size"]
    box = {}
    if "nodes" in m:
        nw, nh = m["node"]
        gx, gy = (W - 16 - 3 * nw) / 2, (H - 20 - 4 * nh) / 3
        for n, (kind, c, r) in m["nodes"].items():
            box[n] = (kind, 8 + c * (nw + gx), 10 + r * (nh + gy), nw, nh, [])
    else:
        for n, (kind, x, y, w, cols) in m["boxes"].items():
            box[n] = (kind, x, y, w, 46 + 15.5 * len(cols), cols)
    out = []
    for a, b in m["edges"]:  # a is the one side, b the many side
        (_, ax, ay, aw, ah, _), (_, bx, by, bw, bh, _) = box[a], box[b]
        if abs((ax + aw / 2) - (bx + bw / 2)) < 2:  # stacked in one column
            down = by > ay
            x, y1, y2 = ax + aw / 2, ay + ah if down else ay, by if down else by + bh
            d, foot = _elbow(design, x, y1, x, y2, False), _foot(x, y2, 0, 1 if down else -1)
        else:
            right = bx > ax
            x1, x2 = ax + aw if right else ax, bx if right else bx + bw
            y1, y2 = ay + ah / 2, by + bh / 2
            if key == "food":
                y2 += -30 if ay < by else 30
            elif a == "Movies" and b in ("TitlePrincipal", "MovieRegion"):
                y1 += 10 if b == "TitlePrincipal" else -10
            d, foot = _elbow(design, x1, y1, x2, y2, True), _foot(x2, y2, 1 if right else -1, 0)
        out.append(f'<path class="join" d="{d}"/>' + (foot if design == "editorial" else ""))
        if design == "linear":
            (ex, ey) = (x, y2) if abs((ax + aw / 2) - (bx + bw / 2)) < 2 else (x2, y2)
            out.append(f'<circle class="port" cx="{ex:.0f}" cy="{ey:.0f}" r="2.4"/>')
    word = {"dim": "dimension", "fact": "fact", "bridge": "bridge"}
    for n, (kind, x, y, w, h, cols) in box.items():
        r = {"linear": 8, "editorial": 0, "vercel": 0}[design]
        g = [f'<g class="node {kind}"><rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="{w - 1:.1f}" height="{h - 1:.1f}" rx="{r}"/>']
        if design == "linear":
            g.append(f'<circle class="dot" cx="{x + 14:.1f}" cy="{y + 15.5:.1f}" r="3"/><text class="kind" x="{x + 22:.1f}" y="{y + 18.5:.1f}">{word[kind]}</text><text class="name" x="{x + 11:.1f}" y="{y + 34:.1f}">{n}</text>')
        elif design == "editorial":
            g.append(f'<path class="cap" d="M{x:.1f} {y + 1:.1f}h{w:.1f}"/><text class="kind" x="{x + w / 2:.1f}" y="{y + 16:.1f}">{word[kind]}</text><text class="name" x="{x + w / 2:.1f}" y="{y + 33:.1f}">{n}</text>')
        else:
            g.append(f'<text class="kind" x="{x + 9:.1f}" y="{y + 17:.1f}">{kind.replace("fact", "fct")}</text><text class="name" x="{x + 9:.1f}" y="{y + 34:.1f}">{n}</text>')
        if cols:
            g.append(f'<path class="split" d="M{x + (0 if design == "vercel" else 10):.1f} {y + 41.5:.1f}h{w - (0 if design == "vercel" else 20):.1f}"/>')
            for i, c in enumerate(cols):
                tx = x + w / 2 if design == "editorial" else x + (11 if design == "linear" else 9)
                g.append(f'<text class="col{" key" if c.endswith("_SK") else ""}" x="{tx:.1f}" y="{y + 54.5 + i * 13.6:.1f}">{c}</text>')
        out.append("".join(g) + "</g>")
    return f'<svg class="model" viewBox="0 0 {W} {H}" role="img" aria-label="{m["label"]}">{"".join(out)}</svg>'


# ---------------------------------------------------------------- hero art

def ride_matrix(member, casual):
    """vercel: every square is 100 rides, stacked by hour, members below casual riders."""
    cols, cell, size = 4, 9, 6.6
    top = max(math.ceil(round((m + c) / 100) / cols) for m, c in zip(member, casual))
    W, H = 24 * (cols + 1) * cell - cell, top * cell
    paths = {"member": [], "casual": []}
    for h, (m, c) in enumerate(zip(member, casual)):
        nm, nt = round(m / 100), round((m + c) / 100)
        for i in range(nt):
            x, y = (h * (cols + 1) + i % cols) * cell + (cell - size) / 2, H - (i // cols + 1) * cell + (cell - size) / 2
            paths["member" if i < nm else "casual"].append(f"M{x:.1f} {y:.1f}h{size}v{size}h-{size}z")
    ticks = "".join(f'<span class="{"" if h % 6 == 0 else "minor"}" style="left:{(h * 5 + 2) * cell / W * 100:.2f}%">{hour(h)}</span>' for h in range(0, 24, 3))
    return f'''<figure class="matrix reveal"><svg viewBox="0 0 {W} {H}" role="img" aria-label="94,689 trips stacked by hour of day, one square for every 100 rides. The tallest columns are 5pm, 6pm and 8am."><path class="member" d="{"".join(paths["member"])}"/><path class="casual" d="{"".join(paths["casual"])}"/></svg><div class="mx-x" aria-hidden="true">{ticks}</div>
        <figcaption><span>94,689 trips by hour of day, May 2026</span><span class="mx-key"><i class="key member"></i>Members<i class="key casual"></i>Casual riders</span><span>1 square = 100 rides</span></figcaption></figure>'''


def ride_rose(member, casual):
    """editorial: a 24-hour dial. Wedge area, not radius, is proportional to rides."""
    R, top = 196, max(m + c for m, c in zip(member, casual))
    rr = lambda v: R * math.sqrt(v / top)

    def pt(r, a):
        t = math.radians(a - 90)
        return f"{r * math.cos(t):.1f} {r * math.sin(t):.1f}"
    out = [f'<circle class="ring" r="{rr(v):.1f}"/>' for v in (2000, 4000, 6000, 8000)]
    for h, (m, c) in enumerate(zip(member, casual)):
        a0, a1, r1, r2 = h * 15 + .9, h * 15 + 14.1, rr(m), rr(m + c)
        out.append(f'<path class="member" d="M0 0L{pt(r1, a0)}A{r1:.1f} {r1:.1f} 0 0 1 {pt(r1, a1)}Z"/>'
                   f'<path class="casual" d="M{pt(r1 + 1.2, a0)}L{pt(r2, a0)}A{r2:.1f} {r2:.1f} 0 0 1 {pt(r2, a1)}L{pt(r1 + 1.2, a1)}A{r1 + 1.2:.1f} {r1 + 1.2:.1f} 0 0 0 {pt(r1 + 1.2, a0)}Z"/>')
    for v in (4000, 8000):
        out.append(outlined("rl", f'x="4" y="{-rr(v) - 3:.1f}"', f"{v:,}"))
    for h in range(0, 24, 3):
        t = math.radians(h * 15 - 90)
        x, y = 216 * math.cos(t), 216 * math.sin(t)
        out.append(f'<text class="hr" x="{x:.1f}" y="{y + 4.5:.1f}" text-anchor="{"middle" if abs(x) < 20 else "start" if x > 0 else "end"}">{hour(h)}</text>')
    return f'''<figure class="rose"><svg viewBox="-262 -232 524 464" role="img" aria-label="94,689 trips on a 24-hour dial. Rides swell at 8am and again from 4pm to 7pm, and nearly vanish between 1am and 4am.">{"".join(out)}</svg>
        <figcaption><span class="rose-key"><i class="key member"></i>Members <i class="key casual"></i>Casual riders</span> A month of bike trips around the clock. The area of each wedge is that hour's rides. <span class="src">Source: Citi Bike System Data, May 2026.</span></figcaption></figure>'''


NAV_ICONS = {
    "about": '<circle cx="8" cy="5.5" r="2.7"/><path d="M2.9 13.4c.7-2.5 2.6-3.7 5.1-3.7s4.4 1.2 5.1 3.7"/>',
    "experience": '<rect x="2" y="5" width="12" height="8.5" rx="1.8"/><path d="M5.6 5V3.6c0-.6.5-1.1 1.1-1.1h2.6c.6 0 1.1.5 1.1 1.1V5M2 8.7h12"/>',
    "projects": '<path d="M8 1.9l5.3 3v6.2L8 14.1l-5.3-3V4.9z"/><path d="M2.9 5L8 8l5.1-3M8 8v6"/>',
    "skills": '<path d="M2 4.6h6.4M12.4 4.6H14M2 11.4h1.6M7.6 11.4H14"/><circle cx="10.4" cy="4.6" r="1.9"/><circle cx="5.6" cy="11.4" r="1.9"/>',
    "education": '<path d="M8 3L1.4 6.2 8 9.4l6.6-3.2z"/><path d="M4 7.6v3.2c1.1 1 2.4 1.5 4 1.5s2.9-.5 4-1.5V7.6"/>',
    "contact": '<rect x="2" y="3.4" width="12" height="9.2" rx="1.8"/><path d="M2.5 4.6L8 8.8l5.5-4.2"/>'}
DONE = '<svg class="w-done" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="7"/><path d="M5 8.2l2.1 2.1L11.2 6"/></svg>'
WORK = [("Projects", [("citibike", "Jersey City Last-Mile Mobility Analysis", [("a", "PostgreSQL"), ("b", "Python"), ("c", "Tableau")], "Jul 2026"),
                      ("imdb", "IMDB Movie Data Analysis", [("d", "Talend"), ("d", "Alteryx"), ("c", "Tableau")], "Apr 2024"),
                      ("food", "California Food Inspection Analysis", [("a", "Azure SQL"), ("c", "Tableau")], "Nov 2023")]),
        ("Experience", [("experience", "Data Analyst, Rebecca Everlene Trust Company", [("e", "Google Sheets")], "May 2025")]),
        ("Education", [("education", "Master of Science in Information Systems", [], "May 2024"),
                       ("education", "Bachelor of Technology in Information Technology", [], "May 2020")])]


def work_window(sections):
    """linear: the whole portfolio as one list in an app window. Every row jumps to its section."""
    side = "".join(f'<a href="#{sid}"><svg viewBox="0 0 16 16" aria-hidden="true">{NAV_ICONS[sid]}</svg>{label}</a>' for sid, label in sections)
    rows = ""
    for group, items in WORK:
        rows += f'<p class="w-group">{group}<em>{len(items)}</em></p>'
        for sid, title, tags, when in items:
            chips = "".join(f'<span class="w-tag"><i class="{c}"></i>{t}</span>' for c, t in tags)
            rows += f'<a class="w-row" href="#{sid}">{DONE}<span class="w-title">{title}</span><span class="w-tags">{chips}</span><time>{when}</time></a>'
    total = sum(len(i) for _, i in WORK)
    return f'''<div class="window reveal"><aside class="w-side" aria-hidden="true"><p class="w-me"><b>KM</b>Kumar Mehul</p>{side.replace("<a ", '<a tabindex="-1" ')}</aside>
      <nav class="w-main" aria-label="All work"><p class="w-bar"><span>Kumar Mehul</span><i>&rsaquo;</i><strong>All work</strong><em>{total}</em></p>{rows}</nav></div>'''
