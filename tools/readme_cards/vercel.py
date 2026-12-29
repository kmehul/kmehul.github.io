"""Vercel: the framed grid with + marks, mono labels, and one unit square as the only mark."""
from base import *  # noqa: F403

NOTE = "The station flow"


class Vercel(Set):
    design, PD, PM, VIS, GAP = "vercel", 46, 24, 384, 34

    def __init__(self, *a):
        super().__init__(*a)
        m = self.m
        self.F = 7 if m else 11
        self.lead, self.gap, self.gap2, self.foot = 26 if m else 32, 22, 14, (22 if m else 32) + self.F
        self.x0, self.x1 = self.F + .5, self.W - self.F - .5  # the frame's side rules

    # ---- the frame
    def plus(self, x, y):
        r = min(10, self.F + 3)
        return line(x - r, y, x + r, y, self.t["plus"]) + line(x, y - r, x, y + r, self.t["plus"])

    def rule(self, y, dash=False):
        return line(self.x0, y, self.x1, y, self.t["line"], 1, ' stroke-dasharray="4 4"' if dash else "")

    def shell(self, H, name):
        a, b, y1 = self.x0, self.x1, H - self.F - .5
        return rect(a, a, b - a, y1 - a, self.t["bg"], self.t["line"])

    def finish(self, name, body, H, label, defs="", css=""):
        marks = "".join(self.plus(x, y) for x in (self.x0, self.x1) for y in (self.x0, H - self.F - .5))
        return svg(self.W, H, self.shell(H, name) + body + marks, label, self.defs + defs, self.css + css)

    def mono(self, x, y, s, size=12, fill="muted", wght=400, anchor="", delay=.1, upper=False, cls="f"):
        return text(x, y, s.upper() if upper else s, size, self.t[fill], "gm", wght, anchor, .02 * size if upper else 0, delay, cls)

    def bar(self, left, right=None, badge=False):
        """The mono label row along the top of every card."""
        t, m, F = self.t, self.m, self.F
        h, fs = 42 if m else 48, 11.5 if m else 12.5
        y = F + h / 2 + 4.5
        out = self.rule(F + h + .5) + self.mono(self.P, y, left, fs, "fg", 500, upper=True)
        if badge:
            s = "100% VIBE CODED"
            w = width(s, fs - .5, "gm", 500) + 16
            out += f'<g{at("a", .1)}>{rect(self.W - self.P - w, y - 16, w, 23, t["fg"], rx=4)}<text x="{n(self.W - self.P - w / 2)}" y="{n(y - .5)}" font-size="{fs - .5}" font-weight="500" fill="{t["bg"]}" text-anchor="middle" class="gm">{s}</text></g>'
        elif right:
            out += self.mono(self.W - self.P, y, right, fs, "muted", 400, "end")
        return out, F + h

    def title(self, y, s, delay=.1):
        size = 28 if self.m else 36
        return para(self.P, y + (44 if self.m else 58), s, size, self.t["fg"], "gs", self.inner, size * 1.1, 600, delay, -.05 * size)

    def head(self, spec):
        b, y = self.bar(spec["eyebrow"], spec.get("date"), spec.get("badge"))
        s, y = self.title(y, spec["title"])
        s2, y = para(self.P, y + (28 if self.m else 32), spec["subtitle"], 16 if self.m else 18, self.t["muted"], "gs", self.inner, 24, 400, .15, -.2)
        return b + s + s2, y + 6

    # ---- pieces
    def body(self, x, top, w, s):
        s, y = para(x, top + 13, s, 15.5, self.t["muted"], "gs", w, 25, 400, .2)
        return s, y + 6

    def stats_row(self, x, y, w, stats):
        """Three cells that run into the frame."""
        t, m, b = self.t, self.m, []
        a, cw = self.x0, (self.x1 - self.x0) / 3
        pad, size, ls = (13, 22, 10.5) if m else (self.P - self.F, 34, 12)
        labs = [wrap(l.upper(), ls, cw - pad - (6 if m else 14) + (0 if m else 8), "gm", 400, .02 * ls) for _, l in stats]
        h = (18 if m else 28) + size + 6 + max(map(len, labs)) * (ls + 5) + (14 if m else 22)
        b.append(self.rule(round(y) + .5) + self.rule(round(y + h) + .5))
        for i, ((fig, _), lab) in enumerate(zip(stats, labs)):
            cx, d = a + i * cw, .35 + i * .06
            ix = cx + (pad if i == 0 or m else 26)
            if i == 0 and m:
                ix = self.P
            if i:
                b.append(line(round(cx) + .5, round(y), round(cx) + .5, round(y + h), t["line"]))
            b.append(text(ix, y + (18 if m else 28) + size * .74, fig, size, t["fg"], "gs", 500, "", -.05 * size, d))
            b += [text(ix, y + (18 if m else 28) + size + 6 + ls * .8 + j * (ls + 5), l, ls, t["muted"], "gm", 400, "", .02 * ls, d) for j, l in enumerate(lab)]
        return "".join(b), y + h

    def stats_list(self, x, y, w, stats):
        t, rh, b = self.t, 45, []
        for i, (fig, lab) in enumerate(stats):
            yy, d = round(y) + i * rh, .35 + i * .06
            b.append(line(x, yy + .5, x + w, yy + .5, t["line"]))
            b.append(text(x, yy + 28, lab.upper(), 12, t["muted"], "gm", 400, "", .24, d) + text(x + w, yy + 30.5, fig, 24, t["fg"], "gs", 500, "end", -1.2, d))
        yy = round(y) + rh * len(stats)
        return "".join(b) + line(x, yy + .5, x + w, yy + .5, t["line"]), yy

    def note(self, x, y, w, s):
        lines = wrap(s, 14.5, w - 48, "gs")
        h = 34 + 22 * len(lines) - 6
        return (f'<g{at("a", .5)}>{rect(x + .5, y + .5, w - 1, h - 1, self.t["surface"], self.t["line"], 8)}{rect(x + 18, y + 19, 8, 8, self.t["accent"])}'
                + "".join(f'<text x="{n(x + 36)}" y="{n(y + 28 + i * 22)}" font-size="14.5" fill="{self.t["fg"]}" class="gs">{escape(l)}</text>' for i, l in enumerate(lines)) + "</g>"), y + h

    def tags(self, x, y, w, names, delay=.55, fs=12.5, h=26, fill="fill"):
        b, cx = [], x
        for i, s in enumerate(names):
            tw = width(s, fs, "gm") + 18
            if cx > x and cx + tw > x + w:
                cx, y = x, y + h + 8
            b.append(f'<g{at("a", delay + i * .04)}>{rect(cx, y, tw, h, self.t[fill], rx=6)}<text x="{n(cx + 9)}" y="{n(y + h / 2 + fs * .35)}" font-size="{fs}" fill="{self.t["fg"]}" class="gm">{escape(s)}</text></g>')
            cx += tw + 8
        return "".join(b), y + h

    # ---- drawings
    def draw_citibike(self, x, y, w, minh):
        t, b = self.t, []
        lx, ly, rows = x + 14, y + 47, []
        for lab, col in LEGEND:
            lw = width(lab, 11.5, "gm") + 15
            if lx > x + 14 and lx + lw > x + w - 8:
                lx, ly = x + 14, ly + 18
            rows.append((f'<circle cx="{n(lx + 4)}" cy="{n(ly - 4)}" r="4" fill="{t[col]}"/>' if col else f'<circle cx="{n(lx + 4)}" cy="{n(ly - 4)}" r="3.2" fill="none" stroke="{t["c-axis"]}" stroke-width="1.2"/>')
                        + f'<text x="{n(lx + 13)}" y="{n(ly)}" font-size="11.5" fill="{t["muted"]}" class="gm">{lab}</text>')
            lx += lw + 14
        hh = ly - y + 14
        h = max(minh, hh + w * 1.02)
        b.append(rect(x + .5, y + .5, w - 1, h - 1, t["bg"], t["line"]) + move(x, y + hh, city_map("vercel", t, w, h - hh, "gs", 600)) + rect(x + .5, y + .5, w - 1, h - 1, "none", t["line"]) + line(x, y + hh + .5, x + w, y + hh + .5, t["line"]))
        b.append(f'<text x="{n(x + 14)}" y="{n(y + 26)}" font-size="14.5" font-weight="600" letter-spacing="-.4" fill="{t["fg"]}" class="gs">Net bike flow per day</text>' + "".join(rows))
        return f'<g{at("f", .3)}>{"".join(b)}</g>', y + h

    def extra_citibike(self, x, y, w):
        t, y = self.t, round(y) + 8
        b = [text(x, y + 14, "Average ride length", 14.5, t["fg"], "gs", 600, track=-.4, delay=.45), text(x, y + 35, "Members commute; casual riders linger.", 13.5, t["muted"], "gs", delay=.48)]
        x0, full = x + 60, w - 60 - 54
        pitch = full / 15
        c = pitch - 3
        for i, (who, mins, col) in enumerate(RIDES):
            yy, d = y + 54 + i * (pitch + 13), .55 + i * .15
            b.append(text(x, yy + pitch / 2 + 3.2, who, 13.5, t["fg"], "gs", delay=.5))
            b.append(f'<path d="{"".join(f"M{x0 + k * pitch:.1f} {yy:.1f}h{c:.1f}v{c:.1f}h-{c:.1f}z" for k in range(15))}" fill="{t["fill"]}"/>')
            b += [f'<rect x="{x0 + k * pitch:.1f}" y="{yy:.1f}" width="{c:.1f}" height="{c:.1f}" fill="{t[col]}"{at("f", d + k * .045)}/>' for k in range(mins)]
            b.append(text(x + w, yy + pitch / 2 + 3.2, f"{mins} min", 13, t["fg"], "gm", 500, "end", delay=d + mins * .045))
        yb = round(y + 54 + 2 * (pitch + 13) + 8)
        b.append(line(x, yb + .5, x + w, yb + .5, t["line"]) + self.mono(x, yb + 27, "Busiest station", 12, delay=.6, upper=True) + text(x + w, yb + 28, "Grove St PATH", 15, t["fg"], "gs", 600, "end", -.4, .6))
        return "".join(b), yb + 40

    def diagram(self, key, x, y, w, minh):
        pad = 0 if self.m else 8
        s, dh = drawing(model("vercel", key, self.m), x + pad, 0, w - 2 * pad, "model")
        h = max(minh, dh + 2 * max(pad, 10))
        s = s.replace('y="0"', f'y="{n(y + (h - dh) / 2)}"', 1)
        return f'<g{at("a", .3)}>{rect(x + .5, y + .5, w - 1, h - 1, self.t["surface"], self.t["line"])}{s}</g>', y + h

    draw_imdb = lambda self, *a: self.diagram("imdb", *a)
    draw_food = lambda self, *a: self.diagram("food", *a)

    def extras(self, name):
        if name not in ("imdb", "food"):
            return "", ""
        return "", ".model text{font-family:GS,Geist,sans-serif}" + rules("vercel", self.theme, ".model") + (".model .name{font-size:9.7px;letter-spacing:-.035em}.model .kind{font-size:8.6px}.model .col{font-size:7.9px;letter-spacing:-.02em}" if self.m else "")

    def draw_tracker(self, x, y, w, minh):
        t, b = self.t, []
        b.append(f'<g{at("a", .35)}>{rect(x + .5, y + .5, w - 1, 75, t["bg"], t["line-strong"], 10)}{rect(x + 16, y + 19, 38, 38, t["fg"], rx=8)}<g transform="translate({n(x + 17)} {n(y + 20)})"><path d="M14 25V11l10-2v14" fill="none" stroke="{t["bg"]}" stroke-width="2" stroke-linejoin="miter"/><rect x="9" y="22.5" width="5.6" height="5.2" fill="{t["bg"]}"/><rect x="19" y="20.5" width="5.6" height="5.2" fill="{t["bg"]}"/></g>'
                 f'<text x="{n(x + 68)}" y="{n(y + 34)}" font-size="15" font-weight="600" letter-spacing="-.4" fill="{t["fg"]}" class="gs">New release</text><text x="{n(x + 68)}" y="{n(y + 54)}" font-size="13.5" fill="{t["muted"]}" class="gs">Out now on Apple Music</text>'
                 f'<text x="{n(x + w - 16)}" y="{n(y + 33)}" font-size="11.5" fill="{t["muted"]}" text-anchor="end" class="gm">Gmail \u00b7 now</text></g>')
        pitch, rows = (w - 32 + 3) / 24, 7
        y0, h = y + 88, max(minh - 88, 44 + rows * pitch + 46)
        b.append(f'<g{at("a", .4)}>{rect(x + .5, y0 + .5, w - 1, h - 1, t["bg"], t["line"])}</g>' + text(x + 16, y0 + 29, "Checks daily, IST", 14.5, t["fg"], "gs", 600, track=-.4, delay=.45))
        b.append(f'<g{at("f", .45)}><text x="{n(x + w - 16)}" y="{n(y0 + 28.5)}" font-size="11.5" fill="{t["muted"]}" text-anchor="end" class="gm">1 square = 1 hour</text></g>')
        # a week of hours, one row a day; the four hours with a check are filled
        ax, c = x + 16, pitch - 3
        ay = y0 + 44 + (h - 44 - rows * pitch - 40) / 2 + (rows - 1) * pitch  # the block sits centred under its title
        hit = {int(hr): lab for lab, hr in TIMES}
        for k in range(24):
            for r in range(rows):
                b.append(rect(ax + k * pitch, ay - r * pitch + 3, c, c, t["accent"] if k in hit else t["fill"], extra=at("f", .5 + k * .02) if k in hit else ""))
        for k, lab in hit.items():
            cx = ax + k * pitch
            b.append(self.mono(cx, ay + pitch + 22, lab, 12.5, "fg", 500, delay=.7))
        return "".join(b), y0 + h

    # ---- cards with their own layout
    def header(self):
        t, m, W, F, b = self.t, self.m, self.W, self.F, []
        cx, H = W / 2, 494 if m else 566
        y1 = H - F - .5
        g = 40 if m else 60
        veil = t["bg"]
        defs = (f'<pattern id="grid" x="{n(cx)}" y="{F}" width="{g}" height="{g}" patternUnits="userSpaceOnUse"><path d="M{g} .5H.5V{g}" fill="none" stroke="{t["line"]}"/></pattern>'
                f'<radialGradient id="veil" cx=".5" cy=".36" r=".6" gradientTransform="translate(0 .06) scale(1 .84)"><stop offset="0" stop-color="{veil}"/><stop offset=".55" stop-color="{veil}" stop-opacity=".96"/><stop offset="1" stop-color="{veil}" stop-opacity=".1"/></radialGradient>')
        box = lambda f: rect(self.x0, self.x0, self.x1 - self.x0, y1 - self.x0, f)
        b.append(box("url(#grid)") + box("url(#veil)"))
        y = F + (50 if m else 66)
        b.append(self.mono(cx, y, HELLO, 13, "muted", 400, "middle", upper=True))
        size = 54 if m else 92
        y += size * .72 + (22 if m else 26)
        b.append(text(cx - .03 * size, y, NAME, size, t["fg"], "gs", 500, "middle", -.06 * size, .15))
        y += 40 if m else 50
        b.append(text(cx, y, ROLE, 24 if m else 30, t["fg"], "gs", 500, "middle", -1.1, .25))
        s, y = para(cx, y + (30 if m else 35), TAGLINE, 16 if m else 18.5, t["muted"], "gs", W - 70, 23, 400, .32, -.2, "middle"); b.append(s)
        b.append(self.mono(cx, y + (30 if m else 33), "  \u00b7  ".join(SKILLS) if not m else " \u00b7 ".join(SKILLS), 12 if m else 13.5, "fg", 400, "middle", .4))
        # the matrix
        cap = 54 if m else 38
        base = y1 - cap - 24
        member, casual = site.MEMBER, site.CASUAL
        per, cols = (200, 2) if m else (100, 4)
        mw = self.x1 - self.x0 - (30 if m else 56)
        u = mw / (24 * (cols + 1) - 1)
        q = u * (.72 if m else .74)
        paths = {"member": [], "casual": []}
        x0 = cx - mw / 2
        for h, (a, c) in enumerate(zip(member, casual)):
            na, nt = round(a / per), round((a + c) / per)
            for i in range(nt):
                paths["member" if i < na else "casual"].append((h, f"M{x0 + (h * (cols + 1) + i % cols) * u + (u - q) / 2:.1f} {base - (i // cols + 1) * u + (u - q) / 2:.1f}h{q:.1f}v{q:.1f}h-{q:.1f}z"))
        for k, col in (("member", "c-member"), ("casual", "c-casual")):
            for h in range(24):
                d = "".join(p for hh, p in paths[k] if hh == h)
                if d:
                    b.append(f'<path d="{d}" fill="{t[col]}"{at("f", .4 + h * .03 + (.25 if k == "casual" else 0))}/>')
        for h in range(0, 24, 6 if m else 3):
            b.append(self.mono(x0 + (h * (cols + 1) + cols / 2) * u + (6 if h == 0 else 0), base + 17, V.hour(h), 11, "muted", 400, "middle", .5))
        yc = round(y1 - cap) - .5
        b.append(rect(self.x0 + .5, yc, self.x1 - self.x0 - 1, cap, t["bg"]) + self.rule(yc))
        keys = lambda x, yy, fs: (rect(x, yy - 8, 8, 8, t["c-member"]) + self.mono(x + 14, yy, "Members", fs) + rect(x + 14 + width("Members", fs, "gm") + 14, yy - 8, 8, 8, t["c-casual"]) + self.mono(x + 28 + width("Members", fs, "gm") + 14, yy, "Casual riders", fs))
        kw = lambda fs: 42 + width("Members", fs, "gm") + width("Casual riders", fs, "gm")
        if m:
            b.append(self.mono(cx, yc + 22, "94,689 trips by hour of day, May 2026", 11, anchor="middle") + self.mono(self.P - 4, yc + 41, f"1 square = {per} rides", 10.5) + keys(self.x1 - 14 - kw(10.5), yc + 41, 10.5))
        else:
            b.append(self.mono(self.x0 + 22, yc + 23.5, "94,689 trips by hour of day, May 2026") + keys(cx - kw(12) / 2 + 28, yc + 23.5, 12) + self.mono(self.x1 - 22, yc + 23.5, f"1 square = {per} rides", anchor="end"))
        return self.finish("header", "".join(b), H, BA.ALT["header"], defs)

    def about(self):
        t, m, W, P, F, b = self.t, self.m, self.W, self.P, self.F, []
        h = 42 if m else 48
        yb = F + h / 2 + 4.5
        b.append(self.rule(F + h + .5) + rect(self.x0 + .5, self.x0 + .5, self.x1 - self.x0 - 1, h - 1, t["surface"]))
        b.append(f'<path d="M{P + .5} {yb - 12}h7l4 4v11h-11z M{P + 7.5} {yb - 12}v4h4" fill="none" stroke="{t["muted"]}" stroke-width="1.1" stroke-linejoin="round"/>' + self.mono(P + 21, yb, "psql \u00b7 about_me", 13, "fg"))
        size, lh, gut = (14.5, 26, 24) if m else (16.5, 29, 34)
        y = F + h + 40
        colors = {0: t["fg"], 1: t["accent-ink"], 2: t["good"]}
        for i in range(3):
            b.append(self.mono(P, y + i * lh, str(i + 1), size - 2.5, "faint", 400))
        s, clock = typed(QUERY, P + gut, y, lh, size, "gm", colors, t["bg"], W, F + 2)
        b.append(s)
        y += 2 * lh
        b.append(f'<rect x="{n(P + gut + width("WHERE github = " + chr(39) + "kmehul" + chr(39) + ";", size, "gm", 500) + 3)}" y="{n(y - size + 1)}" width="{n(size * .55)}" height="{n(size + 3)}" fill="{t["fg"]}" style="animation:fade .01s {clock:.2f}s both,blink 1.1s step-end {clock:.2f}s infinite"/>')
        y = round(y + 26)
        b.append(self.rule(y + .5))
        kx, vx = P, P + (92 if m else 150)
        b.append(line(vx - 16.5, y, vx - 16.5, y + 10000, t["line"]))
        rows_top = y
        for i, (k, v) in enumerate(BA.RECORD):
            d = clock + .1 + i * .07
            fs = 13.5 if m else 14.5
            lines = wrap(v, fs, W - F - 12 - vx, "gm")
            rh = 42 + 21 * (len(lines) - 1)
            if i:
                b.append(self.rule(y + .5))
            b.append(f'<g{at("f", d)}><text x="{kx}" y="{y + 26.5}" font-size="{fs - 1.5}" fill="{t["muted"]}" class="gm">{k}</text>' + "".join(f'<text x="{vx}" y="{y + 26.5 + j * 21}" font-size="{fs}" fill="{t["fg"]}" class="gm">{escape(l)}</text>' for j, l in enumerate(lines)) + "</g>")
            y += rh
        b = [s.replace(f'y2="{y0}"', f'y2="{y}"') if (y0 := n(rows_top + 10000)) in s else s for s in b]
        b.append(self.rule(y + .5) + self.mono(P, y + 26, "(1 row)", 12.5, delay=clock + .7))
        label = "psql query: SELECT * FROM analysts WHERE github = 'kmehul'. Result: " + "; ".join(f"{k}: {v}" for k, v in BA.RECORD)
        return self.finish("about", "".join(b), y + 42 + F, label)

    def toolkit(self):
        t, m, P = self.t, self.m, self.P
        s, y = self.bar("Toolkit", "Built with, shipped with"); b = [s]
        s, y = self.title(y, "From raw data to dashboards"); b.append(s)
        y = round(y + (26 if m else 34))
        cols = 1 if m else 2
        cw = (self.x1 - self.x0) / cols
        for r in range(0, 4, cols):
            made = []
            for c in range(cols):
                head, names = TOOLS[r + c]
                x = P if c == 0 else self.x0 + cw + 28
                s, yb = self.tags(x, y + (52 if m else 60), cw - (P - self.F) - 14, names, .25 + (r + c) * .06, 13.5, 29)
                made.append((x, head, s, yb))
            h = round(max(z[3] for z in made) - y + (22 if m else 28))
            b.append(self.rule(y + .5))
            for c, (x, head, s, _) in enumerate(made):
                b.append(text(x, y + (31 if m else 38), head, 17, t["fg"], "gs", 600, "", -.6, .2 + (r + c) * .06) + s)
            if cols == 2:
                b.append(line(round(self.x0 + cw) + .5, y, round(self.x0 + cw) + .5, y + h, t["line"]))
            y += h
        return self.finish("toolkit", "".join(b), y + self.F, "Toolkit. " + ". ".join(f"{h}: " + ", ".join(i) for h, i in TOOLS) + ".")

    def education(self):
        t, m, P = self.t, self.m, self.P
        s, y = self.bar("Education"); b = [s]
        s, y = self.title(y, "Information systems and IT"); b.append(s)
        y = round(y + (28 if m else 36))
        # one square per month, a column per quarter, 2016 to 2024
        w = self.inner
        u = w / (9 * 5 - 1)
        q = u * .8
        col = lambda ym: t["accent"] if STUDY[0][1] - 1e-6 <= ym < STUDY[0][2] - 1e-6 else t["fg"] if STUDY[1][1] - 1e-6 <= ym < STUDY[1][2] - 1e-6 else t["fill"]
        for yr in range(9):
            for mo in range(12):
                xx, yy, c = P + (yr * 5 + mo // 3) * u, y + (mo % 3) * u, col(2016 + yr + mo / 12)
                b.append(rect(round(xx, 1), round(yy, 1), round(q, 1), round(q, 1), c, extra=at("f", .2 + (yr * 12 + mo) * .008) if c != t["fill"] else ""))
            b.append(self.mono(P + yr * 5 * u, y + 3 * u + 15, str(2016 + yr) if not m else f"\u2019{16 + yr}", 11.5 if not m else 10.5))
        y = y + 3 * u + 34
        b.append(rect(P, y - 2, 9, 9, t["accent"]) + self.mono(P + 16, y + 7, "MS", 12, "fg") + rect(P + 46, y - 2, 9, 9, t["fg"]) + self.mono(P + 62, y + 7, "B.Tech", 12, "fg") + self.mono(self.W - P, y + 7, "1 square = 1 month", 12 if not m else 11, anchor="end"))
        y = round(y + 30)
        cols = 1 if m else 2
        cw, yb = (self.x1 - self.x0) / cols, y
        for i, (when, deg, school, place) in enumerate(EDU):
            c = i % cols
            x = P if c == 0 else self.x0 + cw + 28
            if c == 0:
                b.append(self.rule(yb + .5))
            iw, d = cw - (P - self.F) - 14, .4 + i * .1
            b.append(self.mono(x, yb + 34, when, 12.5, delay=d))
            s, z = para(x, yb + 62, deg, 20, t["fg"], "gs", iw, 25, 600, d + .04, -.8); b.append(s)
            s, z = para(x, z + 25, school, 15.5, t["muted"], "gs", iw, 22, 400, d + .08); b.append(s)
            b.append(text(x, z + 23, place, 14, t["muted"], "gs", delay=d + .1))
            y = max(y, round(z + 23 + (26 if m else 34)))
            if m:
                yb = y
        if not m:
            b.append(line(round(self.x0 + cw) + .5, yb, round(self.x0 + cw) + .5, y, t["line"]))
        return self.finish("education", "".join(b), y + self.F, BA.ALT["education"])

    @classmethod
    def button(cls, theme, label, primary):
        t = tokens("vercel", theme)
        w = round(width(label, 15, "gs", 500) + 32)
        fill, ink, edge = (t["fg"], t["bg"], t["fg"]) if primary else (t["bg"], t["fg"], t["line-strong"])
        return svg(w, 40, rect(.5, .5, w - 1, 39, fill, edge, 8) + f'<text x="{n(w / 2)}" y="25.3" font-size="15" font-weight="500" letter-spacing="-.15" fill="{ink}" text-anchor="middle" class="gs">{escape(label)}</text>', label)
