"""Editorial: a printed page. Serif headlines, ruled tables, flat charts, an airmail envelope, clock faces."""
from base import *  # noqa: F403


class Editorial(Set):
    design, PD, PM, VIS, GAP = "editorial", 48, 24, 372, 38

    def __init__(self, *a):
        super().__init__(*a)
        m, t = self.m, self.t
        self.lead, self.gap, self.gap2, self.foot = 24 if m else 30, 24, 26, 30 if m else 40
        sw = 7
        self.defs = (f'<pattern id="air" width="{sw * 4}" height="{sw * 4}" patternUnits="userSpaceOnUse" patternTransform="skewX(-45)">{rect(0, 0, sw, sw * 4, t["claret"])}{rect(sw * 2, 0, sw, sw * 4, t["accent"])}</pattern>')

    # ---- the page
    def shell(self, H, name):
        t, W = self.t, self.W
        return rect(0, 0, W, H, t["bg"]) + rect(0, 0, W, 2.5, t["rule"]) + rect(0, 5, W, 1, t["rule"]) + rect(0, H - 1, W, 1, t["rule"])

    def rule(self, x, y, w, c="rule", k=1):
        return rect(x, y, w, k, self.t[c])

    def kicker(self, x, y, s, c="claret", size=12, anchor="", delay=.05):
        return text(x, y, s.upper(), size, self.t[c], "lf", 700, anchor, .12 * size, delay, "f")

    def sans(self, x, y, s, size=13, c="muted", wght=400, anchor="", delay=.2, track=0.0, cls="f"):
        return text(x, y, s, size, self.t[c], "lf", wght, anchor, track, delay, cls)

    def headline(self, y, s, delay=.1):
        size = 34 if self.m else 44
        return para(self.P, y, s, size, self.t["fg"], "nr", self.inner, size * 1.05, 600, delay, -.02 * size)

    def head(self, spec):
        t, P, m = self.t, self.P, self.m
        y = 42 if m else 50
        b = [self.kicker(P, y, spec["eyebrow"])]
        if spec.get("badge"):
            s, fs = "100% VIBE CODED", 11
            w = width(s, fs, "lf", 700, 1.1) + 18
            b.append(f'<g{at("f", .1)}>{rect(self.W - P - w + .75, y - 16.25, w - 1.5, 22.5, "none", t["claret"], extra=chr(32) + "stroke-width=\"1.5\"")}<text x="{n(self.W - P - w / 2 + .5)}" y="{n(y - .8)}" font-size="{fs}" font-weight="700" letter-spacing="1.1" fill="{t["claret"]}" text-anchor="middle" class="lf">{s}</text></g>')
        else:
            b.append(self.sans(self.W - P, y, spec["date"], 13, "muted", 600, "end", .05, .3))
        s, y = self.headline(y + (44 if m else 56), spec["title"]); b.append(s)
        s, y = para(P, y + (30 if m else 34), spec["subtitle"], 19 if m else 21.5, t["muted"], "ni", self.inner, 26 if m else 28, 400, .15); b.append(s)
        return "".join(b), y + 7

    # ---- pieces
    def body(self, x, top, w, s):
        s, y = para(x, top + 14, s, 17.5, self.t["fg"], "nr", w, 26.5, 400, .2)
        return s, y + 7

    def stats_row(self, x, y, w, stats):
        t, m, b = self.t, self.m, []
        size, ls, cw, pad = (24, 12, w / 3, 11) if m else (40, 13.5, w / 3, 22)
        labs = [wrap(l, ls, cw - (pad if m else 2 * pad) + (-5 if m else 12), "lf") for _, l in stats]
        h = 20 + size * .74 + 12 + max(map(len, labs)) * (ls + 4.5) + 14
        b.append(self.rule(x, y, w) + self.rule(x, y + h, w))
        for i, ((fig, _), lab) in enumerate(zip(stats, labs)):
            cx, d = x + i * cw, .3 + i * .07
            ix = cx + (pad if i else 0)
            if i:
                b.append(rect(cx, y + 14, 1, h - 28, t["line"]))
            b.append(self.sans(ix, y + 20 + size * .74, fig, size, "fg", 600, "", d, -.03 * size, "a"))
            b += [self.sans(ix, y + 20 + size * .74 + 12 + ls * .8 + j * (ls + 4.5), l, ls, "muted", 400, "", d) for j, l in enumerate(lab)]
        return "".join(b), y + h + 1

    def stats_list(self, x, y, w, stats):
        t, rh, b = self.t, 46, [self.rule(x, y, w)]
        for i, (fig, lab) in enumerate(stats):
            yy, d = y + i * rh, .3 + i * .07
            if i:
                b.append(rect(x, yy, w, 1, t["line"]))
            b.append(text(x, yy + 30, lab, 17.5, t["fg"], "ni", delay=d) + self.sans(x + w, yy + 32, fig, 26, "fg", 600, "end", d, -.8, "a"))
        y += rh * len(stats)
        return "".join(b) + self.rule(x, y, w), y + 1

    def note(self, x, y, w, s):
        lines = wrap(s, 18.5, w - 22, "ni")
        h = 27 * len(lines)
        return f'<g{at("a", .5)}>{rect(x, y, 3, h, self.t["accent"])}' + "".join(f'<text x="{n(x + 20)}" y="{n(y + 19.5 + i * 27)}" font-size="18.5" fill="{self.t["fg"]}" class="ni">{escape(l)}</text>' for i, l in enumerate(lines)) + "</g>", y + h

    def tags(self, x, y, w, names, delay=.55):
        b, cx, fs = [], x, 13
        for i, s in enumerate(names):
            tw = width(s, fs, "lf", 600)
            if cx > x and cx + tw > x + w:
                cx, y = x, y + 32
            b.append(f'<g{at("a", delay + i * .04)}><text x="{n(cx)}" y="{n(y + 13)}" font-size="{fs}" font-weight="600" fill="{self.t["fg"]}" class="lf">{escape(s)}</text>{rect(cx, y + 19, tw, 2, self.t["accent"])}</g>')
            cx += tw + 20
        return "".join(b), y + 21

    def desk(self, x, y, w, s, delay=.3):
        """Head of a chart: a rule, the claret tab, a bold title."""
        return self.rule(x, y, w) + rect(x, y, 44, 6, self.t["claret"]) + self.sans(x, y + 32, s, 16.5, "fg", 700, "", delay, -.15, "f")

    # ---- drawings
    def draw_citibike(self, x, y, w, minh):
        t, b = self.t, [self.desk(x, y, w, "Net bike flow per day")]
        lx, ly = x, y + 55
        for lab, col in LEGEND:
            lw = width(lab, 12.5, "lf") + 16
            if lx > x and (lx + lw > x + w or not self.m):  # one per line on wide cards: the map below keeps its shape
                lx, ly = x, ly + 19
            b.append((f'<circle cx="{n(lx + 4.5)}" cy="{n(ly - 4.3)}" r="4.5" fill="{t[col]}"/>' if col else f'<circle cx="{n(lx + 4.5)}" cy="{n(ly - 4.3)}" r="3.4" fill="none" stroke="{t["c-axis"]}" stroke-width="1.3"/>') + self.sans(lx + 15, ly, lab, 12.5, "muted"))
            lx += lw + 14
        my = ly + 14
        h = max(minh - (my - y), w * 1.02)
        b.append(f'<g{at("f", .35)}>{move(x, my, city_map("editorial", t, w, h, "lf", 700))}{rect(x + .5, my + .5, w - 1, h - 1, "none", t["rule"])}</g>')
        return "".join(b), my + h

    def extra_citibike(self, x, y, w):
        t, b = self.t, [self.desk(x, y, w, "Average ride length", .4), text(x, y + 55, "Members commute; casual riders linger.", 16.5, self.t["muted"], "ni", delay=.42)]
        x0, full, y0, rh = x + 64, w - 64 - 56, y + 74, 30
        for k in range(4):
            b.append(rect(x0 + full * k / 3, y0, 1, rh * 2 + 2, t["rule" if k == 0 else "c-grid"]))
        for i, (who, mins, col) in enumerate(RIDES):
            yy = y0 + 2 + i * rh
            b.append(self.sans(x, yy + 18.5, who, 13.5, "fg", 600, "", .45))
            b.append(rect(x0, yy + 4, full * mins / 15, 20, t[col], extra=at("gx", .5 + i * .15)))
            b.append(self.sans(x0 + full * mins / 15 + 8, yy + 19, f"{mins} min", 13.5, "fg", 700, "", 1.1 + i * .15))
        yb = y0 + 2 * rh + 14
        b.append(rect(x, yb, w, 1, t["line"]) + text(x, yb + 28, "Busiest station", 17.5, t["fg"], "ni", delay=.6) + self.sans(x + w, yb + 28, "Grove St PATH", 15, "fg", 700, "end", .6))
        return "".join(b), yb + 40

    def diagram(self, key, x, y, w, minh):
        pad = 0 if self.m else 6
        s, dh = drawing(model("editorial", key, self.m), x + pad, 0, w - 2 * pad, "model")
        h = max(minh, dh + 14)
        s = s.replace('y="0"', f'y="{n(y + (h - dh) / 2)}"', 1)
        return f'<g{at("f", .3)}>{rect(x, y, w, h, self.t["surface"])}{self.rule(x, y, w)}{self.rule(x, y + h - 1, w)}{s}</g>', y + h

    draw_imdb = lambda self, *a: self.diagram("imdb", *a)
    draw_food = lambda self, *a: self.diagram("food", *a)

    def extras(self, name):
        if name not in ("imdb", "food"):
            return "", ""
        return "", rules("editorial", self.theme, ".model") + (".model .name{font-size:10.7px;letter-spacing:-.01em}.model .kind{font-size:10.2px}.model .col{font-size:8.8px;letter-spacing:-.01em}" if self.m else "")

    def clock(self, cx, cy, r, hhmm, delay):
        t = self.t
        h, mi = int(hhmm[:2]), int(hhmm[3:])
        night = h < 5
        face, ink = (t["fg"], t["bg"]) if night else (t["bg"], t["fg"])
        hand = lambda deg, ln, k: line(cx, cy, cx + ln * math.sin(math.radians(deg)), cy - ln * math.cos(math.radians(deg)), ink, k, ' stroke-linecap="round"')
        ticks = "".join(line(cx + (r - 3.5) * math.sin(a), cy - (r - 3.5) * math.cos(a), cx + (r - (9 if k % 3 == 0 else 6.5)) * math.sin(a), cy - (r - (9 if k % 3 == 0 else 6.5)) * math.cos(a), ink, 1.6 if k % 3 == 0 else 1) for k in range(12) for a in [math.radians(k * 30)])
        return f'<g{at("f", delay)}><circle cx="{n(cx)}" cy="{n(cy)}" r="{r}" fill="{face}" stroke="{t["fg"]}" stroke-width="1.6"/>{ticks}{hand((h % 12) * 30 + mi / 2, r * .48, 2.8)}{hand(mi * 6, r * .7, 1.7)}<circle cx="{n(cx)}" cy="{n(cy)}" r="2.6" fill="{t["claret"]}"/></g>'

    def draw_tracker(self, x, y, w, minh):
        t, b, eh = self.t, [], 116
        # the email as an airmail envelope
        b.append(f'<g{at("a", .3)}>{rect(x, y, w, eh, t["surface"])}{rect(x, y, w, eh, "url(#air)")}{rect(x + 6, y + 6, w - 12, eh - 12, t["bg"])}{rect(x + .5, y + .5, w - 1, eh - 1, "none", t["line"])}'
                 f'<text x="{n(x + 24)}" y="{n(y + 34)}" font-size="12" font-weight="600" fill="{t["muted"]}" class="lf">Gmail \u00b7 now</text><text x="{n(x + 24)}" y="{n(y + 66)}" font-size="26" font-weight="600" letter-spacing="-.3" fill="{t["fg"]}" class="nr">New release</text>'
                 f'<text x="{n(x + 24)}" y="{n(y + 91)}" font-size="17.5" fill="{t["muted"]}" class="ni">Out now on Apple Music</text>')
        sx, sy, sw, sh = x + w - 78, y + 20, 54, 64
        teeth = "".join(f'<circle cx="{n(sx + 4.5 + i * 9)}" cy="{n(yy)}" r="2.6" fill="{t["bg"]}"/>' for i in range(6) for yy in (sy, sy + sh)) + "".join(f'<circle cx="{n(xx)}" cy="{n(sy + 5 + i * 9)}" r="2.6" fill="{t["bg"]}"/>' for i in range(7) for xx in (sx, sx + sw))
        waves = "".join(f'<path d="M{n(sx - 46)} {n(sy + 16 + i * 8)}q5 -5 10 0t10 0t10 0t10 0t10 0t10 0" fill="none" stroke="{t["muted"]}" stroke-width="1.3" opacity=".65"/>' for i in range(4)) if w > 340 else ""
        b.append(f'{rect(sx, sy, sw, sh, t["claret"])}{teeth}{rect(sx + 7.5, sy + 7.5, sw - 15, sh - 15, "none", t["bg"], extra=chr(32) + "opacity=\".55\"")}<g transform="translate({n(sx + 9)} {n(sy + 13)})"><path d="M14 25V11l10-2.6v14" fill="none" stroke="{t["bg"]}" stroke-width="2"/><ellipse cx="11.4" cy="25" rx="3" ry="2.5" fill="{t["bg"]}"/><ellipse cx="21.4" cy="22.6" rx="3" ry="2.5" fill="{t["bg"]}"/></g>{waves}</g>')
        y0 = y + eh + 24
        h = max(minh - eh - 24, 146)
        b.append(self.desk(x, y0, w, "Checks daily, IST", .45))
        r = 31 if w > 340 else 28
        cy = y0 + 46 + (h - 46 - 2 * r - 24) / 2 + r
        for i, (lab, _) in enumerate(TIMES):
            cx = x + w * (i + .5) / 4
            b.append(self.clock(cx, cy, r, lab, .55 + i * .12) + self.sans(cx, cy + r + 21, lab, 14, "fg", 600, "middle", .6 + i * .12))
        return "".join(b), y0 + h

    # ---- cards with their own layout
    def header(self):
        t, m, W, P, b = self.t, self.m, self.W, self.P, []
        size = 84 if m else 116
        y = 40 if m else 52
        b.append(self.kicker(P, y, HELLO, "accent"))
        first, last = NAME.split(" ")
        y += size * (.86 if m else .88)
        b.append(text(P - size * .03, y, first, size, t["fg"], "nr", 500, "", -.035 * size, .12))
        y += size * .86
        b.append(text(P - size * .03, y, last, size, t["fg"], "nr", 500, "", -.035 * size, .2))
        y += 38 if m else 44
        b.append(rect(P, y - 11, 34, 6, t["claret"]) + self.kicker(P + 46, y, ROLE, "fg", 14, delay=.3))
        s, y = para(P, y + (34 if m else 38), TAGLINE, 22 if m else 25, t["fg"], "ni", self.inner if m else 330, 28 if m else 31, 400, .36); b.append(s)
        y += 30 if m else 34
        b.append(self.sans(P, y, " \u00b7 ".join(SKILLS), 14, "muted", 600, delay=.45))
        rose, rh = drawing(V.ride_rose(site.MEMBER, site.CASUAL), 0, 0, 1, "rose")
        rw = self.inner + 20 if m else 420
        rh = rw * 464 / 524
        rx, ry = (P - 10, y + 24) if m else (W - P - rw + 26, 34)
        s, _ = drawing(V.ride_rose(site.MEMBER, site.CASUAL), rx, ry, rw, "rose")
        b.append(f'<g{at("f", .3)}>{s}</g>')
        ky = ry + rh + (24 if m else 22)
        fs = 12.5
        a, c = width("Members", fs, "lf", 600), width("Casual riders", fs, "lf", 600)
        kx = rx + rw / 2 - (a + c + 14 * 2 + 18) / 2
        b.append(rect(kx, ky - 9.5, 10, 10, t["c-member"]) + self.sans(kx + 15, ky, "Members", fs, "fg", 600) + rect(kx + 15 + a + 18, ky - 9.5, 10, 10, t["c-casual"]) + self.sans(kx + 30 + a + 18, ky, "Casual riders", fs, "fg", 600))
        cap = "The area of each wedge is that hour's rides."
        b.append(text(rx + rw / 2, ky + 24, "A month of bike trips around the clock.", 16.5, t["muted"], "ni", 400, "middle", 0, .4, "f"))
        b.append(self.sans(rx + rw / 2, ky + 44, cap, 12.5, "muted", 400, "middle"))
        H = max(ky + 44, y) + (30 if m else 34)
        return self.finish("header", "".join(b), H, BA.ALT["header"], css=rules("editorial", self.theme, ".rose ") + (".rose text{font-size:15px}.rose .rl{font-size:13px}" if m else ""))

    def about(self):
        t, m, P, W, b = self.t, self.m, self.P, self.W, []
        y = 42 if m else 50
        b.append(self.kicker(P, y, "psql \u00b7 about_me"))
        size, lh = (27, 35) if m else (27.5, 38)
        colors = {0: t["fg"], 1: t["claret"], 2: t["accent"]}
        s, clock = typed(QUERY, P, y + (46 if m else 58), lh, size, "ni", colors, t["bg"], W if m else P + 330, 0); b.append(s)
        yq = y + (46 if m else 58) + 2 * lh
        x, top = (P, yq + 28) if m else (P + 330, y + 22)
        w = W - P - x
        kw = 92 if m else 104
        b.append(self.rule(x, top, w))
        yy = top + 1
        for i, (k, v) in enumerate(BA.RECORD):
            d = clock + .1 + i * .07
            fs = 18 if m else 18.5
            lines = wrap(v, fs, w - kw, "nr", 500)
            h = 43 + 23 * (len(lines) - 1)
            if i:
                b.append(rect(x, yy, w, 1, t["line"]))
            b.append(f'<g{at("f", d)}><text x="{n(x)}" y="{n(yy + 27)}" font-size="13" font-weight="600" fill="{t["muted"]}" class="lf">{k}</text>' + "".join(f'<text x="{n(x + kw)}" y="{n(yy + 28 + j * 23)}" font-size="{fs}" font-weight="500" fill="{t["fg"]}" class="nr">{escape(l)}</text>' for j, l in enumerate(lines)) + "</g>")
            yy += h
        b.append(self.rule(x, yy, w) + text(x, yy + 25, "(1 row)", 16, t["muted"], "ni", delay=clock + .7, cls="f"))
        label = "psql query: SELECT * FROM analysts WHERE github = 'kmehul'. Result: " + "; ".join(f"{k}: {v}" for k, v in BA.RECORD)
        return self.finish("about", "".join(b), yy + 25 + (28 if m else 34), label)

    def toolkit(self):
        t, m, P, b = self.t, self.m, self.P, []
        y = 42 if m else 50
        b.append(self.kicker(P, y, "Toolkit") + self.sans(self.W - P, y, "Built with, shipped with", 13, "muted", 600, "end", .05))
        s, y = self.headline(y + (44 if m else 56), "From raw data to dashboards"); b.append(s)
        y += 30
        cols = 2 if m else 4
        cw = self.inner / cols
        for r in range(0, 4, cols):
            k = max(len(TOOLS[r + c][1]) for c in range(cols))
            h = 44 + k * 30 + 16
            b.append(self.rule(P, y, self.inner))
            for c in range(cols):
                head, names = TOOLS[r + c]
                x, d = P + c * cw + (16 if c else 0), .2 + (r + c) * .08
                if c:
                    b.append(rect(P + c * cw, y + 16, 1, h - 26, t["line"]))
                b.append(self.sans(x, y + 31, head, 13.5, "accent", 700, "", d, 0))
                b += [text(x, y + 62 + i * 30, s, 21, t["fg"], "nr", 500, "", -.1, d + .05 + i * .03) for i, s in enumerate(names)]
            y += h
        return self.finish("toolkit", "".join(b), y + (16 if m else 26), "Toolkit. " + ". ".join(f"{h}: " + ", ".join(i) for h, i in TOOLS) + ".")

    def education(self):
        t, m, P, w, b = self.t, self.m, self.P, self.inner, []
        y = 42 if m else 50
        b.append(self.kicker(P, y, "Education"))
        s, y = self.headline(y + (44 if m else 56), "Information systems and IT"); b.append(s)
        # a ruled line of years; each degree sits on it as a heavy bar
        y += 62
        X = lambda yr: P + w * (yr - 2016) / 9
        for i, (s, a, z) in enumerate(reversed(STUDY)):
            col = (t["accent"], t["claret"])[i]
            b.append(text(X(a), y - 20, s, 19, t["fg"], "ni", 500, delay=.4 + i * .25, cls="f") + rect(X(a), y - 12, X(z) - X(a), 12, col, extra=at("gx", .35 + i * .25)))
        b.append(self.rule(P, y, w))
        for yr in range(2016, 2026):
            b.append(rect(X(yr) - (1 if yr == 2025 else 0), y, 1, 7, t["rule"]))
            if yr < 2025:
                b.append(self.sans(X(yr + .5), y + 21, str(yr) if not m else f"\u2019{yr % 100}", 12.5 if not m else 12, "muted", 400, "middle", .3))
        y += 44
        cw = w if m else w / 2
        yb = y
        for i, (when, deg, school, place) in enumerate(EDU):
            x, d = (P, .5 + i * .1) if m else (P + i * cw + (24 if i else 0), .5 + i * .1)
            b.append(self.rule(P, yb, w) if m or i == 0 else rect(P + cw, yb + 18, 1, 118, t["line"]))
            iw = cw - (0 if m else 24)
            b.append(self.sans(x, yb + 33, when, 13, "claret", 700, delay=d, track=.2))
            s, z = para(x, yb + 65, deg, 25 if m else 23.5, t["fg"], "nr", iw, 29, 600, d + .04, -.3); b.append(s)
            s, z = para(x, z + 28, school, 18.5, t["fg"], "ni", iw, 24, 400, d + .08); b.append(s)
            b.append(self.sans(x, z + 25, place, 13.5, "muted", 400, delay=d + .1))
            y = max(y, z + 25)
            if m:
                yb = y + 26
        return self.finish("education", "".join(b), y + (32 if m else 42), BA.ALT["education"])

    @classmethod
    def button(cls, theme, label, primary):
        t = tokens("editorial", theme)
        s, fs = label.upper(), 12.5
        w = round(width(s, fs, "lf", 700, .7) + 26)  # two of these and GitHub's gap fit one line on a phone
        shape = rect(0, 0, w, 40, t["fg"]) if primary else rect(.75, .75, w - 1.5, 38.5, t["bg"], t["fg"], extra=' stroke-width="1.5"')
        return svg(w, 40, shape + f'<text x="{n(w / 2 + .35)}" y="24.6" font-size="{fs}" font-weight="700" letter-spacing=".7" fill="{t["bg"] if primary else t["fg"]}" text-anchor="middle" class="lf">{escape(s)}</text>', label)
