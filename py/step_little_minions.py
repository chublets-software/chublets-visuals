"""Five graphics for the CAA 2026 paper "Making the Little Minions visible".

Reads: data/raw/open-archaeo/open-archaeo.csv, data/raw/chublets-wikibase-demo/data/csv/{entities,statements}.csv
Produces: img/lm-timeline, lm-places, lm-four-forms, lm-semantics, lm-how-to (.svg / .png)

Numbers are counted from the vendored snapshot (data/raw/SNAPSHOT.md), not typed in.
Runnable standalone: `python py/step_little_minions.py`
"""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_graphics as g  # noqa: E402
from visuals_utils import (  # noqa: E402
    CATEGORY_COLORS, CHUBLETS_GOLD, CHUBLETS_PURPLE, DATA_RAW, INK, MUTED,
)

AMBER = g.SEM["propmeta"]
SOFTWARE_CATEGORIES = ("Packages and libraries", "Standalone software", "Scripts")
PURPLE, GOLD = CHUBLETS_PURPLE, CHUBLETS_GOLD
TEAL, SLATE = CATEGORY_COLORS[2], CATEGORY_COLORS[4]


# ---------------------------------------------------------------- data
def facts() -> dict:
    rows = list(csv.DictReader(open(DATA_RAW / "open-archaeo" / "open-archaeo.csv", encoding="utf-8")))
    cats = Counter(r["category"] for r in rows)
    alligator = next(r for r in rows if r["item_name"] == "Alligator")
    d = DATA_RAW / "chublets-wikibase-demo" / "data" / "csv"
    ents = list(csv.DictReader(open(d / "entities.csv", encoding="utf-8")))
    items = {e["id"] for e in ents if e["kind"] == "item"}
    inst, repo = defaultdict(set), set()
    for s in csv.DictReader(open(d / "statements.csv", encoding="utf-8")):
        if s["subject"] in items:
            if s["property"] == "P2":
                inst[s["subject"]].add(s["value"])
            elif s["property"] == "P125":
                repo.add(s["subject"])
    chublets = {i for i in items if "Q106" in inst[i]}
    return {
        "entries": len(rows),
        "software": sum(cats[c] for c in SOFTWARE_CATEGORIES),
        "cats": {c: cats[c] for c in SOFTWARE_CATEGORIES},
        "other": len(rows) - sum(cats[c] for c in SOFTWARE_CATEGORIES),
        "items": len(items),
        "chublets": len(chublets),
        "with_repo": len(chublets & repo),
        "alligator": alligator,
    }


# ---------------------------------------------------------------- helpers
def box(cv, x, y, w, h, title, lines, color, fill="#ffffff", size=13.5, title_size=16):
    cv.add(g.rect(x, y, w, h, fill=fill, stroke=color, sw=2.4, rx=12), x, y, x + w, y + h)
    cv.add(g.text(x + 16, y + 28, title, title_size, bold=True, fill=color), x, y, x + w, y + h)
    yy = y + 52
    for ln in lines:
        for part in g.wrap(ln, size, w - 32):
            cv.add(g.text(x + 16, yy, part, size, fill=INK), x, y, x + w, y + h)
            yy += size * 1.45
        yy += 3
    return yy


def height_for(w, lines, size=13.5):
    n = sum(len(g.wrap(ln, size, w - 32)) for ln in lines)
    return 52 + n * size * 1.45 + 3 * len(lines) + 14


def arrow(cv, x1, y1, x2, y2, color=MUTED, sw=3):
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    cv.add(g.line([(x1, y1), (x2 - ux * 10, y2 - uy * 10)], color, sw) + g.arrowhead(x2, y2, ux, uy, 13, color),
           min(x1, x2) - 6, min(y1, y2) - 6, max(x1, x2) + 6, max(y1, y2) + 6)


def chip(cv, x, y, label, fill=AMBER, color=INK, size=12.5, stroke="none"):
    svg, w = g.chip(x, y, label, size, fill=fill, stroke=stroke, color=color, h=size + 10, bold=True)
    cv.add(svg, x, y, x + w, y + size + 10)
    return w


