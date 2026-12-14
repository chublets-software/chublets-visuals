"""Proposal for the revision (deRSE26), Section 4.4: how ingestion and curation proceed.
Boxes are steps, arrows show the order; a dashed return arrow shows that decisions are written back as statements.
White PNG, English, no header or footer, no edge labels.
Run: python3 py/step_curation.py"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_graphics as g  # noqa: E402
import four_steps as fs  # noqa: E402
from visuals_utils import MUTED, CATEGORY_COLORS  # noqa: E402

NAME = "chublets-curation"
TEAL, PURPLE, GOLD, BLUE = CATEGORY_COLORS[2], CATEGORY_COLORS[0], CATEGORY_COLORS[1], CATEGORY_COLORS[4]
W, H, GX = 270, 100, 64
X = [i * (W + GX) for i in range(5)]
Y = [40, 220, 400]


def box(cv, x, y, title, lines, col):
    svg, _ = fs._box(x, y, W, title, lines, col, fill=0.9, size=15.5, min_h=H)
    cv.add(svg, x, y, x + W, y + H)


def arrow(cv, pts, dash=None):
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    n = ((xb - xa) ** 2 + (yb - ya) ** 2) ** 0.5
    ux, uy = (xb - xa) / n, (yb - ya) / n
    body = pts[:-1] + [(xb - ux * 9, yb - uy * 9)]
    s = g.line(body, MUTED, sw=3.5) + g.arrowhead(xb, yb, ux, uy, 13, MUTED)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cv.add(s, min(xs), min(ys), max(xs), max(ys))


def build():
    cv = g.Canvas()
    box(cv, X[0], Y[0], "open-archaeo", ["community inventory", "(CSV table)"], TEAL)
    box(cv, X[0], Y[2], "Wikidata", ["selected software items"], TEAL)
    box(cv, X[1], Y[0], "Importer", ["mapping and vocabulary", "tables guide the import"], PURPLE)
    box(cv, X[1], Y[2], "Importer", ["values kept unchanged"], PURPLE)
    box(cv, X[2], Y[1], "Tables", ["entities, statements,", "origin of every row"], PURPLE)
    box(cv, X[3], Y[1], "Merge step", ["proposes pairs by repository", "and exact-match URLs"], PURPLE)
    box(cv, X[4], Y[1], "Person decides", ["merges, tags, authors;", "recorded as statements"], GOLD)
    box(cv, X[2], Y[2] + 0, "Build and push", ["static copy and", "Wikibase prototype"], BLUE)
    R, L = lambda i: X[i] + W, lambda i: X[i]
    ym = lambda r: Y[r] + H / 2
    arrow(cv, [(R(0), ym(0)), (L(1), ym(0))])
    arrow(cv, [(R(0), ym(2)), (L(1), ym(2))])
    mx = (R(1) + L(2)) / 2
    arrow(cv, [(R(1), ym(0)), (mx, ym(0)), (mx, ym(1) - 20), (L(2), ym(1) - 20)])
    arrow(cv, [(R(1), ym(2)), (mx, ym(2)), (mx, ym(1) + 20), (L(2), ym(1) + 20)])
    arrow(cv, [(R(2), ym(1)), (L(3), ym(1))])
    arrow(cv, [(R(3), ym(1)), (L(4), ym(1))])
    # decisions go back into the tables
    arrow(cv, [(X[4] + W / 2, Y[1]), (X[4] + W / 2, Y[1] - 70), (X[2] + W / 2, Y[1] - 70), (X[2] + W / 2, Y[1])])
    # tables to build and push
    arrow(cv, [(X[2] + W / 2, Y[1] + H), (X[2] + W / 2, Y[2])])
    return cv


def flatten(name):
    from PIL import Image
    p = Path(__file__).resolve().parent.parent / "img" / f"{name}.png"
    im = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im); bg.convert("RGB").save(p)


if __name__ == "__main__":
    print(g.save(NAME, build())); flatten(NAME)
