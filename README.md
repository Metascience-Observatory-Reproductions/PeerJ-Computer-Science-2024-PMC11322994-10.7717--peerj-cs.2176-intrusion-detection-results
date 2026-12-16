# Reproducing data in "Integration of simulated annealing into pigeon inspired optimizer algorithm for feature selection in network intrusion detection systems" with a random number generator

**Summary**

- The paper's supplementary "Code and raw data" holds three workbooks of per-run results (100 runs per
  method and classifier). In them, 2,799 cells in 28 columns are reproduced: 10 of the 12 columns of the
  proposed method's (SABPIO) sheet in NSL-KDD, 7 in UNSW-NB15 and 5 in CIC-IDS-2017, and 6 of the 12
  columns of the IG comparison sheet in CIC-IDS-2017.
- Each column is `np.random.seed(42); np.random.normal(mean, sd, 100)`, with round means and SDs
  (for example `0.9267, 0.0033`), and in 12 columns `np.clip` to round bounds. Every column reuses the
  same 100 draws.
- The paper presents these as the outcome of "100 repeated runs" of the DT and RF classifiers, and its
  Results text quotes their means. It does not say any result was simulated.
- Every accuracy column that is not reproduced is an exact count of correct test records (k/175,341,
  k/22,544 or k/113,932). None of the 500 reproduced accuracy cells is.
- The bar charts (Figures 6-8, 10-15) plot 27 bars for reproduced columns that have one `normal()` mean.
  All 27 equal that `normal()` mean. Four of them, in Figures 6b, 8 and 12, are measurably off the
  mean of the column the workbook actually holds, and their error bars equal the `normal()` sd rather
  than the column's SD.

## Paper