# ---------------------------------------------------------------- 1 timeline
def timeline() -> g.Canvas:
    cv = g.Canvas()
    x0, x1, y = 40, 1140, 250
    years = list(range(2018, 2027))
    px = lambda yr: x0 + (yr - 2018) / 8 * (x1 - x0 - 120)
    cv.add(g.line([(x0 - 20, y), (x1, y)], PURPLE, 5) + g.arrowhead(x1 + 6, y, 1, 0, 16, PURPLE), x0 - 20, y - 8, x1 + 8, y + 8)
    for yr in years:
        cv.add(g.line([(px(yr), y - 8), (px(yr), y + 8)], PURPLE, 3), px(yr) - 2, y - 8, px(yr) + 2, y + 8)
        cv.add(g.text(px(yr), y + 34, str(yr), 15, bold=True, fill=PURPLE, anchor="middle"), px(yr) - 20, y + 18, px(yr) + 20, y + 40)
    W = 270

    def event(xv, up, title, body, col, bx=None, w=None, extra=()):
        w = w or W
        h = height_for(w, [body])
        if bx is None:
            bx = min(max(xv - 40, x0 - 30), x1 - w + 10)
        by = y - 60 - h if up else y + 70
        box(cv, bx, by, w, h, title, [body], col)
        for xe in extra:
            cv.add(g.line([(xe, y), (xe, by)], col, 2.6, dash="2 5"), xe - 2, y, xe + 2, by)
            cv.add(f'<circle cx="{g.f(xe)}" cy="{g.f(y)}" r="6.5" fill="{col}"/>', xe - 7, y - 7, xe + 7, y + 7)
        ya, yb = (by + h, y) if up else (y, by)
        ax = min(max(xv, bx + 16), bx + w - 16)   # where the leader meets the box
        if abs(ax - xv) < 1:
            cv.add(g.line([(xv, ya), (xv, yb)], col, 2.6, dash="2 5"), xv - 2, ya, xv + 2, yb)
        else:
            ym = y - 34 if up else y + 34
            cv.add(g.line([(xv, y), (xv, ym), (ax, ym), (ax, ya if up else yb)], col, 2.6, dash="2 5"), min(xv, ax) - 2, min(ym, ya, yb), max(xv, ax) + 2, max(ym, ya, yb))
        cv.add(f'<circle cx="{g.f(xv)}" cy="{g.f(y)}" r="9" fill="{col}"/>', xv - 9, y - 9, xv + 9, y + 9)
        return bx, by, h

    bxo = px(2018.95) - 40
    event(px(2018.95), True, "December 2018: open-archaeo",
          "The first commit of the community inventory of open archaeological software, started by Batist.", TEAL, bx=bxo)
    event(px(2019.85), True, "November 2019: the HSO",
          "The first commit of the Hungry Squirrels Ontology, for little minions, linked pipes and data dragons; version 0.1 is archived on Zenodo.", PURPLE, bx=bxo + W + 24)
    event(px(2026), True, "CAA 2026, Vienna", "The Little Minions session runs again; chublets.software is presented.", PURPLE)
    Wb = 250
    W1 = 330
    bx1, by1, h1 = event(px(2018.5), False, "2018 and 2019: Java, EAA, CAA-UK, CAA",
                         "Alligator starts in July 2018 as a Java web application. It is first shown at the EAA in Barcelona in September 2018, then at CAA-UK in Edinburgh in October, and is presented in the first Little Minions session at CAA 2019.",
                         GOLD, bx=x0 - 30, w=W1, extra=(px(2018.68), px(2018.82), px(2019)))
    bx2, by2, h2 = event(px(2021.35), False, "2021: R workflow",
                         "The correspondence analysis that feeds Alligator is added as an R workflow, alligator-ca.", GOLD, bx=px(2021.35) - 125 + 70, w=Wb)
    bx3, by3, h3 = event(px(2026.65), False, "2026: Python and four forms",
                         "Alligator is ported to Python in the Alpaka framework, and its records exist in four forms.", GOLD, bx=x1 - Wb + 10, w=Wb)
    for (ba, wa, ha), (bb, hb) in (((bx1, W1, h1), (bx2, h2)), ((bx2, Wb, h2), (bx3, h3))):
        ya = y + 70 + min(ha, hb) / 2
        arrow(cv, ba + wa + 6, ya, bb - 6, ya, GOLD, 3.5)
    return cv


