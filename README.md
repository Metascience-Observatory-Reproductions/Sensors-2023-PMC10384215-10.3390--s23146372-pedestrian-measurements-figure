# Reproducing data in "Hierarchical Network-Based Tracklets Data Association for Multiple Extended Target Tracking with Intermittent Measurements" with a random number generator

**Summary**

- The 100 plotted "Measurements" points of Figure 8b (page 12), 200 coordinates in all, are reproduced by the default MATLAB / NumPy Mersenne Twister stream (seed 5489, `rand`), within 0.002 axis units. Five rectangles hold 20 points each: for each rectangle, 20 `x` draws, then 20 `y` draws, scaled onto the rectangle.
- The paper presents Figure 8b as the measurement points a pedestrian detector extracted from real PETS2009 video: "Figure 8b shows the extracted measurements." It does not say that the points were generated.
- The rectangle edges drawn in the figure are whole numbers (for example x from 307 to 339, y from 255 to 343), and they are the constants of the recipe `x0 + width * draw`.
- This is a figure, not a table: the match is to plotted positions read from the vector graphics in the PDF, not to printed digits. The screen's own replay kit counts it as "0 of 187 exactly, 187 within the fit tolerance" for that reason; see "Technical notes".

## Paper

Kaiyi Jiang, Yiguo Li, Tianli Ma, Lin Li. "Hierarchical Network-Based Tracklets Data Association for Multiple Extended Target Tracking with Intermittent Measurements." *Sensors* 2023, 23(14), 6372.
DOI: [10.3390/s23146372](https://doi.org/10.3390/s23146372) · Europe PMC: [PMC10384215](https://europepmc.org/article/PMC/PMC10384215)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figure 8 (page 12), panel (b): a scatter plot with the legend entry "Measurements" (axes `x/m` 0–680 and `y/m` 0–576) showing small black dots inside five black rectangles. What the paper says about it:

- Figure 8 caption: "An example of the PETS2009S0CC dataset. The extracted measurement points are fed into the ET-HT filter. Subsequently, following processing with the density-based spatial clustering algorithm, these measurement points can be considered as trajectories depicting pedestrian motion. (a) An example of the PETS 2009S0CC dataset where a pedestrian is obstructed by a street light, and (b) the extracted measurements."
- Section 4.3 (Case 2: Real Data Verification): "The positional data of each pedestrian were obtained with a pedestrian detector with discriminatively trained part-based models [32]." and "In this dataset, we focused on a specific scene featuring six pedestrians walking." and "Figure 8b shows the extracted measurements."
- Data availability: "The data based on School of Electronics and Information Engineering is not universal, so it is not disclosed. Interested readers can contact us directly by email."
- The simulated scenario of Case 1 (Section 4.1) is a different experiment, with its own figure (Figure 3).

`Sensors-2023-PMC10384215-10.3390--s23146372-pedestrian-measurements-figure.csv` holds the 100 points as read from the PDF (`extract_figure.py`): page coordinates in points, converted to axis units with the plot's own tick marks, plus the edges of the rectangle each point lies in. The legend marker is not included.

## Finding

The points equal the output of this MATLAB recipe (axis units, `x/m` and `y/m`; the plotting call is illustrative, the draws are what is reproduced):

```matlab
rng('default');                        % Mersenne Twister, seed 5489
rand(240, 1);                          % 240 draws precede the first point cloud (not explained)
rects = [307 32 255 88;  589 30 253 91;  445 28 315 78;  289 24 303 70;  616 27 256 87];  % x0 width y0 height
for c = 1:5
    x = rects(c,1) + rects(c,2) * rand(20, 1);
    y = rects(c,3) + rects(c,4) * rand(20, 1);
    plot(x, y, 'k.');                  % rectangle c of Figure 8b
end
```

- **Ranges.** Each rectangle is a region in axis units: [307, 339] × [255, 343], [589, 619] × [253, 344], [445, 473] × [315, 393], [289, 313] × [303, 373], [616, 643] × [256, 343]. The points are uniform over their rectangle (`checks.py`, item 4). The rectangles are drawn in the figure as black outlines whose corners are whole numbers (`checks.py`, item 2).
- **Stream positions.** One continuous run of draws 240–439 of the seed-5489 stream: rectangle 1 uses draws 240–259 (`x`) and 260–279 (`y`), rectangle 2 uses 280–319, and so on to 439. Points are paired by index (the *i*-th `x` draw with the *i*-th `y` draw).
- **Derived columns.** None: the values are the positions themselves, not computed from other columns.
- **Disclosure.** The paper does not say these points were generated or simulated. It describes them as extracted by a pedestrian detector from PETS2009 video (Sections 4.3, caption of Figure 8).
- **Tolerance.** `replay.py` accepts a difference of at most 0.002 axis units (about 0.0005 PDF points, the rounding of the stored coordinates). The largest difference seen is 1.39e-03 axis units.

Run `python replay.py`; it prints (last line):

```
200 of 200 plotted coordinates reproduced within 0.002 axis units (seed 5489, draws 240-439)
```

`octave --no-gui --quiet replay.m` prints `200 of 200 plotted coordinates reproduced within 0.002 axis units in MATLAB/Octave`.

## Published vs generated values

Axis units; "published" is the plotted position read from the PDF, "generated" the script's output (3 decimals shown). The first, second and last point of each rectangle are shown; all 100 are in `compare.csv`.

<table>
<tr><th rowspan="2">marker</th><th rowspan="2">rectangle</th><th colspan="2">x/m</th><th colspan="2">y/m</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>1</td><td>309.736</td><td>309.737</td><td>258.322</td><td>258.321</td></tr>
<tr><td>2</td><td>1</td><td>315.399</td><td>315.399</td><td>332.895</td><td>332.895</td></tr>
<tr><td>20</td><td>1</td><td>338.615</td><td>338.615</td><td>272.407</td><td>272.407</td></tr>
<tr><td>21</td><td>2</td><td>589.915</td><td>589.916</td><td>258.426</td><td>258.425</td></tr>
<tr><td>22</td><td>2</td><td>611.322</td><td>611.322</td><td>315.061</td><td>315.059</td></tr>
<tr><td>40</td><td>2</td><td>603.132</td><td>603.133</td><td>265.118</td><td>265.119</td></tr>
<tr><td>41</td><td>3</td><td>449.855</td><td>449.855</td><td>389.228</td><td>389.227</td></tr>
<tr><td>42</td><td>3</td><td>455.946</td><td>455.946</td><td>386.787</td><td>386.786</td></tr>
<tr><td>60</td><td>3</td><td>454.505</td><td>454.506</td><td>328.348</td><td>328.347</td></tr>
<tr><td>61</td><td>4</td><td>289.782</td><td>289.782</td><td>320.627</td><td>320.626</td></tr>
<tr><td>62</td><td>4</td><td>302.468</td><td>302.469</td><td>323.332</td><td>323.331</td></tr>
<tr><td>80</td><td>4</td><td>302.991</td><td>302.992</td><td>315.514</td><td>315.514</td></tr>
<tr><td>81</td><td>5</td><td>627.417</td><td>627.418</td><td>323.756</td><td>323.756</td></tr>
<tr><td>82</td><td>5</td><td>618.544</td><td>618.544</td><td>292.841</td><td>292.840</td></tr>
<tr><td>100</td><td>5</td><td>632.496</td><td>632.496</td><td>261.915</td><td>261.915</td></tr>
</table>

## Figure overlays

Red ring: a published point the generator reproduces. Black `+` (with a white halo, because the dots are black): the generated value, at the point's own position (`python make_overlays.py`). Grey ring: a point that is not reproduced (none here).

![Figure 8b: 100 of 100 points reproduced](overlays/figure_8b_overlay.png)
Figure 8b of Jiang et al. 2023 (CC BY 4.0), with markers added.

![Figure 8b, rectangle 5 close-up: 20 of 20 points reproduced](overlays/figure_8b_zoom_rectangle_5.png)
Figure 8b of Jiang et al. 2023 (CC BY 4.0), close-up of one rectangle, with markers added.

## Supporting observations (`python checks.py`)

1. The figure holds 100 plotted points in 5 rectangles, 20 per rectangle. The text of Section 4.3 speaks of "six pedestrians walking"; the figure has five rectangles.
2. The five rectangles' corners, measured from the PDF, are whole numbers to within 0.0015 axis units; these integers are the recipe constants (`x0`, `width`, `y0`, `height`).
3. All 100 points lie inside their rectangle.
4. Positions inside the rectangles are consistent with uniform draws: Kolmogorov–Smirnov distances 0.093 (`x`) and 0.079 (`y`) against uniform, p = 0.34 and 0.54; correlation of `x` and `y` positions −0.02.
5. `replay.py` also prints the probability that 200 independent uniform values in these rectangles would all fall within 0.002 of one given stream: about 10^−816 (this treats the seed and the starting draw as given). The detector's own estimate, which accounts for searching all seeds and offsets, is about 10^−45 (`forensic_review_rng/findings.v2.json`, not part of this repository).

The paper reports no statistic computed from these points, so there is nothing further to recompute.

## Not explained

- The 240 draws before the first point cloud (draws 0–239) have no counterpart in the figure. Possible explanations: earlier calls in the same script, a different plotting step, or a loop that was not plotted.
- Nothing after draw 439 was found. The detector screened the whole PDF (41 point sequences tested, 10 hits, all in Figure 8b; `forensic_review_rng/run_meta.json`, not part of this repository); no other figure was matched.
- The paper does not explain the five rectangles in Figure 8b, nor why each holds exactly 20 points. A possible innocent explanation, such as a schematic placed in the figure by mistake, cannot be told from the paper.

## Open checks

- Compare Figure 8b numerically with the measurement markers of Figure 9 (page 13, same scene): Figure 9 shows measurements along trajectories, Figure 8b shows five rectangular clouds. Not done here.
- Compare with the PETS2009 S2.L1 ground truth or detections for the cited frames, if the authors' detections are available.
- Look for an earlier version of the work (thesis or conference paper by the same authors). None was searched for here.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF vector-plot screen, 2026-11-17).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- The values are positions in a vector figure. The screen read the page coordinates (PDF points) as float32 and fitted an affine map per block; its replay kit therefore reports "0 of 187 claimed values reproduced (187 more within the screen's fit tolerance)", because its tolerance assumes printed digits. Here the page coordinates are converted to axis units with the axis tick marks, which makes the map the integer recipe above; the kit's 13 points "held at the column's bound" are reproduced too.
- `rand(20,1)` in MATLAB draws 53-bit doubles from the Mersenne Twister, equal to `numpy.random.RandomState(5489).random_sample()`; each `rand` of 20 values consumes 40 32-bit words. Octave loads the state from `mt19937_seed5489_state.txt`.
- `extract_figure.py` needs PyMuPDF and the PDF in `sources/` (not committed); its output is the committed CSV.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10384215.1/PMC10384215.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(5489)`, then `569.7966968412492 + -20.25749536970003 * np.random.random_sample(280)` | `rng('default')`, then `569.7966968412492 + -20.25749536970003 * rand(280, 1)` | 260–279 | 0 of 18 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10384215.1/PMC10384215.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(5489)`, then `570.2570473995764 + -20.948142827181364 * np.random.random_sample(320)` | `rng('default')`, then `570.2570473995764 + -20.948142827181364 * rand(320, 1)` | 300–319 | 0 of 18 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10384215.1/PMC10384215.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(5489)`, then `555.9848258911172 + -17.955683648040395 * np.random.random_sample(360)` | `rng('default')`, then `555.9848258911172 + -17.955683648040395 * rand(360, 1)` | 340–359 | 0 of 18 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10384215.1/PMC10384215.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(5489)`, then `558.7470398666228 + -16.11380768672872 * np.random.random_sample(400)` | `rng('default')`, then `558.7470398666228 + -16.11380768672872 * rand(400, 1)` | 380–399 | 0 of 19 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10384215.1/PMC10384215.1.pdf [page 12], y 'p12-fam0' | `np.random.seed(5489)`, then `569.5663905885225 + -20.027179764530967 * np.random.random_sample(440)` | `rng('default')`, then `569.5663905885225 + -20.027179764530967 * rand(440, 1)` | 420–439 | 0 of 20 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10384215.1/PMC10384215.1.pdf [page 12], x 'p12-fam0' | `np.random.seed(5489)`, then `460.33013058791914 + 7.366441973940741 * np.random.random_sample(260)` | `rng('default')`, then `460.33013058791914 + 7.366441973940741 * rand(260, 1)` | 240–259 | 0 of 18 |
| F1B7 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10384215.1/PMC10384215.1.pdf [page 12], x 'p12-fam0' | `np.random.seed(5489)`, then `525.246230083256 + 6.90594892813867 * np.random.random_sample(300)` | `rng('default')`, then `525.246230083256 + 6.90594892813867 * rand(300, 1)` | 280–299 | 0 of 20 |
| F1B8 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10384215.1/PMC10384215.1.pdf [page 12], x 'p12-fam0' | `np.random.seed(5489)`, then `492.0976016564161 + 6.445638054250612 * np.random.random_sample(340)` | `rng('default')`, then `492.0976016564161 + 6.445638054250612 * rand(340, 1)` | 320–339 | 0 of 19 |
| F1B9 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10384215.1/PMC10384215.1.pdf [page 12], x 'p12-fam0' | `np.random.seed(5489)`, then `456.18668684978525 + 5.524641719991791 * np.random.random_sample(380)` | `rng('default')`, then `456.18668684978525 + 5.524641719991791 * rand(380, 1)` | 360–379 | 0 of 19 |
| F1B10 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10384215.1/PMC10384215.1.pdf [page 12], x 'p12-fam0' | `np.random.seed(5489)`, then `531.4615103545673 + 6.215378922803404 * np.random.random_sample(420)` | `rng('default')`, then `531.4615103545673 + 6.215378922803404 * rand(420, 1)` | 400–419 | 0 of 18 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Sensors-2023-PMC10384215-10.3390--s23146372-pedestrian-measurements-figure.csv` | the 100 plotted points of Figure 8b, read from the PDF |
| `extract_figure.py` | reads the points and rectangles out of the PDF (needs PyMuPDF and `sources/`) |
| `replay.py` | regenerates the points with NumPy, writes `compare.csv`, exits non-zero on a mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `checks.py` | checks that need no generator |
| `make_overlays.py`, `overlays/` | draws the reproduced points and generated values on Figure 8b (needs PyMuPDF, matplotlib and `sources/`) |
| `compare.csv` | published, generated and difference for every coordinate |
| `requirements.txt` | `numpy` |
| `sources/` | local copy of the article PDF (gitignored) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This work was supported in part by the National Natural Science Foundation of China, grant number 82101969, in part by the Regional Innovation Capability Guidance Program Project of Shaan xi Province, grant number 2022QFY01-16, in part by the Key Research and Development Project of Shaan xi Province, grant number 2022GY-242, and in part by the Science and Technology Plan Project of Xian Yang City, grant number 2021ZDYF-SF-0020."
