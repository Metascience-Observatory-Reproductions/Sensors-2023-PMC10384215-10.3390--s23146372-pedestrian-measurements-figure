"""Read the plotted points of Figure 8b (page 12) out of the article PDF.

Needs PyMuPDF (`pip install pymupdf`) and the open-access PDF in sources/. The result is
committed as the CSV, so replay.py and checks.py do not need this step or the PDF.

The figure is vector graphics. Each plotted point is a small filled black square; the five
black rectangles are stroked paths. Page coordinates (points) are converted to the axes'
data units ("x/m", "y/m") with the axes' own tick marks: the short tick lines at x = 0 ... 600
and y = 0 ... 500 give an exact page-to-data scale.
"""
import csv
import sys
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s23146372.pdf"
OUT = HERE / "Sensors-2023-PMC10384215-10.3390--s23146372-pedestrian-measurements-figure.csv"
PAGE = 11            # page 12, zero-based
XT = [0, 100, 200, 300, 400, 500, 600]
YT = [0, 100, 200, 300, 400, 500]

page = fitz.open(PDF)[PAGE]
draws = page.get_drawings()

# axis ticks: short lines on the bottom (x) and left (y) edge of the plot box
xt, yt = [], []
for d in draws:
    if d["type"] == "s" and len(d["items"]) == 1 and d["items"][0][0] == "l":
        p, q = d["items"][0][1], d["items"][0][2]
        if abs(p.x - q.x) < 1e-6 and abs(p.y - q.y) < 2 and p.y > 625:      # x tick at the bottom
            xt.append(round(p.x, 4))
        if abs(p.y - q.y) < 1e-6 and abs(p.x - q.x) < 2 and p.x < 390:      # y tick at the left
            yt.append(round(p.y, 4))
xt, yt = sorted(set(xt)), sorted(set(yt), reverse=True)
assert len(xt) == len(XT) and len(yt) == len(YT), (xt, yt)
kx = (xt[-1] - xt[0]) / (XT[-1] - XT[0])
ky = (yt[0] - yt[-1]) / (YT[-1] - YT[0])
X0, Y0 = xt[0], yt[0]
print(f"axis scale: {kx:.7f} pt per x unit, {ky:.7f} pt per y unit; origin at page ({X0}, {Y0})")


def to_x(px):
    return (px - X0) / kx


def to_y(py):
    return (Y0 - py) / ky


# the plotted points: filled 4-item paths, drawn in order, inside the plot box
pts = []
for d in draws:
    r = d["rect"]
    if d["type"] == "f" and len(d["items"]) == 4 and r.x0 > xt[0] and r.x1 < xt[-1] + 20 and 490 < r.y0 < 632:
        if r.width < 3 and r.height < 3:
            pts.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
assert len(pts) == 101, len(pts)
legend = pts.pop()          # the last one is the marker in the legend box (top left)
print(f"legend marker (not data): x/m={to_x(legend[0]):.2f}, y/m={to_y(legend[1]):.2f}")

# the black rectangles (stroked 're' paths inside the plot box, larger than the 3 pt legend box edges)
rects = []
for d in draws:
    r = d["rect"]
    if d["type"] == "s" and [i[0] for i in d["items"]] == ["re"] and r.x0 > xt[0] and r.width > 3 and r.height > 3 and r.y0 > 490:
        if to_x(r.x0) > 100:            # the legend box starts at x/m ~ 16
            rects.append((to_x(r.x0), to_x(r.x1), to_y(r.y1), to_y(r.y0)))
assert len(rects) == 5, rects

rows = []
for i, (px, py) in enumerate(pts):
    c = i // 20
    x0, x1, y0, y1 = rects[c]
    rows.append({
        "marker": i + 1, "cluster": c + 1, "point": i % 20 + 1,
        "rect_x0": f"{x0:.4f}", "rect_x1": f"{x1:.4f}", "rect_y0": f"{y0:.4f}", "rect_y1": f"{y1:.4f}",
        "page_x_pt": f"{px:.4f}", "page_y_pt": f"{py:.4f}",
        "x/m": f"{to_x(px):.4f}", "y/m": f"{to_y(py):.4f}",
    })
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {OUT.name}: {len(rows)} points, {len(rects)} rectangles")