# ---------------------------------------------------------------- 2 places
def places(F) -> g.Canvas:
    cv = g.Canvas()
    w, gap = 340, 40
    cols = [
        ("Wikidata", PURPLE,
         ["The public knowledge base. Holds the community's item for a tool, such as Alligator, and is the place others link to.",
          "Open to everyone, edited by anyone."], "Q74004218"),
        ("Federation Wikibase", GOLD,
         ["chublets-wikibase.de, a temporary Wikibase of the federation that takes over the chublets model and the items.",
          "Editable, linked to Wikidata items by federation."], "Q811"),
        ("wikibase-static", TEAL,
         ["A read-only copy of the same data as static pages, served from GitHub Pages, with a query editor that runs in the browser.",
          "Needs no server."], "chb:Q359"),
    ]
    h = max(height_for(w, ls) for _, _, ls, _ in cols) + 40
    top = 150
    cx = 3 * w + 2 * gap
    root_w = 520
    rx = (cx - root_w) / 2
    box(cv, rx, 0, root_w, 80, "chublets output",
        ["Records of little minions with their sources, built from the open-archaeo list."], PURPLE, fill="#f6f1f9")
    for i, (t, col, ls, ident) in enumerate(cols):
        bx = i * (w + gap)
        box(cv, bx, top, w, h, t, ls, col)
        arrow(cv, rx + root_w * (0.2 + 0.3 * i), 80, bx + w / 2, top - 3, col, 3)
        label = f"Alligator: {ident}"
        chip(cv, bx + 16, top + h - 38, label)
    return cv


# ---------------------------------------------------------------- 3 four forms
def panel(cv, x, y, w, h, title, col):
    box(cv, x, y, w, h, title, [], col)


def kv(cv, x, y, key, val, col, w, kw=118, size=12.5):
    cv.add(g.text(x, y, key, 12, bold=True, fill=col), x, y - 12, x + kw, y + 4)
    shown = val
    while g.text_w(shown, size) > w - kw - 14 and len(shown) > 4:
        shown = shown[:-2]
    if shown != val:
        shown = shown.rstrip() + "..."
    cv.add(g.text(x + kw, y, shown, size, fill=INK), x + kw, y - 12, x + w, y + 4)


