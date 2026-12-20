"""Supporting observations for the Figure 6 reproduction (numbered as in the README).

Reads the dots CSV and axes.csv (written by extract_figure_points.py) and, for items 3 and 4,
the violin outlines and mean markers from sources/10.3390--s26237465.pdf (skipped if the PDF is
absent). Needs NumPy and SciPy (for the t quantile); PyMuPDF for items 3 and 4.
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
DOTS = HERE / "Sensors-2026-PMC13861211-10.3390--s26237465-evidence-budget-violins.csv"
PDF = HERE / "sources" / "10.3390--s26237465.pdf"
GROUPS = ["B = 1", "B = 2", "B = 3", "B = 4", "All"]
TABLE10 = {
    "a": [(0.843, 0.011), (0.866, 0.008), (0.881, 0.007), (0.878, 0.010), (0.883, 0.009)],
    "b": [(37.8, 2.6), (45.6, 3.1), (52.9, 2.4), (61.7, 3.8), (86.4, 4.7)],
}
STEP = {"a": 0.001, "b": 0.1}  # printed rounding step of Table 10's means and half-widths
T = stats.t.ppf(0.975, 11)

rows = list(csv.DictReader(open(DOTS)))
axes = list(csv.DictReader(open(HERE / "axes.csv")))
vals = {(p, g): np.array([float(r["value"]) for r in rows if (r["panel"], r["evidence_budget"]) == (p, g)])
        for p in "ab" for g in GROUPS}
ypt = {(p, g): np.array([float(r["y_pt"]) for r in rows if (r["panel"], r["evidence_budget"]) == (p, g)])
       for p in "ab" for g in GROUPS}


def cal(p):
    t = [(float(a["label"]), float(a["pt"])) for a in axes if a["panel"] == p and a["axis"] == "y"]
    t.sort()
    (v0, y0), (v1, y1) = t[0], t[-1]
    return lambda y: v0 + (y - y0) * (v1 - v0) / (y1 - y0), t


print("1. Reading the PDF.")
for p in "ab":
    f, t = cal(p)
    res = max(abs(f(y) - v) for v, y in t)
    print(f"   panel ({p}): {sum(len(vals[p, g]) for g in GROUPS)} dots in 5 violins of 12; "
          f"{len(t)} labelled gridlines, largest residual of the linear calibration {res:.1e} axis units")

print("2. Each violin's 12 dots have exactly Table 10's mean and 95% t-interval (x_bar +/- t(0.975,11) s/sqrt(12)).")
print("   panel group   mean(dots)  printed  diff/(half step)   half-width(dots)  printed  diff/(half step)")
worst = 0.0
for p in "ab":
    for k, g in enumerate(GROUPS):
        v = vals[p, g]
        m, h = v.mean(), T * v.std(ddof=1) / np.sqrt(12)
        pm, ph = TABLE10[p][k]
        rm, rh = (m - pm) / (STEP[p] / 2), (h - ph) / (STEP[p] / 2)
        worst = max(worst, abs(rm), abs(rh))
        print(f"   ({p})   {g:6s} {m:11.6f} {pm:8.3f} {rm:+12.1e}   {h:16.6f} {ph:8.3f} {rh:+12.1e}")
print(f"   Largest difference: {worst:.1e} of half a printed rounding step (rounded real results would "
      f"fall anywhere within +/-1 half step).")
print("   F1-score, recall@Q and source-record count of Table 10 are not plotted in Figure 6.")

if PDF.exists():
    import fitz

    page = fitz.open(PDF)[25]
    draws = page.get_drawings()
    violins = [d for d in draws if d["type"] == "fs" and len(d["items"]) == 200]
    markers = [d for d in draws if d["type"] == "fs" and len(d["items"]) == 8 and d["fill"] == (1.0, 1.0, 1.0)]
    order = [(p, g) for p in "ab" for g in GROUPS]
    print("3. Violin outlines span exactly the 12 dots (matplotlib violinplot draws from the data's minimum "
          "to its maximum).")
    dev = max(max(abs(d["rect"].y0 - ypt[k].min()), abs(d["rect"].y1 - ypt[k].max())) for d, k in zip(violins, order))
    print(f"   {len(violins)} violins; largest |outline end - extreme dot| {dev:.1e} pt.")
    print("4. The white mean marker of each violin is at the Table 10 mean.")
    dev = []
    for d, (p, g) in zip(markers, order):
        f, _ = cal(p)
        dev.append(abs(f((d["rect"].y0 + d["rect"].y1) / 2) - TABLE10[p][GROUPS.index(g)][0]) / STEP[p])
    print(f"   {len(markers)} markers; largest |marker - printed mean| {max(dev):.1e} printed steps.")
    # plot area of both panels: y from 278.86 pt (top) to 404.37 pt (bottom), the left spines' extent
    spine = [d for d in draws if d["type"] == "s" and d["rect"].width == 0 and d["rect"].height > 100]
    top, bottom = spine[0]["rect"].y0, spine[0]["rect"].y1
    for p in "ab":
        f, _ = cal(p)
        lo, hi = f(bottom), f(top)
        out = [(g, v) for g in GROUPS for v in vals[p, g] if v < lo or v > hi]
        print(f"   Panel ({p}) shows {lo:.4g} to {hi:.4g}; {len(out)} of 60 dots lie outside it and are in the PDF "
              f"but clipped from view: " + ", ".join(f"{g} {v:.4g}" for g, v in out) + ".")
else:
    print("3-4. skipped: sources/10.3390--s26237465.pdf not found")

print("5. Controls.")
z = np.random.default_rng(12).standard_normal(5000)
best = []
for b, (p, g) in enumerate((p, g) for p in "ab" for g in GROUPS):
    v = vals[p, g]
    cors = [abs(np.corrcoef(v, z[s:s + 12])[0, 1]) for s in range(len(z) - 12) if s != 12 * b]
    best.append(max(cors))
own = min(abs(np.corrcoef(vals[p, g], z[12 * b:12 * b + 12])[0, 1])
          for b, (p, g) in enumerate((p, g) for p in "ab" for g in GROUPS))
print(f"   Correlation of each violin's 12 dots with its own 12 draws: at least {own:.9f}. Best |r| with any "
      f"other 12 consecutive draws among the first 5,000: {min(best):.3f}-{max(best):.3f}.")
rng = np.random.default_rng(12)
fails = {"ddof=0": 0, "no standardisation (mean + sd*z)": 0}
for p in "ab":
    for k, g in enumerate(GROUPS):
        zz = rng.standard_normal(12)
        m, ci = TABLE10[p][k]
        sd = ci * np.sqrt(12) / T
        tol = 1e-6 if p == "a" else 1e-3
        fails["ddof=0"] += int(np.sum(np.abs(m + sd * (zz - zz.mean()) / zz.std() - vals[p, g]) <= tol))
        fails["no standardisation (mean + sd*z)"] += int(np.sum(np.abs(m + sd * zz - vals[p, g]) <= tol))
for k, n in fails.items():
    print(f"   Variant {k}: {n} of 120 dots within tolerance (recipe: 120).")
ypt_of = {}
for p in "ab":
    t = sorted((float(a["label"]), float(a["pt"])) for a in axes if a["panel"] == p and a["axis"] == "y")
    (v0, y0), (v1, y1) = t[0], t[-1]
    ypt_of[p] = lambda v, v0=v0, y0=y0, v1=v1, y1=y1: y0 + (v - v0) * (y1 - y0) / (v1 - v0)
for tq, name in ((T, "exact t(0.975, 11)"), (2.201, "t rounded to 2.201"), (2.2, "t rounded to 2.2")):
    rng = np.random.default_rng(12)
    worst_pt = 0.0
    for p in "ab":
        for k, g in enumerate(GROUPS):
            zz = rng.standard_normal(12)
            m, ci = TABLE10[p][k]
            gen = m + ci * np.sqrt(12) / tq * (zz - zz.mean()) / zz.std(ddof=1)
            worst_pt = max(worst_pt, np.max(np.abs(ypt_of[p](gen) - ypt[p, g])))
    print(f"   With {name}: largest |published - generated| on the page {worst_pt:.1e} pt "
          f"(tolerance 0.0016 pt in panel a, 0.0018 pt in panel b).")
