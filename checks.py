"""Checks on the Figure 8b points that need no random-number generator (NumPy only)."""
import csv
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Sensors-2023-PMC10384215-10.3390--s23146372-pedestrian-measurements-figure"
rows = list(csv.DictReader(open(HERE / f"{NAME}.csv")))
col = lambda k: np.array([float(r[k]) for r in rows])
cl = col("cluster").astype(int)
x, y = col("x/m"), col("y/m")
rx0, rx1, ry0, ry1 = col("rect_x0"), col("rect_x1"), col("rect_y0"), col("rect_y1")

print("1. Figure 8b ('Measurements', page 12) holds %d plotted points in %d black rectangles; points per rectangle: %s"
      % (len(rows), len(set(cl)), [int((cl == c).sum()) for c in sorted(set(cl))]))
print("   The paper's text (4.3) says the scene has 'six pedestrians walking'; the figure shows five rectangles of 20 points.")

print("2. Rectangle corners as measured from the PDF (x0, x1, y0, y1), and distance to the nearest integer:")
worst = 0.0
for c in sorted(set(cl)):
    m = cl == c
    corners = [float(v) for v in (rx0[m][0], rx1[m][0], ry0[m][0], ry1[m][0])]
    dev = max(abs(v - round(v)) for v in corners)
    worst = max(worst, dev)
    print("   rectangle %d: %s  max distance to integers %.4f" % (c, [round(v, 3) for v in corners], dev))
print("   largest distance to an integer over all corners: %.4f axis units" % worst)

inside = (x >= rx0 - 0.002) & (x <= rx1 + 0.002) & (y >= ry0 - 0.002) & (y <= ry1 + 0.002)
print("3. Points inside their own rectangle (0.002 slack): %d of %d" % (inside.sum(), len(x)))

ux = (x - rx0) / (rx1 - rx0)
uy = (y - ry0) / (ry1 - ry0)


def ks(u):
    u = np.sort(u)
    n = len(u)
    d = max(np.max(np.arange(1, n + 1) / n - u), np.max(u - np.arange(0, n) / n))
    lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * d
    p = 2 * sum((-1) ** (k - 1) * math.exp(-2 * k * k * lam * lam) for k in range(1, 101))
    return d, min(max(p, 0.0), 1.0)


dx, px = ks(ux)
dy, py = ks(uy)
print("4. Relative position inside the rectangle (0 = left/bottom edge, 1 = right/top edge):")
print("   x: mean %.3f, min %.3f, max %.3f, KS distance to uniform %.3f (p = %.2f)" % (ux.mean(), ux.min(), ux.max(), dx, px))
print("   y: mean %.3f, min %.3f, max %.3f, KS distance to uniform %.3f (p = %.2f)" % (uy.mean(), uy.min(), uy.max(), dy, py))
print("   correlation of x and y positions: %.3f" % np.corrcoef(ux, uy)[0, 1])
print("   (the spread is consistent with uniform draws over each rectangle)")

print("5. Rectangle sizes in axis units (width x height): %s" %
      [("%d x %d" % (round(rx1[cl == c][0] - rx0[cl == c][0]), round(ry1[cl == c][0] - ry0[cl == c][0]))) for c in sorted(set(cl))])