def four_forms(F) -> g.Canvas:
    a = F["alligator"]
    cv = g.Canvas()
    w, gap, h = 430, 70, 330
    xs, ys = (0, w + gap), (0, h + gap)
    # 1 open-archaeo row
    panel(cv, xs[0], ys[0], w, h, "1  A row in open-archaeo", TEAL)
    yy = ys[0] + 56
    for k, v in [("item_name", a["item_name"]), ("category", a["category"]), ("github", a["github"].replace("https://", "")),
                 ("website", a["website"].replace("https://", "")), ("author1_name", a["author1_name"]),
                 ("author2_name", a["author2_name"]), ("tag1", a["tag1"]), ("tag2", a["tag2"])]:
        kv(cv, xs[0] + 16, yy, k, v, TEAL, w)
        yy += 30
    cv.add(g.text(xs[0] + 16, yy + 14, "Flat text in a CSV file, no identifiers.", 12.5, fill=MUTED, italic=True), xs[0], yy, xs[0] + w, yy + 20)
    # 2 Wikidata
    panel(cv, xs[1], ys[0], w, h, "2  An item in Wikidata", PURPLE)
    chip(cv, xs[1] + 16, ys[0] + 44, "Q74004218")
    cv.add(g.text(xs[1] + 16, ys[0] + 100, "Alligator - Allen Transformer", 15, bold=True, fill=INK), xs[1], ys[0] + 86, xs[1] + w, ys[0] + 106)
    for i, ln in enumerate(["A label, a description and statements,", "kept in the open and open to anyone."]):
        cv.add(g.text(xs[1] + 16, ys[0] + 136 + i * 20, ln, 12.5, fill=INK), xs[1], ys[0] + 124 + i * 20, xs[1] + w, ys[0] + 140 + i * 20)
    cv.add(g.text(xs[1] + 16, ys[0] + 210, "A stable public identifier that others can cite.", 12.5, fill=MUTED, italic=True), xs[1], ys[0] + 198, xs[1] + w, ys[0] + 214)
    # 3 federation Wikibase
    panel(cv, xs[0], ys[1], w, h, "3  A chublet in the federation Wikibase", GOLD)
    chip(cv, xs[0] + 16, ys[1] + 44, "Q811")
    yy = ys[1] + 96
    for k, v in [("instance of", "software, utility software, Little Minion, chublet"), ("collection", "open-archaeo (Repository)"),
                 ("licence", "MIT License"), ("developer", "Leibniz-Zentrum f\u00fcr Arch\u00e4ologie"),
                 ("main subject", "Chronological modelling"), ("source code", "github.com/RGZM/alligator"),
                 ("Wikidata equiv.", "Q74004218")]:
        kv(cv, xs[0] + 16, yy, k, v, GOLD, w, kw=122)
        yy += 27
    cv.add(g.text(xs[0] + 16, yy + 10, "Each statement can carry references.", 12.5, fill=MUTED, italic=True), xs[0], yy, xs[0] + w, yy + 20)
    # 4 static
    panel(cv, xs[1], ys[1], w, h, "4  The same item in wikibase-static", SLATE)
    chip(cv, xs[1] + 16, ys[1] + 44, "chb:Q359")
    code = ['chb:Q359  rdfs:label  "Alligator - Allen Transformer"@en ;', "          chbt:P2    chb:Q106 ;", "          chbt:P117  chb:Q126 ;",
            "          chbt:P125  <https://github.com/RGZM/alligator> ;", "          ..."]
    cv.add(g.rect(xs[1] + 16, ys[1] + 90, w - 32, 128, fill="#f1f5f9", rx=8), xs[1] + 16, ys[1] + 90, xs[1] + w - 16, ys[1] + 218)
    for i, ln in enumerate(code):
        cv.add(g.text(xs[1] + 26, ys[1] + 114 + i * 22, ln, 11.5, fill=INK), xs[1] + 16, ys[1] + 100 + i * 22, xs[1] + w - 16, ys[1] + 120 + i * 22)
    for i, ln in enumerate(["The data of the Wikibase as RDF in the Wikibase model,", "published as pages and a Turtle file; the query editor", "runs over it in the browser."]):
        cv.add(g.text(xs[1] + 16, ys[1] + 252 + i * 19, ln, 12.5, fill=MUTED, italic=True), xs[1], ys[1] + 240 + i * 19, xs[1] + w, ys[1] + 256 + i * 19)
    # arrows: 1 -> 2, 3 -> 4, elbow 2 -> 3
    arrow(cv, xs[0] + w + 4, ys[0] + h / 2, xs[1] - 4, ys[0] + h / 2, MUTED, 3.5)
    arrow(cv, xs[0] + w + 4, ys[1] + h / 2, xs[1] - 4, ys[1] + h / 2, MUTED, 3.5)
    my = ys[0] + h + gap / 2
    pts = [(xs[1] + w / 2, ys[0] + h + 2), (xs[1] + w / 2, my), (xs[0] + w / 2, my), (xs[0] + w / 2, ys[1] - 12)]
    cv.add(g.line(pts, MUTED, 3.5) + g.arrowhead(xs[0] + w / 2, ys[1] - 3, 0, 1, 13, MUTED), xs[0], ys[0] + h, xs[1] + w, ys[1])
    return cv


