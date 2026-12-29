"""The flow every card shares. Each design paints the pieces its own way.

Desktop cards are two columns (text and numbers left, drawing right); phone cards are one column.
Every piece takes a top edge and returns (svg, bottom edge).
"""
from kit import *  # noqa: F403


class Set:
    design, PD, PM, VIS, GAP = "", 40, 20, 404, 28
    DELAY = .2

    def __init__(self, theme, mobile):
        self.t, self.theme, self.m = tokens(self.design, theme), theme, mobile
        self.W = MOB if mobile else DESK
        self.P = self.PM if mobile else self.PD
        self.inner = self.W - 2 * self.P

    # ---- pieces a design must paint: shell, head, body, stats_row, stats_list, note, tags, drawings
    defs = css = ""

    def finish(self, name, body, H, label, defs="", css=""):
        return svg(self.W, H, self.shell(H, name) + body, label, self.defs + defs, self.css + css)

    def content(self, name):
        spec, label = SPEC[name]
        P, w, b = self.P, self.inner, []
        s, y = self.head(spec); b.append(s)
        draw = getattr(self, "draw_" + name, None)
        extra = getattr(self, "extra_" + name, None)
        top = y + self.lead
        if draw and not self.m:
            lw = w - self.VIS - self.GAP
            s, y = self.body(P, top, lw, spec["body"]); b.append(s)
            s, y = self.stats_list(P, y + self.gap, lw, spec["stats"]); b.append(s)
            if extra:
                s, y = extra(P, y + self.gap2, lw); b.append(s)
            s, y2 = draw(P + lw + self.GAP, top, self.VIS, y - top); b.append(s)
            y = max(y, y2)
        else:
            s, y = self.body(P, top, w, spec["body"]); b.append(s)
            if draw:
                s, y = draw(P, y + self.gap, w, 0); b.append(s)
            s, y = self.stats_row(P, y + self.gap, w, spec["stats"]); b.append(s)
            if extra:
                s, y = extra(P, y + self.gap2, w); b.append(s)
        if spec.get("note"):
            s, y = self.note(P, y + self.gap2, w, spec["note"]); b.append(s)
        s, y = self.tags(P, y + self.gap, w, spec["tags"]); b.append(s)
        return self.finish(name, "".join(b), y + self.foot, label, *self.extras(name))

    def extras(self, name):
        return ("", rules(self.design, self.theme, ".model")) if name in ("imdb", "food") else ("", "")

    def all(self):
        out = {k: getattr(self, k)() for k in ("header", "about", "toolkit", "education")}
        out.update({k: self.content(k) for k in SPEC})
        return out


def model(design, key, mobile):
    """The site's data-model drawing; phones get narrower boxes drawn at full size instead of a shrunken copy."""
    if not mobile:
        return V.model_diagram(design, key)
    small = {"imdb": dict(V.MODELS["imdb"], size=(336, 286), node=(100 if design == "editorial" else 96, 46)),
             "food": dict(V.MODELS["food"], size=(336, 286), boxes={
                 "Business": ("dim", 4, 8, 92, ["Business_SK", "Name", "City", "ZipCode"]), "Date": ("dim", 4, 172, 92, ["Date_SK", "Date", "Month", "Quarter"]),
                 "InspectionViolation": ("fact", 113, 90, 110, ["Business_SK", "Date_SK", "Violation_SK", "Inspection_SK"]),
                 "Inspection": ("fact", 240, 8, 92, ["Inspection_SK", "InspectionType", "TotalScore", "InspectionResult"]),
                 "Violation": ("dim", 240, 172, 92, ["Violation_SK", "ViolationCodes", "ViolationCategory", "ViolationScore"])})}
    keep = V.MODELS
    try:
        V.MODELS = small
        return V.model_diagram(design, key)
    finally:
        V.MODELS = keep


def cut(s, size, face, wght, maxw):
    """Shorten with an ellipsis when a line cannot fit."""
    if width(s, size, face, wght) <= maxw:
        return s
    while width(s + "\u2026", size, face, wght) > maxw:
        s = s[:-1].rstrip()
    return s + "\u2026"


TIMES = [(hhmm, int(hhmm[:2]) + int(hhmm[3:]) / 60) for hhmm in BA.CHECK_TIMES]
EDU = [(when, deg, school, place) for when, deg, school, place in BA.EDU]
STUDY = [("MS", 2022 + 8 / 12, 2024 + 5 / 12), ("B.Tech", 2016 + 6 / 12, 2020 + 5 / 12)]  # Sep 2022 - May 2024, Jul 2016 - May 2020
RIDES = (("Member", 8, "c-member"), ("Casual", 15, "c-casual"))
LEGEND = (("Draining (more departures)", "c-drain"), ("Surplus (more arrivals)", "c-surplus"), ("Lower volume", None))