Wanwei Huang, Haobin Tian, Sunan Wang, Chaoqin Zhang, Xiaohui Zhang. "Integration of simulated annealing
into pigeon inspired optimizer algorithm for feature selection in network intrusion detection systems".
*PeerJ Computer Science* 10:e2176 (2024). DOI:
[10.7717/peerj-cs.2176](https://doi.org/10.7717/peerj-cs.2176). Europe PMC:
[PMC11322994](https://europepmc.org/article/PMC/PMC11322994).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the paper's Supplemental Information 1, "Code and raw data":
   `peerj-cs-10-2176-s001.zip`, from the PMC Open Access copy
   <https://pmc-oa-opendata.s3.amazonaws.com/PMC11322994.1/peerj-cs-10-2176-s001.zip> (also linked from
   the article page, <https://doi.org/10.7717/peerj-cs.2176>, under Supplemental Information). Unzip it and
   open the folder `raw data/`. The reproduced cells are:
   - `UNSW-NB15.xlsx`, sheet `SABPIO`: B2:B101 (RF FPR), D2:F101 (RF acc, F1, precision), K2:M101
     (DT acc, F1, precision);
   - `NSL-KDD.xlsx`, sheet `SABPIO`: A2:B101 and D2:F101 (RF TPR, FPR, acc, F1, precision), H2:I101 and
     K2:M101 (DT TPR, FPR, acc, F1, precision);
   - `CIC-IDS-2017.xlsx`, sheet `SABPIO`: A2:A101 (RF TPR), E2:F101 (RF F1, precision), H2:H101 (DT TPR),
     M3:M101 (DT precision);
   - `CIC-IDS-2017.xlsx`, sheet `IG`: A2:A101 (RF TPR), F2:F101 (RF precision), H2:H101 (DT TPR),
     K2:M101 (DT acc, F1, precision).

   In each sheet columns A-F are the RF classifier and H-M the DT classifier (header cell G1: "left RF
   right DT"). `intrusion_detection_results.csv` in this repository transcribes the data rows (2-101, or 2-100) of every sheet
   of the three workbooks (columns `RF TPR` to `DT precision`, with the workbook, sheet and Excel row), so
   you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/PeerJ-Computer-Science-2024-PMC11322994-10.7717--peerj-cs.2176-intrusion-detection-results.git
   cd PeerJ-Computer-Science-2024-PMC11322994-10.7717--peerj-cs.2176-intrusion-detection-results
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose stream has not changed between
   NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Generator: NumPy legacy RandomState, np.random.seed(42); np.random.normal(mean, sd, 100) per column
   29 column pieces in 4 sheets of 3 workbooks
     UNSW-NB15 / SABPIO: 700 cells
     NSL-KDD / SABPIO: 1000 cells
     CIC-IDS-2017 / SABPIO: 499 cells
     CIC-IDS-2017 / IG: 600 cells
     equal to the draw cut to 15 significant digits: 2569
     draw beyond the column's bound, cell equal to the bound: 230
     not reproduced (not claimed): CIC-IDS-2017 / SABPIO / DT precision, row 2: published 0.993879065381721;
       mean of the 100 draws of normal(0.99388, 9e-06) is 0.9938790653813436, differing by 3.77e-13
   wrote compare.csv
   2799 of 2799 claimed cells reproduced.
   ```
   Success is the last line `2799 of 2799 claimed cells reproduced.` and exit status 0. It writes
   `compare.csv`: workbook, sheet, column, cell, draw number, recipe step, and published, generated and
   diff for every cell.
5. **Check it by hand, without this repository's code.** Paste into Python:
   ```python
   import numpy as np
   np.random.seed(42)
   f1 = np.random.normal(0.9267, 0.0033, 100)
   np.random.seed(42)
   fpr = np.clip(np.random.normal(0.03985, 0.01107, 100), 0.037, 0.041)
   for i in range(4):
       print("Excel row", i + 2, "F1", f1[i].item(), "FPR", fpr[i].item())
   ```
   It prints:
   ```
   Excel row 2 F1 0.928339156704937 FPR 0.041
   Excel row 3 F1 0.9262437278061351 FPR 0.03831941418603498
   Excel row 4 F1 0.9288373721757323 FPR 0.041
   Excel row 5 F1 0.9317259985261465 FPR 0.041
   ```
   In `UNSW-NB15.xlsx`, sheet `SABPIO`, cells E2:E5 (RF F1) are 0.928339156704937, 0.926243727806135,
   0.928837372175732 and 0.931725998526146, and cells B2:B5 (RF FPR) are 0.041, 0.0383194141860349, 0.041
   and 0.041: the printed values with the digits after the 15th dropped.

## Dataset

The workbooks are the supplement "Supplemental Information 1 Code and raw data." The Data Availability
statement says "The source code is available in the Supplemental File." Each sheet is one feature-selection
method (SABPIO is the paper's method; CPIO, SPIO, XGBoost, PSO, ARM, IG, WOA and AdaBoost + EFS are
comparisons). Its columns are TPR, FPR, fitness, acc, F1 and precision for 100 rows (99 in NSL-KDD's SPIO
sheet), then AVERAGE and STDEVP formulas under them.

The paper describes these values as repeated classifier runs (Experiments and results, "Experimental
results"):

> "Each bar in the figure represents the results and standard deviation obtained from 100 repeated runs of
> the feature subset selected by the algorithm in the DT and RF classifiers."

> "Figure 8 shows the mean and standard deviation of the F1-Score from 100 repeated experimental tests for
> the feature subsets selected by the SABPIO algorithm and other algorithms using the DT and RF
> classifiers. The results indicate that the F1-score achieved by SABPIO is 0.920 in the DT classifier and
> 0.927 in the RF classifier"

The article has no "synthetic" or "seed". "Simulat" occurs only in "simulated annealing", and "random" only
for random numbers and initial positions inside the optimizer, the random forest classifier, "the
randomness of XGBoost" (Table 1), reference titles and "a random sample of 20% of the data in the
CIC-IDS-2017 dataset". The supplement's code
(`SABPIO-code/FeatureSubsetValidation.py`) computes acc, F1 and precision with scikit-learn's
`accuracy_score`, `f1_score` and `precision_score`; it contains no `np.random.normal` call.

## Finding

```python
import numpy as np

SEED = 42
N_RUNS = 100

# Each entry: workbook, sheet, column, normal() mean, normal() sd, lower bound, upper bound.
# Every column restarts the generator at seed 42 and draws 100 normal values;
# where a bound is given, draws beyond it are replaced by the bound (np.clip).
COLUMNS = [
    # UNSW-NB15.xlsx, sheet SABPIO, Excel rows 2-101 (RF in columns A-F, DT in H-M)
    ("UNSW-NB15", "SABPIO", "RF FPR", 0.03985, 0.01107, 0.037, 0.041),
    ("UNSW-NB15", "SABPIO", "RF acc", 0.924, 0.00386, 0.918, None),
    ("UNSW-NB15", "SABPIO", "RF F1", 0.9267, 0.0033, None, None),
    ("UNSW-NB15", "SABPIO", "RF precision", 0.84691, 0.01905, 0.831, 0.88),
    ("UNSW-NB15", "SABPIO", "DT acc", 0.918, 0.0001, None, None),
    ("UNSW-NB15", "SABPIO", "DT F1", 0.92, 0.0001, None, None),
    ("UNSW-NB15", "SABPIO", "DT precision", 0.812, 0.0001, None, None),
    # NSL-KDD.xlsx, sheet SABPIO, Excel rows 2-101
    ("NSL-KDD", "SABPIO", "RF TPR", 0.88856, 0.0109, 0.88, None),
    ("NSL-KDD", "SABPIO", "RF FPR", 0.0821, 1e-05, None, None),
    ("NSL-KDD", "SABPIO", "RF acc", 0.91496, 0.00646, 0.9, None),
    ("NSL-KDD", "SABPIO", "RF F1", 0.90495, 0.00746, 0.888, None),
    ("NSL-KDD", "SABPIO", "RF precision", 0.8322, 0.012, 0.825, 0.85),
    ("NSL-KDD", "SABPIO", "DT TPR", 0.902, 0.01305, 0.88, 0.925),
    ("NSL-KDD", "SABPIO", "DT FPR", 0.089, 1e-12, None, None),
    ("NSL-KDD", "SABPIO", "DT acc", 0.90633, 0.00746, 0.89, None),
    ("NSL-KDD", "SABPIO", "DT F1", 0.887, 0.00665, None, None),
    ("NSL-KDD", "SABPIO", "DT precision", 0.876, 0.0146, 0.86, 0.888),
    # CIC-IDS-2017.xlsx, sheet SABPIO, Excel rows 2-101
    ("CIC-IDS-2017", "SABPIO", "RF TPR", 0.99897, 9e-08, None, None),
    ("CIC-IDS-2017", "SABPIO", "RF F1", 0.9979, 5e-05, None, None),
    ("CIC-IDS-2017", "SABPIO", "RF precision", 0.9944, 9e-06, None, None),
    ("CIC-IDS-2017", "SABPIO", "DT TPR", 0.99892, 9e-08, None, None),
    # CIC-IDS-2017.xlsx, sheet IG, Excel rows 2-101
    ("CIC-IDS-2017", "IG", "RF TPR", 0.99751, 0.0005, 0.997, 0.998),
    ("CIC-IDS-2017", "IG", "RF precision", 0.99337, 9e-07, None, None),
    ("CIC-IDS-2017", "IG", "DT TPR", 0.99703, 0.0005, 0.996, None),
    ("CIC-IDS-2017", "IG", "DT acc", 0.9969, 9e-05, None, None),
    ("CIC-IDS-2017", "IG", "DT F1", 0.99487, 5e-05, None, None),
    ("CIC-IDS-2017", "IG", "DT precision", 0.99253, 9e-07, None, None),
]

for workbook, sheet, column, mean, sd, lower, upper in COLUMNS:
    np.random.seed(SEED)
    values = np.random.normal(mean, sd, N_RUNS)
    if lower is not None or upper is not None:
        values = np.clip(values, lower, upper)
    print(workbook, sheet, column, " ".join(repr(float(v)) for v in values))

# CIC-IDS-2017.xlsx, sheet SABPIO, DT precision, Excel rows 3-101 (row 2 is not reproduced):
# rows 3-46 are draws 56-99 of normal(0.99388, 9e-06),
# rows 47-101 are draws 45-99 of normal(0.9969, 9e-05).
np.random.seed(SEED)
first_piece = np.random.normal(0.99388, 9e-06, N_RUNS)[56:]
np.random.seed(SEED)
second_piece = np.random.normal(0.9969, 9e-05, N_RUNS)[45:]
values = np.concatenate([first_piece, second_piece])
print("CIC-IDS-2017", "SABPIO", "DT precision", " ".join(repr(float(v)) for v in values))
```

- Each reproduced column is 100 normal draws with a round mean and SD, from NumPy's legacy generator
  seeded with 42 before every column. All 28 columns use the same 100 draws, so they rise and fall
  together row by row (check 2).
- The SDs range from 0.01905 down to 1e-12: NSL-KDD's DT FPR is 0.089 with the draw in the 13th decimal
  (0.0890000000004967).
- 12 columns are clipped to round bounds, such as UNSW-NB15 RF FPR to 0.037-0.041. 230 cells sit at a bound.
- CIC-IDS-2017 SABPIO DT precision is two pieces: Excel rows 3-46 are draws 56-99 of
  `normal(0.99388, 9e-06)`, and rows 47-101 are draws 45-99 of `normal(0.9969, 9e-05)`, the same 55 values
  as rows 47-101 of the IG sheet's DT acc.
- The workbooks keep 15 significant digits; the draws match with the digits after the 15th dropped, as
  Excel does with pasted numbers.
- The paper does not say these results were simulated.

To run and check it, see "How to reproduce".

## Published vs generated values

One row per reproduced column; all 2,799 cells are in `compare.csv`. "Generated" is the draw cut to 15
significant digits; an arrow marks a draw beyond the column's bound and the bound printed in its place.

<table>
<tr><th rowspan="2">workbook / sheet</th><th rowspan="2">column</th><th rowspan="2">cells</th><th rowspan="2">normal(mean, sd)</th><th rowspan="2">bounds</th><th colspan="2">first cell</th><th colspan="2">last cell</th><th rowspan="2">cells at a bound</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>UNSW-NB15 / SABPIO</td><td>RF FPR</td><td>B2:B101</td><td>0.03985, 0.01107</td><td>0.037 (lower), 0.041 (upper)</td><td>0.041</td><td>0.0453486256738343 &rarr; 0.041</td><td>0.0372531204335371</td><td>0.0372531204335371</td><td>84</td></tr>
<tr><td>UNSW-NB15 / SABPIO</td><td>RF acc</td><td>D2:D101</td><td>0.924, 0.00386</td><td>0.918 (lower)</td><td>0.925917316630623</td><td>0.925917316630623</td><td>0.923094493665171</td><td>0.923094493665171</td><td>6</td></tr>
<tr><td>UNSW-NB15 / SABPIO</td><td>RF F1</td><td>E2:E101</td><td>0.9267, 0.0033</td><td>&ndash;</td><td>0.928339156704937</td><td>0.928339156704937</td><td>0.925925862459862</td><td>0.925925862459862</td><td>0</td></tr>
<tr><td>UNSW-NB15 / SABPIO</td><td>RF precision</td><td>F2:F101</td><td>0.84691, 0.01905</td><td>0.831 (lower), 0.88 (upper)</td><td>0.856372404614864</td><td>0.856372404614864</td><td>0.842441115109203</td><td>0.842441115109203</td><td>20</td></tr>
<tr><td>UNSW-NB15 / SABPIO</td><td>DT acc</td><td>K2:K101</td><td>0.918, 0.0001</td><td>&ndash;</td><td>0.918049671415301</td><td>0.918049671415301</td><td>0.917976541286662</td><td>0.917976541286662</td><td>0</td></tr>
<tr><td>UNSW-NB15 / SABPIO</td><td>DT F1</td><td>L2:L101</td><td>0.92, 0.0001</td><td>&ndash;</td><td>0.920049671415301</td><td>0.920049671415301</td><td>0.919976541286662</td><td>0.919976541286662</td><td>0</td></tr>
<tr><td>UNSW-NB15 / SABPIO</td><td>DT precision</td><td>M2:M101</td><td>0.812, 0.0001</td><td>&ndash;</td><td>0.812049671415301</td><td>0.812049671415301</td><td>0.811976541286662</td><td>0.811976541286662</td><td>0</td></tr>
<tr><td>NSL-KDD / SABPIO</td><td>RF TPR</td><td>A2:A101</td><td>0.88856, 0.0109</td><td>0.88 (lower)</td><td>0.893974184267822</td><td>0.893974184267822</td><td>0.88600300024621</td><td>0.88600300024621</td><td>20</td></tr>
<tr><td>NSL-KDD / SABPIO</td><td>RF FPR</td><td>B2:B101</td><td>0.0821, 1e-05</td><td>&ndash;</td><td>0.0821049671415301</td><td>0.0821049671415301</td><td>0.0820976541286662</td><td>0.0820976541286662</td><td>0</td></tr>
<tr><td>NSL-KDD / SABPIO</td><td>RF acc</td><td>D2:D101</td><td>0.91496, 0.00646</td><td>0.9 (lower)</td><td>0.918168773428452</td><td>0.918168773428452</td><td>0.913444567118396</td><td>0.913444567118396</td><td>1</td></tr>
<tr><td>NSL-KDD / SABPIO</td><td>RF F1</td><td>E2:E101</td><td>0.90495, 0.00746</td><td>0.888 (lower)</td><td>0.908655487581463</td><td>0.908655487581463</td><td>0.903199979985021</td><td>0.903199979985021</td><td>1</td></tr>
<tr><td>NSL-KDD / SABPIO</td><td>RF precision</td><td>F2:F101</td><td>0.8322, 0.012</td><td>0.825 (lower), 0.85 (upper)</td><td>0.838160569836134</td><td>0.838160569836134</td><td>0.829384954399498</td><td>0.829384954399498</td><td>31</td></tr>
<tr><td>NSL-KDD / SABPIO</td><td>DT TPR</td><td>H2:H101</td><td>0.902, 0.01305</td><td>0.88 (lower), 0.925 (upper)</td><td>0.908482119696796</td><td>0.908482119696796</td><td>0.898938637909454</td><td>0.898938637909454</td><td>7</td></tr>
<tr><td>NSL-KDD / SABPIO</td><td>DT FPR</td><td>I2:I101</td><td>0.089, 1e-12</td><td>&ndash;</td><td>0.0890000000004967</td><td>0.0890000000004967</td><td>0.0889999999997654</td><td>0.0889999999997654</td><td>0</td></tr>
<tr><td>NSL-KDD / SABPIO</td><td>DT acc</td><td>K2:K101</td><td>0.90633, 0.00746</td><td>0.89 (lower)</td><td>0.910035487581463</td><td>0.910035487581463</td><td>0.904579979985021</td><td>0.904579979985021</td><td>1</td></tr>
<tr><td>NSL-KDD / SABPIO</td><td>DT F1</td><td>L2:L101</td><td>0.887, 0.00665</td><td>&ndash;</td><td>0.890303149117524</td><td>0.890303149117524</td><td>0.885439995563055</td><td>0.885439995563055</td><td>0</td></tr>
<tr><td>NSL-KDD / SABPIO</td><td>DT precision</td><td>M2:M101</td><td>0.876, 0.0146</td><td>0.86 (lower), 0.888 (upper)</td><td>0.883252026633964</td><td>0.883252026633964</td><td>0.872575027852722</td><td>0.872575027852722</td><td>31</td></tr>
<tr><td>CIC-IDS-2017 / SABPIO</td><td>RF TPR</td><td>A2:A101</td><td>0.99897, 9e-08</td><td>&ndash;</td><td>0.998970044704273</td><td>0.998970044704273</td><td>0.998969978887158</td><td>0.998969978887158</td><td>0</td></tr>
<tr><td>CIC-IDS-2017 / SABPIO</td><td>RF F1</td><td>E2:E101</td><td>0.9979, 5e-05</td><td>&ndash;</td><td>0.99792483570765</td><td>0.99792483570765</td><td>0.997888270643331</td><td>0.997888270643331</td><td>0</td></tr>
<tr><td>CIC-IDS-2017 / SABPIO</td><td>RF precision</td><td>F2:F101</td><td>0.9944, 9e-06</td><td>&ndash;</td><td>0.994404470427377</td><td>0.994404470427377</td><td>0.994397888715799</td><td>0.994397888715799</td><td>0</td></tr>
<tr><td>CIC-IDS-2017 / SABPIO</td><td>DT TPR</td><td>H2:H101</td><td>0.99892, 9e-08</td><td>&ndash;</td><td>0.998920044704273</td><td>0.998920044704273</td><td>0.998919978887158</td><td>0.998919978887158</td><td>0</td></tr>
<tr><td>CIC-IDS-2017 / SABPIO</td><td>DT precision</td><td>M3:M46</td><td>0.99388, 9e-06</td><td>&ndash;</td><td>0.99387244704229</td><td>0.99387244704229</td><td>0.993877888715799</td><td>0.993877888715799</td><td>0</td></tr>
<tr><td>CIC-IDS-2017 / SABPIO</td><td>DT precision</td><td>M47:M101</td><td>0.9969, 9e-05</td><td>&ndash;</td><td>0.996835214021244</td><td>0.996835214021244</td><td>0.996878887157996</td><td>0.996878887157996</td><td>0</td></tr>
<tr><td>CIC-IDS-2017 / IG</td><td>RF TPR</td><td>A2:A101</td><td>0.99751, 0.0005</td><td>0.997 (lower), 0.998 (upper)</td><td>0.997758357076505</td><td>0.997758357076505</td><td>0.997392706433312</td><td>0.997392706433312</td><td>27</td></tr>
<tr><td>CIC-IDS-2017 / IG</td><td>RF precision</td><td>F2:F101</td><td>0.99337, 9e-07</td><td>&ndash;</td><td>0.993370447042737</td><td>0.993370447042737</td><td>0.993369788871579</td><td>0.993369788871579</td><td>0</td></tr>
<tr><td>CIC-IDS-2017 / IG</td><td>DT TPR</td><td>H2:H101</td><td>0.99703, 0.0005</td><td>0.996 (lower)</td><td>0.997278357076505</td><td>0.997278357076505</td><td>0.996912706433312</td><td>0.996912706433312</td><td>1</td></tr>
<tr><td>CIC-IDS-2017 / IG</td><td>DT acc</td><td>K2:K101</td><td>0.9969, 9e-05</td><td>&ndash;</td><td>0.996944704273771</td><td>0.996944704273771</td><td>0.996878887157996</td><td>0.996878887157996</td><td>0</td></tr>
<tr><td>CIC-IDS-2017 / IG</td><td>DT F1</td><td>L2:L101</td><td>0.99487, 5e-05</td><td>&ndash;</td><td>0.99489483570765</td><td>0.99489483570765</td><td>0.994858270643331</td><td>0.994858270643331</td><td>0</td></tr>
<tr><td>CIC-IDS-2017 / IG</td><td>DT precision</td><td>M2:M101</td><td>0.99253, 9e-07</td><td>&ndash;</td><td>0.992530447042737</td><td>0.992530447042737</td><td>0.992529788871579</td><td>0.992529788871579</td><td>0</td></tr>
</table>

## Figures 6-8 and 10-15 compared with the supplementary workbooks

Each of these figures shows, for each of six methods and both classifiers, a bar with an error bar. The
Results text calls them "the results and standard deviation obtained from 100 repeated runs". `make_overlays.py`
reads every bar's height from the article PDF. Figures 8, 12 and 15 are vector drawings; the others are
embedded raster images, read to two pixels. The axis calibration comes from the figures' labelled ticks
only. Each bar is compared with the mean of the same workbook column (all of its rows), and, for
reproduced columns, with the `normal()` mean of the recipe (`figure_comparison.csv`, check 8):

| figure | metric | workbook | bars | bar = workbook column mean | bars of reproduced columns = column mean | = `normal()` mean | tolerance |
|---|---|---|---|---|---|---|---|
| 6a | detection rate | UNSW-NB15 | 12 | 12 | 0 of 0 | 0 of 0 | ±0.1921 %-points |
| 6b | false alarm rate | UNSW-NB15 | 12 | 11 | 0 of 1 | 1 of 1 | ±0.0307 %-points |
| 7a | accuracy | UNSW-NB15 | 12 | 12 | 2 of 2 | 2 of 2 | ±0.1907 %-points |
| 7b | precision | UNSW-NB15 | 12 | 12 | 2 of 2 | 2 of 2 | ±0.1907 %-points |
| 8 | F1-score | UNSW-NB15 | 12 | 11 | 1 of 2 | 2 of 2 | ±0.0005 |
| 10a | detection rate | NSL-KDD | 12 | 11 | 2 of 2 | 2 of 2 | ±0.1939 %-points |
| 10b | false alarm rate | NSL-KDD | 12 | 12 | 2 of 2 | 2 of 2 | ±0.0233 %-points |
| 11a | accuracy | NSL-KDD | 12 | 7 | 2 of 2 | 2 of 2 | ±0.1934 %-points |
| 11b | precision | NSL-KDD | 12 | 12 | 2 of 2 | 2 of 2 | ±0.1934 %-points |
| 12 | F1-score | NSL-KDD | 12 | 1 | 0 of 2 | 2 of 2 | ±0.0005 |
| 13a | detection rate | CIC-IDS-2017 | 12 | 12 | 4 of 4 | 4 of 4 | ±0.1959 %-points |
| 13b | false alarm rate | CIC-IDS-2017 | 12 | 12 | 0 of 0 | 0 of 0 | ±0.006 %-points |
| 14a | accuracy | CIC-IDS-2017 | 12 | 12 | 1 of 1 | 1 of 1 | ±0.1953 %-points |
| 14b | precision | CIC-IDS-2017 | 12 | 12 | 4 of 4 | 3 of 3 | ±0.1953 %-points |
| 15 | F1-score | CIC-IDS-2017 | 12 | 12 | 2 of 2 | 2 of 2 | ±0.0005 |
| **total** | | | 180 | 161 | 24 of 28 | 27 of 27 | |

- **Reproduced columns.** For most of them the column mean and the `normal()` mean are too close to tell
  apart at the figure's resolution. Where they can be told apart, the bar equals the `normal()` mean
  and the error bar equals the `normal()` sd:
  - Figure 6b, UNSW-NB15 RF SABPIO FAR: the bar is 3.988% against a column mean of 3.895% (clipped to
    3.7-4.1%) and a `normal()` mean of 3.985%. The error bar is ±1.099% against a column SD of 0.191% and a
    `normal()` sd of 1.107%.
  - Figure 8, RF SABPIO F1: the bar is 0.92693 against 0.92636 and 0.92670; the error bar is ±0.00328
    against 0.00298 and 0.00330.
  - Figure 12, DT and RF SABPIO F1: the bars are 0.88711 and 0.90506 against column means of 0.88631 and
    0.90420 and `normal()` means of 0.88700 and 0.90495. The error bars are ±0.00656 and ±0.00744 against
    column SDs of 0.00601 and 0.00667 and `normal()` sds of 0.00665 and 0.00746.
- **Figures 6a, 7, 10b, 11b, 13, 14 and 15** plot the workbook means for all 12 bars, within the tolerance.
- **Figure 12 (NSL-KDD F1)** matches its own column for 1 of 12 bars. Eight of the nine comparison bars
  that differ equal the mean of another column of the workbook, within 0.0002. Examples: the DT IG bar
  equals the IG sheet's RF column, and the DT PSO bar equals the ARM sheet's DT column. The RF SPIO bar
  (0.86566) is 0.0029 from the nearest column.
- **Figure 11a (NSL-KDD accuracy)** matches its own column for 7 of 12 bars. The PSO and ARM bars of both
  classifiers equal the other sheet's column. The RF SPIO bar (87.77%) equals the CPIO sheet's RF column
  (87.73%), not SPIO's (91.50%).
- **Figure 10a, RF SPIO detection rate**: the bar is 80.22% and the column mean 90.26%. No workbook column
  is within 1.6 points.

## Figure overlays

In each lower panel, the open circle is the workbook column's mean and the capped line is mean ± SD
(population SD, as in the sheets' STDEVP rows), drawn to the right of the bar's centre. Red marks a column
that `replay.py` reproduces and blue any other column.

![Fig. 6: published, and with the workbook values drawn on top](overlays/figure_6_overlay.png)

Fig. 6 of Huang et al. 2024 (CC BY 4.0), with the workbook values drawn on top.

![Fig. 7: published, and with the workbook values drawn on top](overlays/figure_7_overlay.png)

Fig. 7 of Huang et al. 2024 (CC BY 4.0), with the workbook values drawn on top.

![Fig. 8: published, and with the workbook values drawn on top](overlays/figure_8_overlay.png)

Fig. 8 of Huang et al. 2024 (CC BY 4.0), with the workbook values drawn on top.

![Fig. 10: published, and with the workbook values drawn on top](overlays/figure_10_overlay.png)

Fig. 10 of Huang et al. 2024 (CC BY 4.0), with the workbook values drawn on top.

![Fig. 11: published, and with the workbook values drawn on top](overlays/figure_11_overlay.png)

Fig. 11 of Huang et al. 2024 (CC BY 4.0), with the workbook values drawn on top.

![Fig. 12: published, and with the workbook values drawn on top](overlays/figure_12_overlay.png)

Fig. 12 of Huang et al. 2024 (CC BY 4.0), with the workbook values drawn on top.

![Fig. 13: published, and with the workbook values drawn on top](overlays/figure_13_overlay.png)

Fig. 13 of Huang et al. 2024 (CC BY 4.0), with the workbook values drawn on top.

![Fig. 14: published, and with the workbook values drawn on top](overlays/figure_14_overlay.png)

Fig. 14 of Huang et al. 2024 (CC BY 4.0), with the workbook values drawn on top.

![Fig. 15: published, and with the workbook values drawn on top](overlays/figure_15_overlay.png)

Fig. 15 of Huang et al. 2024 (CC BY 4.0), with the workbook values drawn on top.

## Supporting observations

From `python checks.py`:

1. **Accuracies as counts.** A real accuracy is k/N for a whole number k of N test records. N = 175,341
   (UNSW-NB15), 22,544 (NSL-KDD) and 113,932 (CIC-IDS-2017) make every accuracy cell of the CPIO sheet a
   whole-number count. With these N, every accuracy column of every comparison sheet is 100 of 100 (or 99
   of 99) whole counts, and so are CIC-IDS-2017 SABPIO's RF and DT acc, which are not reproduced. The five
   reproduced accuracy columns are 0 of 100.
2. **Columns move together.** Among the 27 full-length reproduced columns, every pair correlates at least
   0.999999976 over rows where neither is at its minimum or maximum. In UNSW-NB15 SABPIO's DT half,
   F1 − acc = 0.002 and acc − precision = 0.106 in all 100 rows.
3. **A copied block.** The RF half (TPR to precision) of the NSL-KDD workbook's SPIO sheet, rows 2-100,
   equals the RF half of the UNSW-NB15 workbook's SPIO sheet: 594 of 594 cells. Its accuracies are
   counts out of 175,341, the UNSW-NB15 N, not 22,544.
4. **A shared column.** CIC-IDS-2017 SABPIO DT precision rows 47-101 equal IG DT acc rows 47-101 (55 of
   55).
5. **Text against columns.** Of 15 numbers the Results text gives for SABPIO, 10 equal the column mean
   (and SD) at the printed precision and 10 equal the `normal()` mean (and sd). Four equal only the
   `normal()` parameters: UNSW-NB15 RF F1 "0.927" (column mean 0.92636), NSL-KDD DT DR "90.2% (±1.3%)"
   (column 0.90087 ± 0.01125; `normal(0.902, 0.01305)`), NSL-KDD RF accuracy "91.5% (±0.6%)" (column
   0.91431) and NSL-KDD DT F1 "0.887" (column 0.88631). CIC-IDS-2017 DT precision "99.38%" equals neither
   (column 0.99554).
6. **Cut, not rounded.** Of the 2,569 drawn cells, 1,155 match only when the draw is cut at 15 significant
   digits (rounding would change the last digit); none matches only when rounded.

## Not explained

- **CIC-IDS-2017 SABPIO DT precision, row 2** (0.993879065381721). It is within 3.77e-13 of the mean of
  the 100 draws of `normal(0.99388, 9e-06)` (`replay.py` prints both) but does not equal it.
- **Why the bounds.** The 12 clipped columns have round bounds inside the drawn range; nothing in the
  paper or supplement explains them.
- **The other columns.** Every column of the three workbooks that the recipe does not reproduce (202
  columns, the train and test times included, in 19 files under `screen/`) was screened with
  `rngdetect screen` against every generator and seed of its main index. The 1,785 sequences tested
  (the columns plus their sorted and trend forms) gave no match (`screen/out/`).
- **Figure bars that equal no column of their own.** Figure 12 (9 bars), Figure 11a (5) and Figure 10a (1)
  plot values other than the mean of the column the legend and axis name (see "Figures 6-8 and 10-15
  compared"). Thirteen of these 15 equal the mean of another column of the same workbook. Figure 10a's RF
  SPIO bar and Figure 12's RF SPIO bar equal no workbook column.
- **Fitness.** Equation 8 defines fitness as (1 + λ·Num_SF)/(TPR + 1 − FPR). With the SABPIO feature
  counts in the supplement's code, the λ implied by each row varies within every SABPIO sheet half (for
  example 0.008669 to 0.091820 in UNSW-NB15 RF; check 7), so the fitness columns are not this formula
  of the TPR and FPR columns with one λ.

## Open checks

- The raster figures can only be read to about two pixels, which cannot tell the column mean from the
  `normal()` mean for most reproduced columns. The vector Figures 8, 12 and 15, and Figure 6b, can.
- The accuracy denominators (175,341, 22,544, 113,932) against the stated "ratio of the training set to the
  testing set was 0.8 and 0.2".
- No earlier version (thesis, preprint, conference paper) was found in arXiv or Europe PMC.

## Status

- Found with `rngdetect` version 0.3.0 (PMC Open Access supplementary-spreadsheet screen, 2026-12-12).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values
  entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or
results exactly from a standard random-number generator with a well-known seed. The scripts are
self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do
not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up
were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every cell it reports as
reproduced equals the published value, and any published cell that does not reproduce is listed under
"Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does
not show how they got there. There can be innocent explanations, such as a placeholder table left in by
mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the
paper says about the values and what is still unexplained.

## Technical notes

- NumPy's legacy `normal(mean, sd)` returns `mean + sd * z` with `z` from the polar method; draws come in
  pairs, so reseeding before each column restarts at draw 0. `replay.py` checks `mean + sd * z` against
  each cell, using `np.random.normal` itself.
- A draw counts as reproduced when its first 15 significant digits equal the cell's; a bounded cell when the
  draw is beyond the bound and the cell equals the bound.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | peerj-cs-10-2176-s001.zip, raw data/UNSW-NB15.xlsx, sheet SABPIO | `np.random.seed(42)`, then `np.random.normal(0.9267, 0.0033, 100)` | — | 0–99 | 100 of 100 |
| F1B2 | peerj-cs-10-2176-s001.zip, raw data/UNSW-NB15.xlsx, sheet SABPIO | `np.random.seed(42)`, then `np.random.normal(0.924, 0.00386, 74)` | — | 50–73 | 24 of 24 |
| F1B3 | peerj-cs-10-2176-s001.zip, raw data/UNSW-NB15.xlsx, sheet SABPIO | `np.random.seed(42)`, then `np.random.normal(0.924, 0.00386, 37)` | — | 15–36 | 22 of 22 |
| F1B4 | peerj-cs-10-2176-s001.zip, raw data/UNSW-NB15.xlsx, sheet SABPIO | `np.random.seed(42)`, then `np.random.normal(0.924, 0.00386, 100)` | — | 80–99 | 20 of 20 |
| F1B5 | peerj-cs-10-2176-s001.zip, raw data/UNSW-NB15.xlsx, sheet SABPIO | `np.random.seed(42)`, then `np.random.normal(0.84691, 0.01905, 95)` | — | 80–94 | 15 of 15 |
| F1B6 | peerj-cs-10-2176-s001.zip, raw data/UNSW-NB15.xlsx, sheet SABPIO | `np.random.seed(42)`, then `np.random.normal(0.84691, 0.01905, 13)` | — | 0–12 | 13 of 13 |
| F1B7 | peerj-cs-10-2176-s001.zip, raw data/UNSW-NB15.xlsx, sheet SABPIO | `np.random.seed(42)`, then `np.random.normal(0.84691, 0.01905, 62)` | — | 50–61 | 12 of 12 |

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
| `README.md` | this file |
| `intrusion_detection_results.csv` | transcription of rows 2-101 of every sheet of the three workbooks |
| `training_times.csv` | transcription of the UNSW-NB15 workbook's train and test times (used in check 5) |
| `replay.py` | regenerates the 29 columns and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated and diff for each of the 2,799 cells |
| `checks.py` | checks that need no generator (accuracy counts, correlations, copies, text numbers, fitness, figure comparison) |
| `make_overlays.py` | reads the bars of Figures 6-8 and 10-15 from the article PDF, compares them with the workbook columns, writes `figure_comparison.csv` and `overlays/` |
| `figure_comparison.csv` | one row per bar: figure, panel, method, classifier, workbook mean and SD, `normal()` mean and sd, bar height, error-bar ends |
| `overlays/figure_<N>_overlay.png` | each figure as published and with the workbook means and SDs drawn on it |
| `screen/` | the `rngdetect screen` input and output for every column of the three workbooks |
| `requirements.txt` | `numpy`, `pymupdf`, `matplotlib` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # needs the article PDF at sources/peerj-cs-2176.pdf
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This work was supported by the China Higher Education Institution Industry-University-Research Innovation Fund (Nos. 2021FNB03001 and 2022IT020), the Stabilization Support Program of The Shenzhen Science and Technology Innovation Commission (No. 20231130110921001), and the Key Scientific Research Project of Higher Education Institutions of Henan Province (No. 24A520042). There was no additional external funding received for this study. The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."
