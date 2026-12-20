# Reproducing data in "Reference-Conditioned Deviation Learning with Sparse Evidence Bottleneck for Multimodal Cross-Border Risk Sensing" with a random number generator

**Summary**

- All 120 grey dots of Figure 6 (page 26; ten violins of 12 dots, for the evidence budgets B = 1, 2, 3, 4 and All, in panel (a) "PR-AUC Score" and panel (b) "Inference Time (ms)") equal standard normal draws from NumPy's `np.random.default_rng(12)`, rescaled. The largest difference is 4.2e-08 PR-AUC and 3.6e-05 ms, 6.6e-05 pt on the page.
- The recipe: for each violin take the next 12 draws, standardise them to mean 0 and SD 1, then scale them to the mean and 95% interval printed in Table 10 (0.843 ± 0.011, ..., 86.4 ± 4.7). The 12 dots of each violin therefore have exactly the table's mean and the SD whose t-interval is the table's half-width.
- The violins run one after another in the stream (draws 0–119). The horizontal jitter of the dots is the next 120 draws of the same generator, `uniform(-0.08, 0.08)`.
- The paper reports Table 10 as "mean ± 95% confidence interval", says the n = 12 behind the intervals in its tables is "the number of independent training seeds", and plots 12 dots per violin. It does not say how the dots were obtained and does not say they were simulated.

## Paper