# ---------------------------------------------------------------- 4 semantics
def node(cv, cx, cy, label, fill, color="#ffffff", size=14, bold=False, sub=None):
    w = g.text_w(label, size, bold) + 34
    h = 40
    cv.add(g.rect(cx - w / 2, cy - h / 2, w, h, fill=fill, stroke="#000000", sw=1.6, rx=h / 2), cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    cv.add(g.text(cx, cy + size * 0.35, label, size, bold=bold, fill=color, anchor="middle"), cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    return {"x": cx, "y": cy, "w": w, "h": h}


def edge(cv, a, b, label, col=MUTED):
    import math
    dx, dy = b["x"] - a["x"], b["y"] - a["y"]
    def anchor(n, ux, uy):
        # point on the pill boundary in direction (ux, uy)
        k = min((n["w"] / 2) / abs(ux) if ux else 1e9, (n["h"] / 2) / abs(uy) if uy else 1e9)
        return n["x"] + ux * k, n["y"] + uy * k
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    sx, sy = anchor(a, ux, uy)
    ex, ey = anchor(b, -ux, -uy)
    ex2, ey2 = ex + ux * 3, ey + uy * 3
    cv.add(g.line([(sx, sy), (ex2 - ux * 9, ey2 - uy * 9)], col, 2.4) + g.arrowhead(ex2, ey2, ux, uy, 12, col),
           min(sx, ex) - 4, min(sy, ey) - 4, max(sx, ex) + 4, max(sy, ey) + 4)
    mx, my = (sx + ex) / 2, (sy + ey) / 2
    wlab = g.text_w(label, 12, True) + 14
    chip(cv, mx - wlab / 2, my - 11, label, size=12)


def semantics(F) -> g.Canvas:
    S = g.SEM
    cv = g.Canvas()
    # class side (left)
    little = node(cv, 150, 20, "Little Minion", S["class"])
    resw = node(cv, 150, 330, "research software", S["class"])
    chub = node(cv, 150, 175, "chublet", S["class"], bold=True)
    alli = node(cv, 560, 175, "Alligator - Allen Transformer", S["instance"], color="#000000", bold=True, size=15)
    edge(cv, chub, little, "subclass of")
    edge(cv, chub, resw, "subclass of")
    edge(cv, alli, chub, "instance of")
    # D14 chip on the class
    cw = g.text_w("crmdig:D14 Software", 12, True) + 14
    cv.add(g.line([(150, -17), (150, -2)], "#000000", 1.6, dash="3 3"), 148, -17, 152, -2)
    chip(cv, 150 - cw / 2, -42, "crmdig:D14 Software", fill="#ffffff", stroke="#000000", size=12)
    # facts side (right)
    right = [
        ("main subject", "Chronological modelling", S["term"], "#ffffff"),
        ("developer", "Leibniz-Zentrum f\u00fcr Arch\u00e4ologie", S["real"], "#ffffff"),
        ("licence", "MIT License", S["term"], "#ffffff"),
        ("part of", "open-archaeo (Repository)", S["instance"], "#000000"),
        ("Wikidata equivalent", "Q74004218", S["instance"], "#000000"),
    ]
    ys = [-20, 80, 175, 270, 370]
    for (lab, val, fill, colr), yv in zip(right, ys):
        n = node(cv, 1060, yv, val, fill, color=colr)
        edge(cv, alli, n, lab)
    return cv


# ---------------------------------------------------------------- 5 how to
def how_to() -> g.Canvas:
    cv = g.Canvas()
    steps = [
        ("1", "List it", ["Add your tool to open-archaeo with a name, a description, a repository and a category."], TEAL),
        ("2", "Find it in Wikidata", ["Look for an existing Wikidata item for the tool; the open-archaeo pipeline reconciles entries against Wikidata."], PURPLE),
        ("3", "Describe it", ["The chublet record states what the tool does, which task it serves, and where each statement comes from."], GOLD),
        ("4", "Check it", ["Open the page in the static copy and query it by task; correct what is wrong in the list."], SLATE),
    ]
    w, gap = 270, 46
    h = max(height_for(w, ls) for _, _, ls, _ in steps) + 34
    for i, (n, t, ls, col) in enumerate(steps):
        x = i * (w + gap)
        box(cv, x, 0, w, h, t, ls, col)
        cv.add(f'<circle cx="{g.f(x + w - 26)}" cy="26" r="16" fill="{col}"/>', x + w - 42, 10, x + w - 10, 42)
        cv.add(g.text(x + w - 26, 32, n, 16, bold=True, fill="#ffffff", anchor="middle"), x + w - 42, 10, x + w - 10, 42)
        if i < 3:
            arrow(cv, x + w + 4, h / 2, x + w + gap - 4, h / 2, col, 3.5)
    return cv


NAMES = {
    "lm-timeline": lambda F: timeline(),
    "lm-places": places,
    "lm-four-forms": four_forms,
    "lm-how-to": lambda F: how_to(),
}


def run(strict: bool = False) -> list[str]:
    F = facts()
    return [g.save(n, fn(F)) for n, fn in NAMES.items()]


if __name__ == "__main__":
    for line in run():
        print(line)
