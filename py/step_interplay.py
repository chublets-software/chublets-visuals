"""Proposal for the revision (deRSE26): how the components of the prototype work together.
A component diagram: boxes are components with their technology, arrows show the direction of the data, no edge labels.
White PNG, English, no header or footer.
Run: python3 py/step_interplay.py"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_graphics as g  # noqa: E402
import four_steps as fs  # noqa: E402
from visuals_utils import MUTED, CATEGORY_COLORS  # noqa: E402

NAME = "chublets-interplay"
TEAL, PURPLE, GOLD, BLUE, GREY = CATEGORY_COLORS[2], CATEGORY_COLORS[0], CATEGORY_COLORS[1], CATEGORY_COLORS[4], CATEGORY_COLORS[5]
W, H, GX = 250, 96, 62
X = [i * (W + GX) for i in range(5)]
Y = [44, 194, 344, 514, 664]            # build row, main row, push row, Wikidata row
TS, DS = 17, 14.5


def box(cv, x, y, title, lines, col, dash=None):
    """Same box style as the former architecture figure: tinted fill, coloured frame, dark text."""
    if dash is None:
        svg, _ = fs._box(x, y, W, title, lines, col, fill=0.9, size=15.5, min_h=H)
    else:  # planned component: same look, dashed frame
        svg = g.rect(x, y, W, H, fill=fs.tint(col, 0.9), stroke=col, sw=2.5, rx=10, dash=dash)
        yy = y + 14 + 18 * 0.85
        svg += g.text(x + W / 2, yy, title, 18, bold=True, fill=fs.INK, anchor="middle")
        yy += 18 + 8
        for ln in lines:
            svg += g.text(x + W / 2, yy, ln, 15.5, fill=fs.INK, anchor="middle")
            yy += 21.5
    cv.add(svg, x, y, x + W, y + H)


def frame(cv, x0, y0, x1, y1, col, title, sub):
    """Light group frame (Outputs) drawn behind its boxes."""
    svg = g.rect(x0, y0, x1 - x0, y1 - y0, fill=fs.tint(col, 0.97), stroke=col, sw=1.6, rx=14, dash="7 5")
    svg += g.text(x0 + 16, y0 + 24, title, 18, bold=True, fill=col, anchor="start")
    svg += g.text(x0 + 16 + 82, y0 + 24, sub, 15.5, fill=fs.INK, anchor="start")
    cv.add(svg, x0, y0, x1, y1)


def arrow(cv, pts, dash=None):
    """Polyline with the arrowhead at the last point."""
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    n = ((xb - xa) ** 2 + (yb - ya) ** 2) ** 0.5
    ux, uy = (xb - xa) / n, (yb - ya) / n
    body = pts[:-1] + [(xb - ux * 9, yb - uy * 9)]
    s = g.line(body, MUTED, sw=3.5, dash=dash) + g.arrowhead(xb, yb, ux, uy, 13, MUTED)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cv.add(s, min(xs), min(ys), max(xs), max(ys))


def build():
    cv = g.Canvas()
    frame(cv, X[3] - 22, Y[0] - 38, X[4] + W + 22, Y[2] + H + 18, BLUE, "Outputs", "Wikibase prototype, static site, RDF and SPARQL")
    box(cv, X[2], Y[0], "Data model", ["168 properties, 13 classes,", "Wikidata links"], GOLD)
    box(cv, X[4], Y[4], "Discovery (planned)", ["through Wikidata", "to find.software"], GREY, dash="9 6")
    box(cv, X[0], Y[1], "Sources", ["open-archaeo CSV,", "Wikidata entities"], TEAL)
    box(cv, X[1], Y[1], "Importers", ["Python"], PURPLE)
    box(cv, X[2], Y[1], "Tables", ["entities, statements,", "references, merges"], PURPLE)
    box(cv, X[3], Y[0], "Build", ["Python; reads no clock", "and needs no network"], BLUE)
    box(cv, X[4], Y[0], "Static copy", ["pages, search index, RDF;", "query page: rdflib/Pyodide"], BLUE)
    box(cv, X[3], Y[2], "Push", ["Python; Wikibase and", "MediaWiki Action API"], BLUE)
    box(cv, X[4], Y[2], "Wikibase prototype", ["Query Service,", "SPARQL endpoint"], BLUE)
    box(cv, X[0], Y[3], "Route to Wikidata", ["Python,", "OpenRefine"], GREY)
    box(cv, X[4], Y[3], "Wikidata", ["reference for identity", "and vocabulary"], GREY)
    mid = lambda i, r: (X[i] + W / 2, Y[r] + H / 2)
    R, L = lambda i: X[i] + W, lambda i: X[i]
    ym = Y[1] + H / 2
    arrow(cv, [(R(0), ym), (L(1), ym)])
    arrow(cv, [(R(1), ym), (L(2), ym)])
    bx = (R(2) + L(3)) / 2
    arrow(cv, [(R(2), ym - 18), (bx, ym - 18), (bx, Y[0] + H / 2), (L(3), Y[0] + H / 2)])
    arrow(cv, [(R(2), ym + 18), (bx, ym + 18), (bx, Y[2] + H / 2), (L(3), Y[2] + H / 2)])
    arrow(cv, [(R(3), Y[0] + H / 2), (L(4), Y[0] + H / 2)])
    arrow(cv, [(R(3), Y[2] + H / 2), (L(4), Y[2] + H / 2)])
    # federation: the Wikibase refers to Wikidata
    arrow(cv, [(X[4] + W / 2, Y[2] + H), (X[4] + W / 2, Y[3])], dash="9 6")
    # the static pages link to Wikidata: around the Wikibase on the right
    ox = R(4) + 44
    arrow(cv, [(R(4), Y[0] + H / 2), (ox, Y[0] + H / 2), (ox, Y[3] + H / 2), (R(4), Y[3] + H / 2)], dash="9 6")
    # route: from the sources, down to the route, across to Wikidata
    arrow(cv, [(X[0] + W / 2, Y[1] + H), (X[0] + W / 2, Y[3])])
    arrow(cv, [(R(0), Y[3] + H / 2), (L(4), Y[3] + H / 2)])
    # the data model gives the tables their structure
    arrow(cv, [(X[2] + W / 2, Y[0] + H), (X[2] + W / 2, Y[1])])
    # planned: discovery through Wikidata
    arrow(cv, [(X[4] + W / 2, Y[3] + H), (X[4] + W / 2, Y[4])])
    # legend: dashed arrows only point to Wikidata, they do not write there
    lx, ly = X[1], Y[4] + H / 2
    arrow(cv, [(lx, ly), (lx + 90, ly)], dash="9 6")
    cv.add(g.text(lx + 106, ly + 6, "refers to a Wikidata item or links to it", 15.5, fill=fs.INK, anchor="start"), lx + 106, ly - 12, lx + 106 + 330, ly + 14)
    return cv


def flatten(name):
    from PIL import Image
    p = Path(__file__).resolve().parent.parent / "img" / f"{name}.png"
    im = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im); bg.convert("RGB").save(p)


if __name__ == "__main__":
    print(g.save(NAME, build())); flatten(NAME)
