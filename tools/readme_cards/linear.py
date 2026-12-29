"""Linear: app panels with a lit top edge, a work list, a command menu, a roadmap."""
from base import *  # noqa: F403

A, B, C, D, E = "#4c8dee", "#e2b340", "#e07b39", "#3aa675", "#7c84f0"
DOT = {"SQL": A, "PostgreSQL": A, "SQL Server": A, "Azure SQL": A, "MySQL": A, "Python": B, "Python (pandas)": B, "pandas": B, "matplotlib": B, "seaborn": B,
       "Alteryx": D, "Talend": D, "E/R Studio": D, "Tableau": C, "Power BI": C, "Google Sheets": E, "GitHub Actions": E, "iTunes API": D, "Gmail SMTP": C}
CHECK = '<circle cx="8" cy="8" r="7" fill="{c}"/><path d="M5 8.2l2.1 2.1L11.2 6" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
ICONS = {"name": V.NAV_ICONS["about"], "role": V.NAV_ICONS["experience"], "based_in": '<path d="M8 14.2s4.7-4.3 4.7-7.7a4.7 4.7 0 0 0-9.4 0c0 3.4 4.7 7.7 4.7 7.7z"/><circle cx="8" cy="6.4" r="1.7"/>',
         "education": V.NAV_ICONS["education"], "stack": '<path d="M8 2.2l6 3-6 3-6-3zM2.4 8.2L8 11l5.6-2.8M2.4 11.2L8 14l5.6-2.8"/>',
         "strengths": '<path d="M8 1.9l5 1.9v3.9c0 3.1-2.1 5.4-5 6.4-2.9-1-5-3.3-5-6.4V3.8z"/><path d="M5.8 7.8l1.6 1.6 2.9-3"/>', "latest": V.NAV_ICONS["projects"]}
NOTE = '<path d="M{a} {b} V{c} L{d} {e} V{f}" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>'


def icon(x, y, body, color, size=16):
    return f'<svg x="{n(x)}" y="{n(y)}" width="{size}" height="{size}" viewBox="0 0 16 16"><g fill="none" stroke="{color}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>'


def music(x, y, s=36, fill="url(#app)", rx=9, ink="#fff"):
    k = s / 36
    return (f'<g transform="translate({n(x)} {n(y)}) scale({k:.3f})"><rect width="36" height="36" rx="{rx}" fill="{fill}"/><path d="M14 25V11l10-2v14" fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/>'
            f'<circle cx="11.6" cy="25" r="2.7" fill="{ink}"/><circle cx="21.6" cy="23" r="2.7" fill="{ink}"/></g>')


def count(k, fs, t):
    """A small count after a label, inside the same text, so the gap holds however wide a browser sets the label."""
    return f'<tspan dx="8" font-size="{fs}" font-weight="400" fill="{t["muted"]}">{k}</tspan>'


