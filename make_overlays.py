"""Overlay the generated values on Figure 8b (page 12) of the article PDF.

Left: the figure as published. Right: the same figure with
  - every plotted point that replay.py reproduces circled in red,
  - the generated value drawn as a black cross with a white halo (both coordinates: x/m and y/m),
  - points that are not reproduced circled in grey (none here),
  - each rectangle labelled with its stream positions and constants.

Writes overlays/figure_8b_overlay.png and overlays/figure_8b_zoom_rectangle_5.png.
Needs PyMuPDF, NumPy and matplotlib, the PDF in sources/, and compare.csv (written by replay.py).
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
NAME = "Sensors-2023-PMC10384215-10.3390--s23146372-pedestrian-measurements-figure"
PDF = HERE / "sources" / "10.3390--s23146372.pdf"
OUT = HERE / "overlays"
PAGE = 11            # page 12, zero-based
TOL = 0.002          # axis units, as in replay.py
SKIP = 240           # draws before the first rectangle, as in replay.py
RECTS = [(307, 32, 255, 88), (589, 30, 253, 91), (445, 28, 315, 78), (289, 24, 303, 70), (616, 27, 256, 87)]
ZOOM = 6             # pixels per PDF point
RED = "#d62728"


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    pts = list(csv.DictReader(open(HERE / f"{NAME}.csv")))
    cmp_ = list(csv.DictReader(open(HERE / "compare.csv")))
    assert len(pts) == len(cmp_)
    d = []
    for p, c in zip(pts, cmp_):
        assert p["marker"] == c["marker"]
        dx, dy = float(c["x_published"]) - float(c["x_generated"]), float(c["y_published"]) - float(c["y_generated"])
        d.append({"cluster": int(p["cluster"]), "x": float(p["page_x_pt"]), "y": float(p["page_y_pt"]),
                  "gx": float(c["x_generated"]), "gy": float(c["y_generated"]),
                  "ok": abs(dx) <= TOL and abs(dy) <= TOL, "diff": max(abs(dx), abs(dy))})

    # page position (pt) of an axis value: line fitted to published value against page coordinate
    ax_ = np.polyfit([float(c["x_published"]) for c in cmp_], [r["x"] for r in d], 1)
    ay_ = np.polyfit([float(c["y_published"]) for c in cmp_], [r["y"] for r in d], 1)
    for r in d:
        r["x_gen"] = np.polyval(ax_, r["gx"])
        r["y_gen"] = np.polyval(ay_, r["gy"])

    sim = [r for r in d if r["ok"]]
    other = [r for r in d if not r["ok"]]
    xy = lambda rows, kx="x", ky="y": ([r[kx] for r in rows], [r[ky] for r in rows])

    page = fitz.open(PDF)[PAGE]
    # crop: panel (b) with axes, tick labels, axis labels and legend (x/m 0-680 and y/m 0-576 at the fitted scale)
    clip = fitz.Rect(np.polyval(ax_, 0) - 22, np.polyval(ay_, 576) - 8, np.polyval(ax_, 680) + 10, np.polyval(ay_, 0) + 36)
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    w_in = 6.0
    h_in = w_in * clip.height / clip.width + 0.9
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, h_in), dpi=150)
    for a in axes:
        a.imshow(img, extent=ext, interpolation="lanczos")
        a.set_xlim(clip.x0, clip.x1)
        a.set_ylim(clip.y1, clip.y0)
        a.axis("off")
    axes[0].set_title("Figure 8b as published", fontsize=11)
    axes[1].set_title(f"Figure 8b: {len(sim)} of {len(d)} points reproduced by MATLAB rng('default'); rand()", fontsize=10)

    a = axes[1]
    if other:
        a.scatter(*xy(other), s=40, facecolors="none", edgecolors="0.55", linewidths=0.8)
    a.scatter(*xy(sim), s=44, facecolors="none", edgecolors=RED, linewidths=0.9)
    # the dots are black: a white halo under each black cross keeps it visible
    a.scatter(*xy(sim, "x_gen", "y_gen"), s=22, marker="+", color="white", linewidths=2.2)
    a.scatter(*xy(sim, "x_gen", "y_gen"), s=22, marker="+", color="black", linewidths=0.8)
    for c, (x0, w, y0, h) in enumerate(RECTS):
        col = [r for r in sim if r["cluster"] == c + 1]
        if not col:
            continue
        s = SKIP + 40 * c
        label = f"draws {s}-{s + 19} (x), {s + 20}-{s + 39} (y)\nx: {x0} + {w} u,  y: {y0} + {h} u"
        cx = np.mean([r["x"] for r in col])
        if c in (0, 4):     # label below the rectangle
            a.annotate(label, (cx, max(r["y"] for r in col) + 6), ha="center", va="top", fontsize=5, color=RED,
                       bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=RED, lw=0.4, alpha=0.9))
        else:               # label above
            a.annotate(label, (cx, min(r["y"] for r in col) - 5), ha="center", va="bottom", fontsize=5, color=RED,
                       bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=RED, lw=0.4, alpha=0.9))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published point, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value (x0 + width u, y0 + height u)"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published point, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.text(0.5, 0.045, f"max |published - generated| in this figure: {max(r['diff'] for r in sim):.4f} axis units (x/m, y/m)",
             ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.1, wspace=0.03)
    fig.savefig(OUT / "figure_8b_overlay.png")
    plt.close(fig)

    # close-up of rectangle 5, to show that the crosses sit on the dots
    col = [r for r in sim if r["cluster"] == 5]
    cx, cy = xy(col)
    zc = fitz.Rect(min(cx) - 5, min(cy) - 5, max(cx) + 5, max(cy) + 5)
    zimg = np.frombuffer((pm := page.get_pixmap(matrix=fitz.Matrix(24, 24), clip=zc)).samples, np.uint8).reshape(pm.h, pm.w, pm.n)[..., :3]
    fz, az = plt.subplots(figsize=(4.5, 4.5 * zc.height / zc.width + 0.6), dpi=200)
    az.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
    az.scatter(cx, cy, s=150, facecolors="none", edgecolors=RED, linewidths=0.8)
    az.scatter(*xy(col, "x_gen", "y_gen"), s=90, marker="+", color="white", linewidths=2.6)
    az.scatter(*xy(col, "x_gen", "y_gen"), s=90, marker="+", color="black", linewidths=0.9)
    az.set_xlim(zc.x0, zc.x1)
    az.set_ylim(zc.y1, zc.y0)
    az.axis("off")
    az.set_title("Figure 8b, rectangle 5 (close-up)\nred ring = published point, black + = generated value\n(draws 400-439)", fontsize=7)
    fz.tight_layout()
    fz.savefig(OUT / "figure_8b_zoom_rectangle_5.png")
    plt.close(fz)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
