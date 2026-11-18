"""Regenerate the 100 plotted points of Figure 8b ("Measurements") with NumPy only.

Recipe (what a MATLAB script `rng('default'); rand(240,1); x = x0 + w*rand(20,1); y = y0 + h*rand(20,1)`
per rectangle would produce): seed 5489 once, skip the first 240 draws, then for each of the
five rectangles draw 20 values for x, then 20 values for y, and map them onto the rectangle.

The published values are the plotted point positions read from the article PDF in axis units
(see extract_figure.py). A plot has no printed digits, so "reproduced" here means: equal to the
generated value within TOL = 0.002 axis units (about 0.0005 PDF points, the rounding of the
coordinates stored in the PDF). Writes compare.csv; exits non-zero on any mismatch.
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Sensors-2023-PMC10384215-10.3390--s23146372-pedestrian-measurements-figure"
SEED = 5489
SKIP = 240          # draws used before the first point cloud (not explained)
TOL = 0.002         # axis units
# the five black rectangles of the figure: (x0, width, y0, height), integers in axis units
RECTS = [(307, 32, 255, 88), (589, 30, 253, 91), (445, 28, 315, 78), (289, 24, 303, 70), (616, 27, 256, 87)]

rows = list(csv.DictReader(open(HERE / f"{NAME}.csv")))
assert len(rows) == 100

rs = np.random.RandomState(SEED)
rs.random_sample(SKIP)
gen = []
for (x0, w, y0, h) in RECTS:
    gx = x0 + w * rs.random_sample(20)
    gy = y0 + h * rs.random_sample(20)
    gen += list(zip(gx, gy))

out = []
ok = 0
worst = 0.0
log10_chance = 0.0
for r, (gx, gy) in zip(rows, gen):
    px, py = float(r["x/m"]), float(r["y/m"])
    dx, dy = px - float(gx), py - float(gy)
    worst = max(worst, abs(dx), abs(dy))
    ok += (abs(dx) <= TOL) + (abs(dy) <= TOL)
    c = int(r["cluster"]) - 1
    _, w, _, h = RECTS[c]
    log10_chance += math.log10(2 * TOL / w) + math.log10(2 * TOL / h)
    out.append([r["marker"], r["cluster"], r["point"],
                repr(px), repr(float(gx)), "0" if dx == 0 else f"{dx:.2e}",
                repr(py), repr(float(gy)), "0" if dy == 0 else f"{dy:.2e}"])

with open(HERE / "compare.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["marker", "cluster", "point", "x_published", "x_generated", "x_diff",
                 "y_published", "y_generated", "y_diff"])
    wr.writerows(out)

print(f"largest |published - generated| = {worst:.2e} axis units (tolerance {TOL})")
print(f"chance that 200 independent uniform values in these rectangles all fall within the "
      f"tolerance of one given stream: 10^{log10_chance:.0f} (seed and offset taken as given)")
print(f"{ok} of 200 plotted coordinates reproduced within {TOL} axis units (seed {SEED}, draws {SKIP}-{SKIP + 199})")
sys.exit(0 if ok == 200 else 1)
