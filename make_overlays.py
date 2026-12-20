"""Overlay the generated values on Figure 6 of the article PDF.

Top: the figure as published. Bottom: the same figure with
  - every dot that replay.py reproduces circled in red,
  - the generated value drawn as a black + at the dot's own x position and the y position of the
    generated value (converted with the same tick calibration as extract_figure_points.py),
  - dots that are not reproduced circled in grey (there are none),
  - each violin labelled with its stream positions and its mean and SD.

Writes overlays/figure_6_overlay.png. Needs PyMuPDF, NumPy and matplotlib, and
sources/10.3390--s26237465.pdf. Run replay.py first: it writes compare.csv.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s26237465.pdf"
DOTS = HERE / "Sensors-2026-PMC13861211-10.3390--s26237465-evidence-budget-violins.csv"
OUT = HERE / "overlays"
ZOOM = 6  # render scale (pixels per pt)
PAGE = 26
T_975_11 = 2.200985160082949
TOL = {"a": 1e-6, "b": 1e-3}  # as in replay.py
TABLE10 = {
    "a": [(0.843, 0.011), (0.866, 0.008), (0.881, 0.007), (0.878, 0.010), (0.883, 0.009)],
    "b": [(37.8, 2.6), (45.6, 3.1), (52.9, 2.4), (61.7, 3.8), (86.4, 4.7)],
}
GROUPS = ["B = 1", "B = 2", "B = 3", "B = 4", "All"]


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    key = lambda r: (r["panel"], r["evidence_budget"], r["dot"])
    gen = {key(r): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    ticks = {}
    for a in csv.DictReader(open(HERE / "axes.csv")):
        if a["axis"] == "y":
            ticks.setdefault(a["panel"], []).append((float(a["label"]), float(a["pt"])))
    to_pt = {}
    for p, t in ticks.items():
        t.sort()
        (v0, y0), (v1, y1) = t[0], t[-1]
        to_pt[p] = lambda v, v0=v0, y0=y0, v1=v1, y1=y1: y0 + (v - v0) * (y1 - y0) / (v1 - v0)

    d = []
    for r in csv.DictReader(open(DOTS)):
        g = gen.get(key(r))
        p = r["panel"]
        rep = g is not None and abs(float(g["value_diff"])) <= TOL[p]
        d.append({"panel": p, "group": r["evidence_budget"], "x": float(r["x_pt"]), "y": float(r["y_pt"]),
                  "rep": rep, "draw": int(g["normal_draw"]) if g else None,
                  "y_gen": to_pt[p](float(g["value_generated"])) if g else None,
                  "diff": abs(float(g["value_diff"])) if g else None})

    page = fitz.open(PDF)[PAGE - 1]
    clip = fitz.Rect(160, 262, 562, 437)
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]
    sim = [r for r in d if r["rep"]]
    other = [r for r in d if not r["rep"]]

    fig, axes = plt.subplots(2, 1, figsize=(13, 12.0), dpi=170)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 6 as published", fontsize=12)
    axes[1].set_title(f"Figure 6: {len(sim)} of {len(d)} dots reproduced by NumPy default_rng(12); "
                      "standard_normal(), scaled to Table 10's mean and 95% CI", fontsize=12)
    ax = axes[1]
    ax.scatter([r["x"] for r in other], [r["y"] for r in other], s=34, facecolors="none", edgecolors="0.55",
               linewidths=0.7)
    ax.scatter([r["x"] for r in sim], [r["y"] for r in sim], s=34, facecolors="none", edgecolors="#d62728",
               linewidths=0.8)
    ax.scatter([r["x"] for r in sim], [r["y_gen"] for r in sim], s=16, marker="+", color="black", linewidths=0.6)
    for p in "ab":
        for k, g in enumerate(GROUPS):
            col = [r for r in sim if (r["panel"], r["group"]) == (p, g)]
            if not col:
                continue
            m, ci = TABLE10[p][k]
            sd = ci * np.sqrt(12) / T_975_11
            lo, hi = min(r["draw"] for r in col), max(r["draw"] for r in col)
            sd_txt = f"{sd:.5f}" if p == "a" else f"{sd:.3f}"
            ax.annotate(f"draws {lo}-{hi}\n{m:g} + {sd_txt} ẑ", (np.mean([r["x"] for r in col]), 430.5),
                        ha="center", va="center", fontsize=6.3, color="#d62728",
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#d62728", lw=0.4, alpha=0.95))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published dot, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=10, frameon=False, bbox_to_anchor=(0.5, 0.025))
    worst_a = max(r["diff"] for r in sim if r["panel"] == "a")
    worst_b = max(r["diff"] for r in sim if r["panel"] == "b")
    fig.text(0.5, 0.012, f"ẑ = the violin's 12 normal draws standardised to mean 0, SD 1.   max |published - generated|: "
             f"{worst_a:.1e} PR-AUC (panel a), {worst_b:.1e} ms (panel b).   Rings outside the plot area: "
             "dots that are in the PDF but clipped from view.", ha="center", fontsize=8, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.96, bottom=0.07, hspace=0.08)
    fig.savefig(OUT / "figure_6_overlay.png")
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
