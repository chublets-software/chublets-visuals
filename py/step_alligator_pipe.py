"""Graphic for the CAA 2026 paper: Alligator as a Linked Pipe (counts to chronology, tools described in Wikidata).

Reads: nothing (the pipe is the one documented in alligator-py/README.md and in the Linked Pipes registry).
Produces: img/lm-pipe (.svg / .png)
Runnable standalone: `python py/step_alligator_pipe.py`
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_graphics as g  # noqa: E402
from visuals_utils import CATEGORY_COLORS, CHUBLETS_GOLD, CHUBLETS_PURPLE, INK, MUTED  # noqa: E402

PURPLE, GOLD, TEAL = CHUBLETS_PURPLE, CHUBLETS_GOLD, CATEGORY_COLORS[2]
AMBER = g.SEM["propmeta"]

W, H, GAP = 150, 118, 26
X0, Y = 20, 40

# kind, title, lines
NODES = [
    ("data", "Counts and dates", ["counts.csv", "dates.csv"]),
    ("tool", "alligator-ca", ["correspondence", "analysis in R"]),
    ("data", "Alligator file", ["*.agt: three CA", "coordinates, dates"]),
    ("tool", "Alligator", ["alligator-py,", "Allen algebra"]),
    ("data", "Allen relations", ["Turtle, Cypher,", "timeline, graph"]),
    ("tool", "AMT", ["amt-engine,", "vague relations"]),
    ("data", "Chronology", ["Turtle, Cypher,", "CSV, HTML"]),
]
# which tool nodes carry a Wikidata description (index -> label, state)
DESCRIBED = {1: ("alligator-ca", "to be described"), 3: ("Alligator, Q74004218", "described"),
             5: ("Academic Meta Tool, Q74003194", "described")}


def node(cv, i, kind, title, lines):
    x = X0 + i * (W + GAP)
    col = PURPLE if kind == "data" else GOLD
    if kind == "data":
        cv.add(g.rect(x, Y, W, H, fill="#ffffff", stroke=col, sw=2.6, rx=12), x, Y, x + W, Y + H)
    else:
        s = 22
        d = f"M{x + s},{Y} L{x + W},{Y} L{x + W - s},{Y + H} L{x},{Y + H} z"
        cv.add(f'<path d="{d}" fill="#ffffff" stroke="{col}" stroke-width="2.6" stroke-linejoin="round"/>', x, Y, x + W, Y + H)
    cx = x + W / 2
    cv.add(g.text(cx, Y + 40, title, 15 if len(title) > 14 else 16, bold=True, fill=col, anchor="middle"), x, Y, x + W, Y + H)
    yy = Y + 68
    for ln in lines:
        cv.add(g.text(cx, yy, ln, 13.5, fill=INK, anchor="middle"), x, Y, x + W, Y + H)
        yy += 21
    return x


def arrow(cv, x1, y, x2, color=MUTED, sw=3):
    cv.add(g.line([(x1, y), (x2 - 10, y)], color, sw) + g.arrowhead(x2, y, 1, 0, 13, color), x1 - 4, y - 8, x2 + 4, y + 8)


def pipe() -> g.Canvas:
    cv = g.Canvas()
    xs = [node(cv, i, *n) for i, n in enumerate(NODES)]
    for i in range(len(NODES) - 1):
        arrow(cv, xs[i] + W + 2, Y + H / 2, xs[i + 1] - 2)
    # lower lane: the tools in Wikidata (Linked Pipes: a tool is linked into the LOD cloud via Wikidata)
    ly = Y + H + 70
    bw, bh = 210, 56
    for i, (label, state) in DESCRIBED.items():
        cx = xs[i] + W / 2
        bx = cx - bw / 2
        ok = state == "described"
        col = TEAL if ok else MUTED
        cv.add(g.line([(cx, Y + H + 4), (cx, ly - 3)], col, 2.6, dash="2 5"), cx - 2, Y + H, cx + 2, ly)
        cv.add(g.rect(bx, ly, bw, bh, fill="#ffffff" if ok else "none", stroke=col, sw=2.4, rx=12,
                      dash=None if ok else "6 5"), bx, ly, bx + bw, ly + bh)
        cv.add(g.text(cx, ly + 24, label, 13.5, bold=True, fill=col, anchor="middle"), bx, ly, bx + bw, ly + bh)
        cv.add(g.text(cx, ly + 43, "Wikidata" if ok else state, 12.5, fill=INK, anchor="middle"), bx, ly, bx + bw, ly + bh)
    # legend
    lx, lyy = X0, ly + bh + 34
    cv.add(g.rect(lx, lyy - 14, 34, 22, fill="#ffffff", stroke=PURPLE, sw=2.2, rx=5), lx, lyy - 14, lx + 34, lyy + 8)
    cv.add(g.text(lx + 44, lyy + 3, "data", 13.5, fill=INK), lx, lyy - 14, lx + 90, lyy + 8)
    px = lx + 120
    cv.add(f'<path d="M{px + 7},{lyy - 14} L{px + 34},{lyy - 14} L{px + 27},{lyy + 8} L{px},{lyy + 8} z" fill="#ffffff" '
           f'stroke="{GOLD}" stroke-width="2.2" stroke-linejoin="round"/>', px, lyy - 14, px + 34, lyy + 8)
    cv.add(g.text(px + 44, lyy + 3, "tool", 13.5, fill=INK), px, lyy - 14, px + 90, lyy + 8)
    qx = px + 120
    cv.add(g.line([(qx, lyy - 3), (qx + 34, lyy - 3)], TEAL, 2.6, dash="2 5"), qx, lyy - 6, qx + 34, lyy)
    cv.add(g.text(qx + 44, lyy + 3, "tool described in Wikidata", 13.5, fill=INK), qx, lyy - 14, qx + 380, lyy + 8)
    return cv


if __name__ == "__main__":
    print(g.save("lm-pipe", pipe()))