class Linear(Set):
    design = "linear"
    lead, gap, gap2, foot = 28, 18, 12, 34

    def __init__(self, *a):
        super().__init__(*a)
        t = self.t
        self.dark = self.theme == "dark"
        self.foot = 24 if self.m else 34
        self.lead = 24 if self.m else 30
        self.defs = (lgrad("edge", [(0, "#828fff", 0), (.5, "#828fff", .95 if self.dark else .8), (1, "#828fff", 0)]) + lgrad("app", [(0, "#7c84f0", 1), (1, "#5e6ad2", 1)], 1, 1)
                     + "".join(lgrad("b" + k, [(0, t[v], .5), (1, t[v], 1)]) for k, v in (("Member", "c-member"), ("Casual", "c-casual")))
                     + f'<pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="8" cy="8" r="1" fill="{t["line"]}"/></pattern>')

    # ---- pieces
    def shell(self, H, name):
        t, W = self.t, self.W
        return rect(.5, .5, W - 1, H - 1, t["surface"], t["line"], 14) + rect(W * .14, 0, W * .72, 1.2, "url(#edge)")

    def box(self, x, y, w, h, fill="tint-soft", rx=10):
        return rect(x + .5, y + .5, w - 1, h - 1, self.t[fill], self.t["line"], rx)

    def status(self, x, y, s, delay=.05):
        return f'<g{at("f", delay)}>{icon(x, y - 12.5, CHECK.format(c=self.t["accent"]), "none")}</g>' + text(x + 24, y, s, 13.5, self.t["accent-ink"], "in", 550, delay=delay, track=-.1)

    def pill(self, right, y, s, delay=.1, strong=False):
        t, w = self.t, width(s, 12.5, "in", 510) + 24
        fill, ink = (mix(t["accent"], t["surface"], 20), t["accent-ink"]) if strong else (t["tint"], t["muted"])
        return f'<g{at("a", delay)}>{rect(right - w + .5, y - 17.5, w - 1, 25, fill, t["line"], 12.5)}<text x="{n(right - w / 2)}" y="{n(y)}" font-size="12.5" font-weight="510" fill="{ink}" text-anchor="middle" class="in">{escape(s)}</text></g>'

    def head(self, spec):
        t, P, b = self.t, self.P, []
        y = 42 if self.m else 50
        b.append(self.status(P, y, spec["eyebrow"]))
        b.append(self.pill(self.W - P, y - .5, "100% VIBE CODED", strong=True) if spec.get("badge") else self.pill(self.W - P, y - .5, spec["date"]))
        size = 25 if self.m else 30
        s, y = para(P, y + (42 if self.m else 47), spec["title"], size, t["fg"], "in", self.inner, size * 1.18, 590, .1, -.022 * size); b.append(s)
        s, y = para(P, y + 27, spec["subtitle"], 16, t["muted"], "in", self.inner, 23, 400, .15, -.15); b.append(s)
        return "".join(b), y + 6

    def body(self, x, top, w, s):
        s, y = para(x, top + 13, s, 15, self.t["soft"], "in", w, 24, 400, .2, -.12)
        return s, y + 6

    def stats_row(self, x, y, w, stats):
        t, gap = self.t, 8 if self.m else 12
        cw, pad, size, ls = (w - 2 * gap) / 3, 12 if self.m else 18, 20 if self.m else 28, 11.5 if self.m else 13
        labs = [wrap(l, ls, cw - 2 * pad + 6, "in") for _, l in stats]
        h, b = pad + size + 8 + max(map(len, labs)) * (ls + 4) + pad - 4, []
        for i, ((fig, _), lab) in enumerate(zip(stats, labs)):
            cx, d = x + i * (cw + gap), .35 + i * .06
            b.append(f'<g{at("a", d)}>{self.box(cx, y, cw, h)}<text x="{n(cx + pad)}" y="{n(y + pad + size * .82)}" font-size="{size}" font-weight="590" letter-spacing="{-.03 * size:.2f}" fill="{t["fg"]}" class="in">{fig}</text>'
                     + "".join(f'<text x="{n(cx + pad)}" y="{n(y + pad + size + 8 + ls * .8 + j * (ls + 4))}" font-size="{ls}" fill="{t["muted"]}" class="in">{escape(l)}</text>' for j, l in enumerate(lab)) + "</g>")
        return "".join(b), y + h

    def stats_list(self, x, y, w, stats):
        t, rh = self.t, 46
        b = [f'<g{at("a", .35)}>{self.box(x, y, w, rh * len(stats))}</g>']
        for i, (fig, lab) in enumerate(stats):
            yy, d = y + i * rh, .4 + i * .06
            if i:
                b.append(line(x + 1, yy, x + w - 1, yy, t["line"]))
            b.append(text(x + 16, yy + 28, lab, 14, t["muted"], "in", delay=d, track=-.1) + text(x + w - 16, yy + 30, fig, 20, t["fg"], "in", 590, "end", -.5, d))
        return "".join(b), y + rh * len(stats)

    def note(self, x, y, w, s):
        lines = wrap(s, 14, w - 36, "in")
        h = 32 + 21 * len(lines) - 5
        return (f'<g{at("a", .5)}>{self.box(x, y, w, h)}' + "".join(f'<text x="{n(x + 18)}" y="{n(y + 27 + i * 21)}" font-size="14" fill="{self.t["soft"]}" letter-spacing="-.1" class="in">{escape(l)}</text>' for i, l in enumerate(lines)) + "</g>"), y + h

    def tag(self, x, y, s, delay, h=26, fs=12.5):
        t, w = self.t, width(s, fs, "in", 510) + 34
        return (f'<g{at("a", delay)}>{rect(x + .5, y + .5, w - 1, h - 1, t["tint"], t["line"], h / 2 - .5)}<circle cx="{n(x + 14)}" cy="{n(y + h / 2)}" r="4" fill="{DOT.get(s, E)}"/>'
                f'<text x="{n(x + 24)}" y="{n(y + h / 2 + fs * .36)}" font-size="{fs}" font-weight="510" fill="{t["soft"]}" class="in">{escape(s)}</text></g>'), w

    def tags(self, x, y, w, names, delay=.6, **k):
        out, cx, h = [], x, k.get("h", 26)
        for i, s in enumerate(names):
            g, tw = self.tag(cx, y, s, delay + i * .04, **k)
            if cx > x and cx + tw > x + w:
                cx, y = x, y + h + 8
                g, tw = self.tag(cx, y, s, delay + i * .04, **k)
            out.append(g)
            cx += tw + 7
        return "".join(out), y + h

    # ---- drawings
    def draw_citibike(self, x, y, w, minh):
        t, b = self.t, []
        lx, ly, rows = x + 16, y + 47, []
        for lab, col in LEGEND:
            lw = width(lab, 12, "in") + 15
            if lx > x + 16 and lx + lw > x + w - 10:
                lx, ly = x + 16, ly + 19
            rows.append((f'<circle cx="{n(lx + 4)}" cy="{n(ly - 4)}" r="4" fill="{t[col]}"/>' if col else f'<circle cx="{n(lx + 4)}" cy="{n(ly - 4)}" r="3.2" fill="none" stroke="{t["c-axis"]}" stroke-width="1.2"/>')
                        + f'<text x="{n(lx + 14)}" y="{n(ly)}" font-size="12" fill="{t["muted"]}" class="in">{lab}</text>')
            lx += lw + 14
        hh = ly - y + 14
        h = max(minh, hh + w * 1.02)
        b.append(f'<clipPath id="mapc"><rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(w - 1)}" height="{n(h - 1)}" rx="10"/></clipPath><g clip-path="url(#mapc)">{rect(x, y, w, h, t["tint-soft"])}{move(x, y + hh, city_map("linear", t, w, h - hh, "in", 550, True))}</g>')
        b.append(rect(x + .5, y + .5, w - 1, h - 1, "none", t["line"], 10) + line(x + 1, y + hh, x + w - 1, y + hh, t["line"]))
        b.append(f'<text x="{n(x + 16)}" y="{n(y + 26)}" font-size="13.5" font-weight="550" fill="{t["fg"]}" class="in">Net bike flow per day</text>' + "".join(rows))
        return f'<g{at("f", .3)}>{"".join(b)}</g>', y + h

    def extra_citibike(self, x, y, w):
        t, b, pad = self.t, [], 16
        b.append(text(x + pad, y + 27, "Average ride length", 13.5, t["fg"], "in", 550, delay=.45) + text(x + pad, y + 46, "Members commute; casual riders linger.", 12.5, t["muted"], "in", delay=.48))
        x0, full = x + pad + 58, w - 2 * pad - 58 - 48
        for i, (who, mins, col) in enumerate(RIDES):
            yy = y + 74 + i * 27
            b.append(text(x + pad, yy + 4, who, 13, t["soft"], "in", delay=.5))
            b.append(rect(x0, yy - 5, full, 10, t["tint-hover"], rx=5) + rect(x0, yy - 5, full * mins / 15, 10, f"url(#b{who})", rx=5, extra=at("gx", .6 + i * .12)))
            b.append(text(x + w - pad, yy + 4, f"{mins} min", 13, t["fg"], "in", 590, "end", delay=1 + i * .12))
        h = 74 + 27 + 24 + 38
        b.append(line(x + 1, y + h - 40, x + w - 1, y + h - 40, t["line"]) + text(x + pad, y + h - 15, "Busiest station", 13, t["muted"], "in", delay=.6) + text(x + w - pad, y + h - 15, "Grove St PATH", 13.5, t["fg"], "in", 550, "end", delay=.6))
        return f'<g{at("a", .4)}>{self.box(x, y, w, h)}</g>' + "".join(b), y + h

    def diagram(self, key, x, y, w, minh):
        pad = 0 if self.m else 10
        s, dh = drawing(model("linear", key, self.m), x + pad, 0, w - 2 * pad, "model")
        h = max(minh, dh + 2 * max(pad, 8))
        s = s.replace('y="0"', f'y="{n(y + (h - dh) / 2)}"', 1)
        return f'<g{at("a", .3)}>{rect(x + .5, y + .5, w - 1, h - 1, self.t["side"], self.t["line"], 10)}{rect(x + 1, y + 1, w - 2, h - 2, "url(#dots)", rx=10)}{s}</g>', y + h

    draw_imdb = lambda self, *a: self.diagram("imdb", *a)
    draw_food = lambda self, *a: self.diagram("food", *a)

    def extras(self, name):
        if name not in ("imdb", "food"):
            return "", ""
        return "", ".model text{font-family:IN,Inter,sans-serif}" + rules("linear", self.theme, ".model") + (".model .name{font-size:9.6px;letter-spacing:-.025em}.model .kind{font-size:8.5px}.model .col{font-size:8.8px}" if self.m else "")

    def draw_tracker(self, x, y, w, minh):
        t = self.t
        stack = "".join(f'<g{at("a", .3)}>{rect(x + 10 * k + .5, y + 71 - 62 + 9 * k, w - 20 * k - 1, 62, t["surface-2"], t["line"], 12, chr(32) + f"opacity=\"{o}\"")}</g>' for k, o in ((2, .45), (1, .75)))
        note = (f'<g{at("a", .35)}>{rect(x + .5, y + .5, w - 1, 71, t["surface-2"], t["line"], 12)}{music(x + 16, y + 18)}'
                f'<text x="{n(x + 66)}" y="{n(y + 32)}" font-size="14" font-weight="590" fill="{t["fg"]}" class="in">New release</text><text x="{n(x + 66)}" y="{n(y + 52)}" font-size="13" fill="{t["muted"]}" class="in">Out now on Apple Music</text>'
                f'<text x="{n(x + w - 16)}" y="{n(y + 32)}" font-size="12" fill="{t["muted"]}" text-anchor="end" class="in">Gmail \u00b7 now</text><circle cx="{n(x + w - 20)}" cy="{n(y + 48)}" r="4" fill="{t["accent"]}"/></g>')
        y0, h = y + 104, max(minh - 104, 150)
        b = [f'<g{at("a", .45)}>{self.box(x, y0, w, h)}</g>', text(x + 16, y0 + 28, "Checks daily, IST", 13.5, t["fg"], "in", 550, delay=.5)]
        ax, aw, ay = x + 26, w - 52, y0 + (h + 14) / 2
        b.append(rect(x + 1, ay - 21, w - 2, 42, t["tint-soft"]) + line(x + 1, ay - 21, x + w - 1, ay - 21, t["line-faint"]) + line(x + 1, ay + 21, x + w - 1, ay + 21, t["line-faint"]))
        for i in range(25):
            gx = ax + aw * i / 24
            b.append(line(gx, ay - (21 if i % 6 == 0 else 4), gx, ay + (21 if i % 6 == 0 else 4), t["line"], 1.2))
        b.append(line(ax, ay, ax + aw, ay, t["c-axis"], 1.4, ' opacity=".55"'))
        for i, (lab, hr) in enumerate(TIMES):
            cx, d = ax + aw * hr / 24, .7 + i * .12
            b.append(f'<g{at("f", d)}><circle cx="{n(cx)}" cy="{n(ay)}" r="12" fill="{t["accent"]}" opacity=".22"/><circle cx="{n(cx)}" cy="{n(ay)}" r="6" fill="{t["accent"]}" stroke="{t["surface"]}" stroke-width="2"/></g>')
            b.append(text(max(cx, x + 33), ay + 41, lab, 13, t["fg"], "in", 550, "middle", delay=d, extra=' font-variant-numeric="tabular-nums"'))
        return stack + note + "".join(b), y0 + h

    # ---- cards with their own layout
    def finish(self, name, body, H, label, defs="", css=""):
        return svg(self.W, H, self.shell(H, name) + body, label, self.defs + defs, self.css + css)

    def header(self):
        t, W, m, b = self.t, self.W, self.m, []
        H, cx = (520, W / 2) if m else (548, W / 2)
        glow = .5 if self.dark else .26
        defs = (f'<clipPath id="hc"><rect width="{W}" height="{H}" rx="14"/></clipPath><radialGradient id="g1" cx=".5" cy="0" r=".62" gradientTransform="translate(0 -.03) scale(1 .62)"><stop offset="0" stop-color="#5e6ad2" stop-opacity="{glow}"/><stop offset="1" stop-color="#5e6ad2" stop-opacity="0"/></radialGradient>'
                f'<radialGradient id="g2" cx=".5" cy=".62" r=".5" gradientTransform="translate(0 .2) scale(1 .68)"><stop offset="0" stop-color="#5e6ad2" stop-opacity="{glow * .55}"/><stop offset="1" stop-color="#5e6ad2" stop-opacity="0"/></radialGradient>'
                f'<radialGradient id="gm" cx=".5" cy=".24" r=".5"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient><mask id="gmask"><rect width="{W}" height="{H}" fill="url(#gm)"/></mask>'
                f'<pattern id="grid" width="56" height="56" x="{W / 2}" patternUnits="userSpaceOnUse"><path d="M56 0H0V56" fill="none" stroke="{t["line"]}"/></pattern>' + lgrad("fade", [(0, t["bg"], 0), (1, t["bg"], .96)], 0, 1))
        b.append(f'<g clip-path="url(#hc)">{rect(0, 0, W, H, t["bg"])}{rect(0, 0, W, H, "url(#grid)", extra=chr(32) + "mask=\"url(#gmask)\"")}{rect(0, 0, W, H, "url(#g1)")}{rect(0, 0, W, H, "url(#g2)")}')
        pw = width(HELLO, 13, "in", 510) + 28
        y = 34 if m else 44
        b.append(f'<g{at("a", .1)}>{rect(cx - pw / 2 + .5, y + .5, pw - 1, 27, t["tint"], t["line"], 14)}<text x="{n(cx)}" y="{y + 18.5}" font-size="13" font-weight="510" fill="{t["accent-ink"]}" text-anchor="middle" class="in">{escape(HELLO)}</text></g>')
        size = 48 if m else 72
        y += 28 + size + (4 if m else 0)
        b.append(text(cx, y, NAME, size, t["fg"], "in", 550, "middle", -.034 * size, .18))
        y += 36 if m else 42
        b.append(text(cx, y, ROLE, 24 if m else 28, t["muted"], "in", 510, "middle", -.6, .28))
        s, y = para(cx, y + (32 if m else 34), TAGLINE, 16 if m else 17.5, t["soft"], "in", W - 60, 23, 400, .36, -.2, "middle"); b.append(s)
        y += 20
        fs, gap = (11.5, 6) if m else (12.5, 8)
        ws = [width(s, fs, "in", 510) + 34 for s in SKILLS]
        x = cx - (sum(ws) + gap * 3) / 2
        for i, s in enumerate(SKILLS):
            b.append(self.tag(x, y, s, .44 + i * .05, fs=fs)[0])
            x += ws[i] + gap
        b.append(self.window(18 if m else 60, y + (56 if m else 62), W - (36 if m else 120), H))
        b.append(rect(0, H - 90, W, 90, "url(#fade)") + "</g>")
        return svg(W, H, "".join(b) + rect(.5, .5, W - 1, H - 1, "none", t["line"], 14), BA.ALT["header"], self.defs + defs)

    def window(self, x, y, w, H):
        t, m, h = self.t, self.m, H - y + 20
        b = [rect(x + .5, y + .5, w - 1, h, t["surface"], t["line"], 12), rect(x + w * .1, y, w * .8, 1.2, "url(#edge)")]
        side = 0 if m else 172
        if side:
            b.append(f'<path d="M{x + 1} {y + 13}a12 12 0 0 1 12 -12H{x + side}V{y + h}H{x + 1}Z" fill="{t["side"]}"/>' + line(x + side, y + 1, x + side, y + h, t["line"]))
            b.append(rect(x + 16, y + 14, 22, 22, t["accent"], rx=6) + f'<text x="{x + 27}" y="{y + 28.6}" font-size="9.5" font-weight="600" fill="#fff" text-anchor="middle" class="in">KM</text><text x="{x + 47}" y="{y + 29.5}" font-size="13" font-weight="590" fill="{t["fg"]}" class="in">{NAME}</text>')
            for i, (sid, lab) in enumerate((("about", "About"), ("experience", "Experience"), ("projects", "Projects"), ("skills", "Skills"), ("education", "Education"))):
                yy = y + 50 + i * 30
                if sid == "projects":
                    b.append(rect(x + 8, yy, side - 16, 28, t["tint-hover"], rx=6))
                ink = t["fg"] if sid == "projects" else t["muted"]
                b.append(icon(x + 17, yy + 6.5, V.NAV_ICONS[sid], ink, 15) + f'<text x="{x + 42}" y="{yy + 18.6}" font-size="13" fill="{ink}" class="in">{lab}</text>')
        mx, mw = x + side, w - side
        total = sum(len(i) for _, i in V.WORK)
        nw = width(NAME, 13, "in")
        b.append(f'<text x="{n(mx + 18)}" y="{n(y + 28)}" font-size="13" fill="{t["muted"]}" class="in">{NAME}</text><text x="{n(mx + 26 + nw)}" y="{n(y + 28)}" font-size="13" fill="{t["muted"]}" class="in">\u203a</text>'
                 f'<text x="{n(mx + 40 + nw)}" y="{n(y + 28)}" font-size="13" font-weight="550" fill="{t["fg"]}" class="in">All work{count(total, 12, t)}</text>')
        yy, k = y + 46, 0
        for group, items in V.WORK:
            b.append(rect(mx + .5, yy, mw - 1.5, 32, t["tint-soft"]) + line(mx + 1, yy, mx + mw - 1, yy, t["line-faint"]) + line(mx + 1, yy + 32, mx + mw - 1, yy + 32, t["line-faint"])
                     + f'<text x="{n(mx + 18)}" y="{n(yy + 20.5)}" font-size="12.5" font-weight="510" fill="{t["soft"]}" class="in">{group}{count(len(items), 12, t)}</text>')
            yy += 32
            for _, ttl, tags, when in items:
                if yy > H:
                    break
                d = .55 + k * .07
                k += 1
                right = mx + mw - 18
                g = icon(mx + 18, yy + 12.5, CHECK.format(c=t["accent"]), "none")
                if not m:
                    g += f'<text x="{n(right)}" y="{n(yy + 25.5)}" font-size="12.5" fill="{t["muted"]}" text-anchor="end" class="in">{when}</text>'
                    right -= 72
                    need = width(ttl, 13.5, "in") + mx + 58  # tags give way to the title
                    for c, s in reversed(tags):
                        tw = width(s, 11.5, "in") + 28
                        if right - tw < need:
                            break
                        right -= tw
                        g += rect(right + .5, yy + 9.5, tw - 1, 22, "none", t["line"], 11) + f'<circle cx="{n(right + 12)}" cy="{n(yy + 20.5)}" r="3.6" fill="{dict(a=A, b=B, c=C, d=D, e=E)[c]}"/><text x="{n(right + 20)}" y="{n(yy + 24.6)}" font-size="11.5" fill="{t["muted"]}" class="in">{s}</text>'
                        right -= 6
                g += f'<text x="{n(mx + 46)}" y="{n(yy + 25.6)}" font-size="13.5" fill="{t["fg"]}" class="in">{escape(cut(ttl, 13.5, "in", 400, right - mx - 52))}</text>'
                b.append(f'<g{at("a", d)}>{g}</g>')
                yy += 41
        return f'<g{at("a", .5)}>{"".join(b)}</g>'

    def about(self):
        t, m, W, P, b = self.t, self.m, self.W, self.P, []
        top = 46
        b.append(line(1, top, W - 1, top, t["line"]) + icon(P, 15, '<path d="M3 4.6l3 3-3 3M8 11h5"/>', t["muted"]) + f'<text x="{P + 25}" y="28.5" font-size="13" font-weight="510" fill="{t["fg"]}" class="in">psql \u00b7 about_me</text>')
        size, lh = (15, 25) if m else (17, 28)
        q = [("SELECT * FROM analysts", 0)]
        colors = {0: t["fg"], 1: t["accent-ink"], 2: B if self.dark else "#946200"}
        y = top + 36
        s, clock = typed(QUERY, P + 4, y, lh, size, "gm", colors, t["surface"], W); b.append(s)
        y += 2 * lh
        cw = width("WHERE github = 'kmehul';", size, "gm", 500)
        b.append(f'<rect x="{n(P + 8 + cw)}" y="{n(y - size + 1)}" width="2" height="{size + 4}" rx="1" fill="{t["accent-ink"]}" style="animation:fade .01s {clock:.2f}s both,blink 1.1s step-end {clock:.2f}s infinite"/>')
        y += 26
        b.append(line(1, y, W - 1, y, t["line"]))
        rh, kx = 44, P + 28
        vx = P + (122 if m else 156)
        for i, (k, v) in enumerate(BA.RECORD):
            d = clock + .1 + i * .07
            lines = wrap(v, 14.5 if not m else 14, W - P - vx, "in", 510)
            h = rh + 20 * (len(lines) - 1)
            if i == 0:
                y += 8
                b.append(rect(P - 12, y, W - 2 * P + 24, h, t["tint"], rx=8, extra=at("f", d)))
            g = icon(P, y + 14, ICONS[k], t["accent-ink"] if i == 0 else t["muted"]) + f'<text x="{kx}" y="{n(y + 26.5)}" font-size="12.5" fill="{t["muted"]}" class="gm">{k}</text>'
            g += "".join(f'<text x="{vx}" y="{n(y + 27 + j * 20)}" font-size="{14 if m else 14.5}" font-weight="510" fill="{t["fg"]}" letter-spacing="-.1" class="in">{escape(l)}</text>' for j, l in enumerate(lines))
            b.append(f'<g{at("f", d)}>{g}</g>')
            y += h
        y += 8
        b.append(line(1, y, W - 1, y, t["line"]) + text(P, y + 26, "(1 row)", 12.5, t["muted"], "gm", delay=clock + .7, cls="f"))
        label = "psql query: SELECT * FROM analysts WHERE github = 'kmehul'. Result: " + "; ".join(f"{k}: {v}" for k, v in BA.RECORD)
        return self.finish("about", "".join(b), y + 42, label)

    def toolkit(self):
        t, m, P, b = self.t, self.m, self.P, []
        y = 42 if m else 50
        b.append(self.status(P, y, "Toolkit") + self.pill(self.W - P, y - .5, "Built with, shipped with"))
        size = 25 if m else 30
        s, y = para(P, y + (42 if m else 47), "From raw data to dashboards", size, t["fg"], "in", self.inner, size * 1.18, 590, .1, -.022 * size); b.append(s)
        y += 26
        cols, gap = (1, 12) if m else (2, 14)
        cw = (self.inner - gap * (cols - 1)) / cols
        for r in range(0, 4, cols):
            made = []
            for c in range(cols):
                head, names = TOOLS[r + c]
                x, d = P + c * (cw + gap), .2 + (r + c) * .08
                s, yb = self.tags(x + 16, y + 56, cw - 28, names, d + .1, h=30, fs=13)
                made.append((x, d, head, len(names), s, yb))
            h = max(z[5] for z in made) - y + 18
            for x, d, head, k, s, _ in made:
                b.append(f'<g{at("a", d)}>{self.box(x, y, cw, h)}<path d="M{n(x + 1)} {n(y + 40)}V{n(y + 11)}a10 10 0 0 1 10 -10H{n(x + cw - 11)}a10 10 0 0 1 10 10V{n(y + 40)}Z" fill="{t["tint"]}"/>{line(x + 1, y + 40, x + cw - 1, y + 40, t["line"])}'
                         f'<text x="{n(x + 16)}" y="{n(y + 25.5)}" font-size="13.5" font-weight="550" fill="{t["fg"]}" class="in">{escape(head)}{count(k, 12.5, t)}</text></g>{s}')
            y += h + gap
        return self.finish("toolkit", "".join(b), y - gap + self.foot, "Toolkit. " + ". ".join(f"{h}: " + ", ".join(i) for h, i in TOOLS) + ".")

    def education(self):
        t, m, P, W, b = self.t, self.m, self.P, self.W, []
        y = 42 if m else 50
        b.append(self.status(P, y, "Education"))
        size = 25 if m else 30
        s, y = para(P, y + (42 if m else 47), "Information systems and IT", size, t["fg"], "in", self.inner, size * 1.18, 590, .1, -.022 * size); b.append(s)
        y += 26
        # roadmap: one bar per degree on a year axis
        x0, w, rows, lab = P, self.inner, 46, 30
        h = lab + rows * 2 + 14
        gx, gw = x0 + 14, w - 28
        X = lambda yr: gx + gw * (yr - 2016) / 9
        b.append(f'<g{at("a", .2)}>{self.box(x0, y, w, h)}</g>')
        for yr in range(2016, 2026):
            if yr < 2025:
                b.append(text(X(yr) + (5 if not m else 3), y + 20, str(yr) if not m else f"\u2019{yr % 100}", 12 if not m else 11.5, t["muted"], "in", delay=.25, cls="f"))
            if 2016 < yr < 2025:
                b.append(line(X(yr), y + 1, X(yr), y + h - 1, t["line"], 1, ' stroke-dasharray="2 4"' ))
        b.append(line(x0 + 1, y + lab, x0 + w - 1, y + lab, t["line"]))
        for i, (s, a, z) in enumerate(reversed(STUDY)):
            yy, col = y + lab + 14 + i * rows, (t["c-surplus"], t["accent"])[i]
            bw = X(z) - X(a)
            b.append(f'<g{at("gx", .4 + i * .25)}>{rect(X(a), yy, bw, 30, mix(col, t["surface"], 26 if self.dark else 18), mix(col, t["surface"], 75), 7)}</g>' + rect(X(a) + 9, yy + 9.5, 11, 11, col, rx=2.6, extra=' transform="rotate(45 %s %s)"' % (n(X(a) + 14.5), n(yy + 15)))
                     + text(X(a) + 29, yy + 19.8, s, 13, t["fg"], "in", 550, delay=.6 + i * .25, cls="f"))
        y += h + (34 if m else 38)
        cw = w if m else (w - 32) / 2
        yb = y
        for i, (when, deg, school, place) in enumerate(EDU):
            x, yy, d = (P, y, .5 + i * .1) if m else (P + i * (cw + 32), yb, .5 + i * .1)
            b.append(text(x, yy, when, 13, t["accent-ink"], "in", 510, delay=d))
            s, z = para(x, yy + 27, deg, 19, t["fg"], "in", cw, 24, 590, d + .04, -.35); b.append(s)
            s, z = para(x, z + 24, school, 15, t["soft"], "in", cw, 21, 400, d + .08, -.1); b.append(s)
            b.append(text(x, z + 22, place, 13, t["muted"], "in", delay=d + .1))
            y = max(y, z + 22) + (36 if m and i == 0 else 0)
        return self.finish("education", "".join(b), y + 6 + self.foot, BA.ALT["education"])

    @classmethod
    def button(cls, theme, label, primary):
        t = tokens("linear", theme)
        w = round(width(label, 15, "in", 550) + 42)
        fill, ink, edge = (t["btn"], t["btn-fg"], "") if primary else (t["tint"], t["fg"], t["line"])
        return svg(w, 40, rect(.5, .5, w - 1, 39, fill, edge or fill, 19.5) + f'<text x="{n(w / 2)}" y="25.3" font-size="15" font-weight="550" letter-spacing="-.15" fill="{ink}" text-anchor="middle" class="in">{escape(label)}</text>', label)