Chen R, Guo R, Bai E, Tian H, Luo B, Chen Y, Song Y. "Reference-Conditioned Deviation Learning with Sparse Evidence Bottleneck for Multimodal Cross-Border Risk Sensing". *Sensors* 2026; 26(23): 7465.
DOI: [10.3390/s26237465](https://doi.org/10.3390/s26237465) · Europe PMC: [PMC13861211](https://europepmc.org/article/PMC/PMC13861211)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article PDF from the DOI link [10.3390/s26237465](https://doi.org/10.3390/s26237465) and go to Figure 6 on page 26 (Section 4.5, "Effect of the Evidence Budget B"). The values are the vertical positions of the 120 small grey dots inside the ten violins: panel (a) "Prediction Performance vs. B", y axis "PR-AUC Score", and panel (b) "Inference Time vs. B", y axis "Inference Time (ms)"; 12 dots per violin. The figure is vector graphics, so the dot positions can be read exactly (`extract_figure_points.py` does this with PyMuPDF). `Sensors-2026-PMC13861211-10.3390--s26237465-evidence-budget-violins.csv` in this repository lists every dot with its PDF coordinates and its value on the axis. Table 10 of the same article prints the means and intervals the recipe uses.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC13861211-10.3390--s26237465-evidence-budget-violins.git
   cd Sensors-2026-PMC13861211-10.3390--s26237465-evidence-budget-violins
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's `default_rng` (PCG64 with the ziggurat normal sampler, unchanged since NumPy 1.17).
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
panel (a) PR-AUC: largest |published - generated| 4.20e-08 over 60 dots (tolerance 1e-06)
panel (b) inference time: largest |published - generated| 3.58e-05 ms over 60 dots (tolerance 0.001 ms)
horizontal jitter: 120 of 120 dots within 0.0001 x-axis units of rng.uniform(-0.08, 0.08)
120 of 120 Figure 6 dot heights reproduced by np.random.default_rng(12) (Table 10 mean + sd * standardised normal draws)
   ```
   Success is the last line `120 of 120 ...` and exit status 0. It writes `compare.csv` (published, generated and diff for every dot's height and horizontal offset).
5. **Check it by hand, without this repository's code.** Paste into Python:
   ```python
import numpy as np
rng = np.random.default_rng(12)
z = rng.standard_normal(12)                    # the 12 dots of panel (a), B = 1
sd = 0.011 * np.sqrt(12) / 2.200985160082949   # Table 10: 0.843 ± 0.011, t(0.975, 11)
dots = 0.843 + sd * (z - z.mean()) / z.std(ddof=1)
print(np.round(dots[:5], 4))
print(round(dots.mean(), 6), round(2.200985160082949 * dots.std(ddof=1) / np.sqrt(12), 6))
   ```
   It prints
   ```
   [0.8392 0.8591 0.8534 0.853  0.87  ]
   0.843 0.011
   ```
   These are the first five dots of the B = 1 violin of panel (a), in the order the PDF draws them: 0.8392, 0.8591, 0.8534, 0.8530 and 0.8700 on the PR-AUC axis (rows 1–5 of the CSV). The second line is their violin's mean and 95% half-width, Table 10's "0.843 ± 0.011".

## Figure 6 and Table 10

- Figure 6 caption: "Prediction performance and inference time are compared across evidence budgets." Each violin carries 12 grey dots, a white circle and a black bar at its mean.
- Table 10 caption: "Effect of the evidence budget B on prediction performance and source-record count, reported as mean ± 95% confidence interval." PR-AUC: 0.843 ± 0.011, 0.866 ± 0.008, 0.881 ± 0.007, 0.878 ± 0.010, 0.883 ± 0.009; inference time (ms): 37.8 ± 2.6, 45.6 ± 3.1, 52.9 ± 2.4, 61.7 ± 3.8, 86.4 ± 4.7 (B = 1, 2, 3, 4, all evidence).
- Section 4.5: "As shown in Figure 6 and Table 10, when B=1, only a single evidence unit was retained, resulting in PR-AUC, F1-score, and recall@Q values of 0.843, 0.793, and 0.684, respectively."
- Section 4.1.1: "The value n=12 used for the ±confidence intervals in the main tables is the number of independent training seeds on that fixed partition." Section 4.3: "The confidence intervals in Table 5 are t-intervals computed across the n=12 training seeds". Table 4 lists "Seeds 12, on one chronological split".
- Software (Section 4.1.1): "The software environment was based on Ubuntu 22.04 LTS and Python 3.10."
- The only uses of "simulate" concern training-data augmentation (Section 3.2: "This strategy simulates realistic price fluctuations, quantity deviations, and statistical acquisition errors while preserving the original risk labels"). Data availability: "Raw commercial records are not released." The code is to be released at github.com/Aurelius-04/RDE-Net "upon acceptance of the manuscript"; on 2026-12-20 that repository held only a README (described as "coming soon").

## Finding

```python
import numpy as np

rng = np.random.default_rng(12)          # seed once
T = 2.200985160082949                    # scipy.stats.t.ppf(0.975, 11): 95% t-interval with n = 12

# Table 10, mean and 95% CI half-width for B = 1, B = 2, B = 3, B = 4, All
pr_auc = [(0.843, 0.011), (0.866, 0.008), (0.881, 0.007), (0.878, 0.010), (0.883, 0.009)]
time_ms = [(37.8, 2.6), (45.6, 3.1), (52.9, 2.4), (61.7, 3.8), (86.4, 4.7)]

# Step 1: the 12 "per-seed" dots of each violin, panel (a) then panel (b)
# (normal draws 0-59 for panel (a), 60-119 for panel (b))
dots = []
for mean, ci in pr_auc + time_ms:
    z = rng.standard_normal(12)
    sd = ci * np.sqrt(12) / T                        # the SD whose t-interval is the printed half-width
    z_std = (z - z.mean()) / z.std(ddof=1)           # mean exactly 0, SD exactly 1
    dots.append(mean + sd * z_std)                   # mean exactly `mean`, interval exactly `ci`

# Step 2: the horizontal jitter of each violin's dots, same order
jitter = []
for violin in range(10):
    jitter.append(rng.uniform(-0.08, 0.08, 12))

# Panel (a), PR-AUC: dots[0] (B = 1) to dots[4] (All); panel (b), inference time: dots[5] to dots[9]
for d in dots:
    print(np.round(d, 4))
```

- **Distribution.** Each violin is 12 standard normal draws, standardised within the violin and rescaled: mean = the Table 10 mean, SD = half-width × √12 / t(0.975, 11). Because of the standardisation, recomputing Table 10's mean ± t-interval from the 12 dots gives back the printed numbers exactly, not merely to the printed digit (`checks.py`, item 2).
- **Stream positions.** One generator, seeded once: normal draws 0–59 for panel (a) (B = 1 to All, 12 each), 60–119 for panel (b), then 120 uniforms for the horizontal jitter in the same violin order. Nothing is left unexplained in the stream.
- **Unrounded values.** The dots are the generated values without rounding.
- **Derived graphics.** The violin outlines run exactly from each violin's lowest to its highest dot, and the white mean markers sit at the Table 10 means (items 3 and 4), so the whole figure is drawn from these 120 values.
- The paper does not say that the dots were simulated.

Run and check it as described in "How to reproduce".

**Tolerance.** A dot position has no printed digits. `replay.py` accepts a dot when it lies within 1e-6 PR-AUC (0.0016 pt) or 0.001 ms (0.0018 pt) of the generated value, about 1/1000 of the 1.71 pt dot. The largest differences are 4.2e-08 and 3.6e-05 ms.

## Published vs generated values

First and last dot of each violin (`compare.csv` has all 120, and the horizontal offsets). `published` is read off the y axis.

<table>
<tr><th rowspan="2">panel</th><th rowspan="2">Evidence Budget</th><th rowspan="2">dot</th><th rowspan="2">normal draw</th><th colspan="3">dot height (PR-AUC, or inference time in ms)</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th></tr>
<tr><td>(a) PR-AUC</td><td>B = 1</td><td>1</td><td>0</td><td>0.839182</td><td>0.839182</td><td>9.81e-09</td></tr>
<tr><td>(a) PR-AUC</td><td>B = 1</td><td>12</td><td>11</td><td>0.848709</td><td>0.848709</td><td>2.12e-08</td></tr>
<tr><td>(a) PR-AUC</td><td>B = 2</td><td>1</td><td>12</td><td>0.839973</td><td>0.839973</td><td>-3.93e-09</td></tr>
<tr><td>(a) PR-AUC</td><td>B = 2</td><td>12</td><td>23</td><td>0.863223</td><td>0.863223</td><td>1.73e-08</td></tr>
<tr><td>(a) PR-AUC</td><td>B = 3</td><td>1</td><td>24</td><td>0.878241</td><td>0.878241</td><td>-1.37e-09</td></tr>
<tr><td>(a) PR-AUC</td><td>B = 3</td><td>12</td><td>35</td><td>0.883793</td><td>0.883793</td><td>5.89e-09</td></tr>
<tr><td>(a) PR-AUC</td><td>B = 4</td><td>1</td><td>36</td><td>0.879662</td><td>0.879662</td><td>2.11e-09</td></tr>
<tr><td>(a) PR-AUC</td><td>B = 4</td><td>12</td><td>47</td><td>0.843853</td><td>0.843853</td><td>4.20e-08</td></tr>
<tr><td>(a) PR-AUC</td><td>All</td><td>1</td><td>48</td><td>0.864565</td><td>0.864565</td><td>8.82e-09</td></tr>
<tr><td>(a) PR-AUC</td><td>All</td><td>12</td><td>59</td><td>0.907786</td><td>0.907786</td><td>1.71e-09</td></tr>
<tr><td>(b) Inference time (ms)</td><td>B = 1</td><td>1</td><td>60</td><td>40.9092</td><td>40.9092</td><td>-1.11e-06</td></tr>
<tr><td>(b) Inference time (ms)</td><td>B = 1</td><td>12</td><td>71</td><td>39.1345</td><td>39.1345</td><td>2.40e-06</td></tr>
<tr><td>(b) Inference time (ms)</td><td>B = 2</td><td>1</td><td>72</td><td>43.3860</td><td>43.3860</td><td>6.19e-06</td></tr>
<tr><td>(b) Inference time (ms)</td><td>B = 2</td><td>12</td><td>83</td><td>48.8972</td><td>48.8972</td><td>8.34e-06</td></tr>
<tr><td>(b) Inference time (ms)</td><td>B = 3</td><td>1</td><td>84</td><td>56.5893</td><td>56.5893</td><td>-7.42e-07</td></tr>
<tr><td>(b) Inference time (ms)</td><td>B = 3</td><td>12</td><td>95</td><td>48.1475</td><td>48.1474</td><td>3.58e-05</td></tr>
<tr><td>(b) Inference time (ms)</td><td>B = 4</td><td>1</td><td>96</td><td>70.2821</td><td>70.2821</td><td>4.74e-06</td></tr>
<tr><td>(b) Inference time (ms)</td><td>B = 4</td><td>12</td><td>107</td><td>70.4985</td><td>70.4985</td><td>1.00e-05</td></tr>
<tr><td>(b) Inference time (ms)</td><td>All</td><td>1</td><td>108</td><td>84.3438</td><td>84.3438</td><td>1.27e-05</td></tr>
<tr><td>(b) Inference time (ms)</td><td>All</td><td>12</td><td>119</td><td>77.0798</td><td>77.0798</td><td>1.99e-05</td></tr>
</table>

## Figure overlays

Red ring: a published dot the generator reproduces. Black `+`: the generated value, at the dot's own x position. Grey ring: a dot that is not reproduced (there are none). Rings outside the plot area are dots that are in the PDF but outside the axis limits, so not visible in the published figure (`python make_overlays.py`).

![Figure 6: 120 of 120 points reproduced](overlays/figure_6_overlay.png)
Figure 6 of Chen et al. 2026 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Reading the PDF.** 120 dots in 10 violins of 12. The y axes are calibrated from the labelled gridlines; the largest residual of the linear calibration is 1.1e-08 axis units.
2. **Table 10 recomputed from the dots.** For all ten violins, the mean of the 12 dots and the half-width t(0.975, 11)·s/√12 equal the printed values to within 2.8e-04 of half a printed rounding step. Values rounded to three decimals from real per-seed results would land anywhere within ±1 half step.
3. **Violin outlines.** All 10 outlines end within 6.1e-05 pt of their violin's lowest and highest dot.
4. **Mean markers.** The 10 white markers are within 1.1e-04 printed steps of the Table 10 means. Five dots lie outside the axis limits and are in the PDF but not visible: in panel (a) (shown range 0.822–0.902) two B = 1 dots (0.8165, 0.8143), one B = 4 dot (0.9071) and one All dot (0.9078); in panel (b) (30–98 ms) one All dot (99.34 ms).
5. **Controls.** Each violin's dots correlate with their own 12 draws at r = 1.000000000. Variants of the recipe do not reproduce the dots: standardising with the population SD (ddof = 0) puts 1 of 120 dots within tolerance; scaling the raw draws without standardising, 0 of 120. With the exact t quantile the largest difference on the page is 6.6e-05 pt; with t rounded to 2.201, 3.2e-04 pt (within tolerance); with 2.2, 2.4e-02 pt (outside).

## Not explained

- **How the dots reached the figure.** The match shows that the 120 dots equal the recipe's output. It does not show why. The 12 dots per violin and the "n=12" training seeds are consistent with the dots being shown as per-seed results, but the caption does not say what the dots are.
- **Table 10's other columns** (F1-score, recall@Q, source-record count) are not plotted and cannot be checked against a generator; the authors' per-seed results are not available.

## Open checks

- The authors' code, announced for github.com/Aurelius-04/RDE-Net, would show how Figure 6 was made. On 2026-12-20 the repository held no code.
- Whether the other seed-based tables (5, 6, 9, 11, 12, 14, 19) have per-seed results behind them could only be checked with those results.

## Technical notes

- `default_rng(12).standard_normal` uses the ziggurat method, which consumes a variable number of 64-bit words per normal; `uniform` consumes one word per value. The jitter draws therefore follow the 120 normals directly; the screen labelled the stream `numpy_pcg64:normal`, seed 12, positions 0–119.
- `T_975_11` is written out in `replay.py` so that it needs only NumPy; `checks.py` computes it with SciPy. With t rounded to 2.201 the largest difference is 3.2e-04 pt, still within the tolerance; with 2.2 it is 2.4e-02 pt, outside it (`checks.py`, item 5). The exact quantile gives 6.6e-05 pt.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access PDF figure screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

The corresponding author, Yihong Song (China Agricultural University; the same corresponding-author address in all four articles), is also the corresponding author of three other papers with reproduction repositories:

- [Sensors-2026-PMC13074706-10.3390--s26072045-seed-viability-dots](https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC13074706-10.3390--s26072045-seed-viability-dots): Shi L et al. "An AI-Driven Dual-Spectral Vision–Language Sensing Framework for Intelligent Agricultural Phenotyping". *Sensors* 2026; 26(7): 2045. Shared author: Yihong Song. Figure 7's 400 dots equal NumPy `normal(mean, sd, 50)` draws whose means and SDs are Table 4's, as here a figure built from a table's summary statistics.
- [Sensors-2026-PMC13469155-10.3390--s26154994-prediction-scatter-plots](https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC13469155-10.3390--s26154994-prediction-scatter-plots): Fu Z et al. "Sensor-Based Cross-Modal Spatiotemporal Alignment and Causal Profit Modeling for Agricultural Input Optimization". *Sensors* 2026; 26(15): 4994. Shared author: Yihong Song. 3,300 scatter points of Figure 5 equal NumPy seed-42 draws.
- [Sensors-2026-PMC13165761-10.3390--s26092877-pest-density-figures](https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC13165761-10.3390--s26092877-pest-density-figures): Zhang Y et al. "A Multimodal UAV-IoT Sensing Framework for Intelligent Pest Density Estimation in Smart Agricultural Systems". *Sensors* 2026; 26(9): 2877. Shared author: Yihong Song. 900 dots of Figures 5 and 6 equal NumPy seed-42 draws, with constants taken from the paper's tables.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861211.1/PMC13861211.1.pdf [page 26], y 'p26-fam0' | `rng = np.random.default_rng(12)`, then `377.2072422911184 + -29.7310327622322 * rng.standard_normal(12)` | — | 0–11 | 0 of 11 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861211.1/PMC13861211.1.pdf [page 26], y 'p26-fam0' | `rng = np.random.default_rng(12)`, then `337.3637868927118 + -20.309100867460465 * rng.standard_normal(24)` | — | 12–23 | 0 of 11 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861211.1/PMC13861211.1.pdf [page 26], y 'p26-fam0' | `rng = np.random.default_rng(12)`, then `301.39348826710875 + -24.3439662150947 * rng.standard_normal(36)` | — | 24–35 | 0 of 11 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861211.1/PMC13861211.1.pdf [page 26], y 'p26-fam0' | `rng = np.random.default_rng(12)`, then `318.97366730095064 + -26.47764030828155 * rng.standard_normal(48)` | — | 36–47 | 0 of 10 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861211.1/PMC13861211.1.pdf [page 26], y 'p26-fam0' | `rng = np.random.default_rng(12)`, then `328.5298853022963 + -26.058026965248516 * rng.standard_normal(60)` | — | 48–59 | 0 of 11 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861211.1/PMC13861211.1.pdf [page 26], y 'p26-fam1' | `rng = np.random.default_rng(12)`, then `385.8599870050404 + -8.760090695935611 * rng.standard_normal(72)` | — | 60–71 | 0 of 11 |
| F1B7 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861211.1/PMC13861211.1.pdf [page 26], y 'p26-fam1' | `rng = np.random.default_rng(12)`, then `379.05985662630826 + -12.205897115745842 * rng.standard_normal(84)` | — | 72–83 | 0 of 12 |
| F1B8 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861211.1/PMC13861211.1.pdf [page 26], y 'p26-fam1' | `rng = np.random.default_rng(12)`, then `360.9165967781988 + -6.946750144436365 * rng.standard_normal(96)` | — | 84–95 | 0 of 11 |
| F1B9 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861211.1/PMC13861211.1.pdf [page 26], y 'p26-fam1' | `rng = np.random.default_rng(12)`, then `342.8845174598584 + -12.997727711972997 * rng.standard_normal(108)` | — | 96–107 | 0 of 11 |
| F1B10 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861211.1/PMC13861211.1.pdf [page 26], y 'p26-fam1' | `rng = np.random.default_rng(12)`, then `303.73630583258245 + -13.171152820900527 * rng.standard_normal(120)` | — | 108–119 | 0 of 12 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Sensors-2026-PMC13861211-10.3390--s26237465-evidence-budget-violins.csv` | the 120 dots of Figure 6: panel, variable, evidence budget, dot (drawing order), PDF x and y (pt), value on the y axis, horizontal offset from the violin centre (x-axis units) |
| `axes.csv` | gridline and tick positions used for the calibration |
| `extract_figure_points.py` | reads the dots and axes from the article PDF (PyMuPDF; `sources/10.3390--s26237465.pdf`) |
| `replay.py` | regenerates the 120 dots and their jitter (NumPy only); writes `compare.csv` |
| `compare.csv` | published, generated (exact) and difference for each dot's height and horizontal offset, with its stream positions |
| `checks.py` | the supporting observations (needs SciPy; PyMuPDF and the PDF for items 3–4) |
| `make_overlays.py`, `overlays/figure_6_overlay.png` | the figure overlay above |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python extract_figure_points.py   # optional: rebuilds the CSV from sources/10.3390--s26237465.pdf
python make_overlays.py           # optional: redraws overlays/ (needs the same PDF)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research received no external funding."
