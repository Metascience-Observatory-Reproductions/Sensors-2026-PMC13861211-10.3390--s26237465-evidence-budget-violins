"""Read the plotted dots of Figure 6 (page 26) out of the article PDF and convert them to axis units.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.3390--s26237465.pdf (open access, CC BY 4.0; not redistributed with this repository).
Writes the two CSV files that the other scripts read:

  axes.csv     the tick positions of both panels: panel, axis (x or y), tick label, PDF coordinate (pt)
  <name>.csv   one row per grey dot: panel, evidence budget, dot number (drawing order within its
               violin), PDF x and y of its centre (pt), the value read off the y axis
               (PR-AUC score or inference time in ms) and the horizontal offset from the
               violin's centre line in x-axis units (one unit = the distance between two violins)

How it works: Figure 6 is a matplotlib vector figure. Every grey dot is a filled circle
(8 Bezier segments, 1.71 pt wide, fill grey 0.43); its centre is the centre of its bounding box.
The y axis of each panel is calibrated from its two outermost labelled gridlines (dashed lines
across the panel, one per tick label), the x axis from the first and last tick marks below the
violins (B = 1 is x = 0, All is x = 4). The dots are kept in the order the PDF draws them; they
come in 10 runs of 12, one run per violin, from left to right in panel (a) and then panel (b).

Run:  python extract_figure_points.py
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s26237465.pdf"
OUT = HERE / "Sensors-2026-PMC13861211-10.3390--s26237465-evidence-budget-violins.csv"
AXES = HERE / "axes.csv"
PAGE = 26
GROUPS = ["B = 1", "B = 2", "B = 3", "B = 4", "All"]
PANELS = {  # panel -> (left edge of its plot area in pt, plotted variable)
    "a": (190.0, "PR-AUC"),
    "b": (380.0, "Inference time (ms)"),
}


def panel_of(x):
    return "a" if x < PANELS["b"][0] else "b"


def main():
    page = fitz.open(PDF)[PAGE - 1]
    words = page.get_text("words")
    dots, gridlines, xticks = [], [], []
    for d in page.get_drawings():
        r, ops = d["rect"], [it[0] for it in d["items"]]
        if d["type"] == "f" and ops == ["c"] * 8 and 1.6 < r.width < 1.8:
            dots.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
        elif d["type"] == "s" and ops == ["l"] and r.height == 0 and r.width > 160 and d.get("dashes") not in (None, "[] 0"):
            gridlines.append((r.x0, d["items"][0][1].y))
        elif d["type"] == "fs" and ops == ["l"] and r.width == 0 and 1.7 < r.height < 1.9 and r.y0 > 400:
            xticks.append(r.x0)

    # y calibration: each dashed gridline has its tick label just left of the plot area
    axes_rows, cal = [], {}
    for p in PANELS:
        ticks = []
        for x0, y in gridlines:
            if panel_of(x0 + 1) != p:
                continue
            lab = [w[4] for w in words if abs((w[1] + w[3]) / 2 - y) < 3 and x0 - 25 < w[2] < x0]
            if lab:
                ticks.append((float(lab[0]), y))
        ticks.sort()
        (v0, y0), (v1, y1) = ticks[0], ticks[-1]
        xs = sorted(x for x in xticks if panel_of(x) == p)
        cal[p] = {"y": (v0, y0, v1, y1), "x": (0.0, xs[0], 4.0, xs[-1])}
        axes_rows += [{"panel": p, "axis": "y", "label": v, "pt": repr(y)} for v, y in ticks]
        axes_rows += [{"panel": p, "axis": "x", "label": GROUPS[i], "pt": repr(x)} for i, x in enumerate(xs)]

    rows = []
    for i, (x, y) in enumerate(dots):
        p = panel_of(x)
        v0, y0, v1, y1 = cal[p]["y"]
        u0, x0, u1, x1 = cal[p]["x"]
        value = v0 + (y - y0) * (v1 - v0) / (y1 - y0)
        xu = u0 + (x - x0) * (u1 - u0) / (x1 - x0)
        k = (i // 12) % 5
        rows.append({"panel": p, "variable": PANELS[p][1], "evidence_budget": GROUPS[k], "dot": i % 12 + 1,
                     "x_pt": repr(x), "y_pt": repr(y), "value": repr(value), "x_offset": repr(xu - k)})

    assert len(rows) == 120, len(rows)
    with open(AXES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["panel", "axis", "label", "pt"])
        w.writeheader()
        w.writerows(axes_rows)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} dots in 10 violins of 12 written to {OUT.name}; {len(axes_rows)} ticks to {AXES.name}")


if __name__ == "__main__":
    main()
