"""Regenerate the 120 dots of Figure 6 from NumPy's np.random.default_rng(12) and compare them
with the dots read from the article PDF.

Recipe (one generator, seeded once, drawn in this order):
  1. for each of the 10 violins (panel a: B = 1, 2, 3, 4, All; then panel b in the same order):
       z = rng.standard_normal(12)
       dots = mean + sd * (z - z.mean()) / z.std(ddof=1)
     where mean is the Table 10 mean and sd = ci * sqrt(12) / t(0.975, 11), ci being the Table 10
     95% half-width. The 12 dots then have exactly the printed mean and the SD whose t-interval is
     the printed half-width.
  2. for each violin in the same order: the horizontal jitter of its dots,
       rng.uniform(-0.08, 0.08, 12)   (in x-axis units; one unit = distance between violins)

Reads Sensors-2026-PMC13861211-10.3390--s26237465-evidence-budget-violins.csv (written by
extract_figure_points.py), writes compare.csv, and exits non-zero unless every dot height is
within TOL of its generated value. NumPy only.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DOTS = HERE / "Sensors-2026-PMC13861211-10.3390--s26237465-evidence-budget-violins.csv"

T_975_11 = 2.200985160082949  # scipy.stats.t.ppf(0.975, 11), the t quantile of the paper's 95% intervals (n = 12)
GROUPS = ["B = 1", "B = 2", "B = 3", "B = 4", "All"]
# Table 10, "mean ± 95% confidence interval": PR-AUC (panel a) and inference time in ms (panel b)
TABLE10 = {
    "a": [(0.843, 0.011), (0.866, 0.008), (0.881, 0.007), (0.878, 0.010), (0.883, 0.009)],
    "b": [(37.8, 2.6), (45.6, 3.1), (52.9, 2.4), (61.7, 3.8), (86.4, 4.7)],
}
# A dot position has no printed digits. 1e-6 PR-AUC is 0.0016 pt and 0.001 ms is 0.0018 pt on the
# page, about 1/1000 of the 1.71 pt dot; jitter tolerance 1e-4 x-axis units is 0.0032 pt.
TOL = {"a": 1e-6, "b": 1e-3}
TOL_X = 1e-4


def generate():
    rng = np.random.default_rng(12)
    values, offsets = {}, {}
    for p in ("a", "b"):
        for k, (mean, ci) in enumerate(TABLE10[p]):
            z = rng.standard_normal(12)
            sd = ci * np.sqrt(12) / T_975_11
            values[p, GROUPS[k]] = mean + sd * (z - z.mean()) / z.std(ddof=1)
    for p in ("a", "b"):
        for k in range(5):
            offsets[p, GROUPS[k]] = rng.uniform(-0.08, 0.08, 12)
    return values, offsets


def fmt(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    values, offsets = generate()
    rows = list(csv.DictReader(open(DOTS)))
    out, ok_y, ok_x, worst = [], 0, 0, {"a": 0.0, "b": 0.0}
    for r in rows:
        p, g, i = r["panel"], r["evidence_budget"], int(r["dot"]) - 1
        k = GROUPS.index(g)
        block = (0 if p == "a" else 5) + k
        gy, gx = values[p, g][i], offsets[p, g][i]
        py, px = float(r["value"]), float(r["x_offset"])
        dy, dx = py - gy, px - gx
        ok_y += abs(dy) <= TOL[p]
        ok_x += abs(dx) <= TOL_X
        worst[p] = max(worst[p], abs(dy))
        out.append({"panel": p, "variable": r["variable"], "evidence_budget": g, "dot": i + 1,
                    "normal_draw": 12 * block + i, "uniform_draw": 12 * block + i,
                    "value_published": r["value"], "value_generated": repr(float(gy)), "value_diff": fmt(dy),
                    "x_offset_published": r["x_offset"], "x_offset_generated": repr(float(gx)),
                    "x_offset_diff": fmt(dx)})
    with open(HERE / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    for p, name, unit in (("a", "panel (a) PR-AUC", ""), ("b", "panel (b) inference time", " ms")):
        n = sum(1 for r in out if r["panel"] == p)
        print(f"{name}: largest |published - generated| {worst[p]:.2e}{unit} over {n} dots (tolerance {TOL[p]:g}{unit})")
    print(f"horizontal jitter: {ok_x} of {len(out)} dots within {TOL_X:g} x-axis units of rng.uniform(-0.08, 0.08)")
    print(f"{ok_y} of {len(out)} Figure 6 dot heights reproduced by np.random.default_rng(12) "
          f"(Table 10 mean + sd * standardised normal draws)")
    sys.exit(0 if ok_y == len(out) == 120 else 1)


if __name__ == "__main__":
    main()
