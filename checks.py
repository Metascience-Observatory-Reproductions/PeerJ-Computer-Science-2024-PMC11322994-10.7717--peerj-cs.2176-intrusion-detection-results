#!/usr/bin/env python3
"""Checks on the published per-run results that need no random-number generator
(check 6 reads compare.csv, written by replay.py).

Reads intrusion_detection_results.csv and training_times.csv.
"""
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_EVEN

import numpy as np

METRICS = ["TPR", "FPR", "fitness", "acc", "F1", "precision"]
COLS = [f"{s} {m}" for s in ("RF", "DT") for m in METRICS]

# The columns replay.py reproduces (workbook, sheet, column).
SEEDED = {
    ("UNSW-NB15", "SABPIO", c) for c in
    ["RF FPR", "RF acc", "RF F1", "RF precision", "DT acc", "DT F1", "DT precision"]
} | {
    ("NSL-KDD", "SABPIO", c) for c in
    ["RF TPR", "RF FPR", "RF acc", "RF F1", "RF precision",
     "DT TPR", "DT FPR", "DT acc", "DT F1", "DT precision"]
} | {
    ("CIC-IDS-2017", "SABPIO", c) for c in ["RF TPR", "RF F1", "RF precision", "DT TPR", "DT precision"]
} | {
    ("CIC-IDS-2017", "IG", c) for c in
    ["RF TPR", "RF precision", "DT TPR", "DT acc", "DT F1", "DT precision"]
}

data = defaultdict(dict)   # (workbook, sheet) -> column -> {row: value}
text = defaultdict(dict)
with open("intrusion_detection_results.csv", newline="") as f:
    for r in csv.DictReader(f):
        key = (r["workbook"], r["sheet"])
        for c in COLS:
            if r[c] != "":
                data[key].setdefault(c, {})[int(r["excel_row"])] = float(r[c])
                text[key].setdefault(c, {})[int(r["excel_row"])] = r[c]


def col(wb, sheet, c):
    d = data[(wb, sheet)][c]
    return np.array([d[k] for k in sorted(d)])


def header(n, title):
    print()
    print(f"{n}. {title}")


# 1 ------------------------------------------------------------------------
header(1, "Accuracy values as counts of correctly classified test records")
print("   A real accuracy is k/N for a whole number k of the N test records. For each workbook,")
print("   N is the smallest number from 1,000 to 200,000 that makes every accuracy cell of the")
print("   first comparison sheet a whole-number count; then every accuracy column is tested.")
for wb, ref_sheet in [("UNSW-NB15", "CPIO"), ("NSL-KDD", "CPIO"), ("CIC-IDS-2017", "CPIO")]:
    ref = np.concatenate([col(wb, ref_sheet, "RF acc"), col(wb, ref_sheet, "DT acc")])
    found = None
    for start in range(1000, 200001, 5000):
        n = np.arange(start, min(start + 5000, 200001))[:, None]
        k = ref[None, :] * n
        ok = np.all(np.abs(k - np.round(k)) < 1e-6, axis=1)
        if ok.any():
            found = int(n[ok.argmax(), 0])
            break
    print(f"   {wb}: N = {found}")
    for (w, sheet), cols in data.items():
        if w != wb:
            continue
        for c in ("RF acc", "DT acc"):
            v = col(w, sheet, c)
            k = v * found
            whole = int(np.sum(np.abs(k - np.round(k)) < 1e-6))
            tag = "  <- reproduced by replay.py" if (w, sheet, c) in SEEDED else ""
            print(f"      {sheet:15s} {c}: {whole:3d} of {len(v)} are k/{found}{tag}")

# 2 ------------------------------------------------------------------------
header(2, "The reproduced columns move together row by row")
print("   Pearson correlation between every pair of reproduced full-length columns, over the rows")
print("   where neither cell sits at the column's minimum or maximum value (the bounds):")
full = [k for k in sorted(SEEDED) if not (k[1] == "SABPIO" and k[0] == "CIC-IDS-2017" and k[2] == "DT precision")]
lowest = 1.0
pairs = 0
for i in range(len(full)):
    for j in range(i + 1, len(full)):
        a, b = col(*full[i]), col(*full[j])
        m = (a > a.min()) & (a < a.max()) & (b > b.min()) & (b < b.max())
        if m.sum() < 10:
            continue
        r = np.corrcoef(a[m], b[m])[0, 1]
        lowest = min(lowest, r)
        pairs += 1
print(f"   {len(full)} columns, {pairs} pairs; lowest correlation {lowest:.9f}")
a, f1, p = col("UNSW-NB15", "SABPIO", "DT acc"), col("UNSW-NB15", "SABPIO", "DT F1"), col("UNSW-NB15", "SABPIO", "DT precision")
print(f"   UNSW-NB15 SABPIO, DT: F1 - acc = 0.002 in {int(np.sum(np.abs(f1 - a - 0.002) < 1e-12))} of 100 rows; "
      f"acc - precision = 0.106 in {int(np.sum(np.abs(a - p - 0.106) < 1e-12))} of 100 rows")

# 3 ------------------------------------------------------------------------
header(3, "The SPIO sheet's RF half is the same in the UNSW-NB15 and NSL-KDD workbooks")
same = total = 0
for c in COLS[:6]:
    u, n = data[("UNSW-NB15", "SPIO")][c], data[("NSL-KDD", "SPIO")][c]
    rows = sorted(set(u) & set(n))
    same += sum(u[r] == n[r] for r in rows)
    total += len(rows)
print(f"   RF TPR to RF precision, Excel rows 2-100: {same} of {total} cells identical "
      f"(UNSW-NB15 has {len(data[('UNSW-NB15', 'SPIO')]['RF acc'])} rows, NSL-KDD {len(data[('NSL-KDD', 'SPIO')]['RF acc'])})")
u, n = data[("UNSW-NB15", "SPIO")]["DT acc"], data[("NSL-KDD", "SPIO")]["DT acc"]
print(f"   DT acc, rows 2-100: {sum(u[r] == n[r] for r in range(2, 101))} of 99 identical")
v = col("NSL-KDD", "SPIO", "RF acc") * 175341
print(f"   NSL-KDD SPIO RF acc: {int(np.sum(np.abs(v - np.round(v)) < 1e-6))} of 99 are k/175341 (the UNSW-NB15 count, see check 1)")

# 4 ------------------------------------------------------------------------
header(4, "CIC-IDS-2017: SABPIO's DT precision repeats IG's DT accuracy")
s, g = data[("CIC-IDS-2017", "SABPIO")]["DT precision"], data[("CIC-IDS-2017", "IG")]["DT acc"]
print(f"   rows 47-101: {sum(s[r] == g[r] for r in range(47, 102))} of 55 identical; "
      f"rows 2-46: {sum(s[r] == g[r] for r in range(2, 47))} of 45")

# 5 ------------------------------------------------------------------------
header(5, "Numbers in the Results text against the workbook columns")
print("   'mean' and 'SD' are the column's mean and population SD (the sheets use STDEVP);")
print("   'normal()' is the mean and sd in replay.py's recipe for that column.")
# workbook, sheet, column, text, stated value (and SD) as a fraction, decimals, normal() mean and sd
claims = [
    ("UNSW-NB15", "SABPIO", "DT F1", "0.920 in the DT classifier", (0.920,), 3, (0.92, 0.0001)),
    ("UNSW-NB15", "SABPIO", "RF F1", "0.927 in the RF classifier", (0.927,), 3, (0.9267, 0.0033)),
    ("NSL-KDD", "SABPIO", "DT TPR", "DR of 90.2% (+-1.3%)", (0.902, 0.013), 3, (0.902, 0.01305)),
    ("NSL-KDD", "SABPIO", "DT acc", "90.6% (+-0.7%)", (0.906, 0.007), 3, (0.90633, 0.00746)),
    ("NSL-KDD", "SABPIO", "RF acc", "91.5% (+-0.6%)", (0.915, 0.006), 3, (0.91496, 0.00646)),
    ("NSL-KDD", "SABPIO", "DT F1", "0.887 in the DT classifier", (0.887,), 3, (0.887, 0.00665)),
    ("NSL-KDD", "SABPIO", "RF F1", "0.904 in the RF classifier", (0.904,), 3, (0.90495, 0.00746)),
    ("CIC-IDS-2017", "SABPIO", "DT TPR", "99.892% (DT)", (0.99892,), 5, (0.99892, 9e-08)),
    ("CIC-IDS-2017", "SABPIO", "RF TPR", "99.897% (RF)", (0.99897,), 5, (0.99897, 9e-08)),
    ("CIC-IDS-2017", "SABPIO", "DT acc", "achieving 99.72%", (0.9972,), 4, None),
    ("CIC-IDS-2017", "SABPIO", "RF acc", "99.80%", (0.9980,), 4, None),
    ("CIC-IDS-2017", "SABPIO", "DT precision", "and 99.38%", (0.9938,), 4, (0.99388, 9e-06)),
    ("CIC-IDS-2017", "SABPIO", "RF precision", "overall accuracy of 99.44%", (0.9944,), 4, (0.9944, 9e-06)),
    ("CIC-IDS-2017", "SABPIO", "DT F1", "0.996 in the DT classifier", (0.996,), 3, None),
    ("CIC-IDS-2017", "SABPIO", "RF F1", "0.998 in the RF classifier", (0.998,), 3, (0.9979, 5e-05)),
]


def agree(stated, vals, d):
    return all(abs(round(v, d) - s) < 1e-9 for s, v in zip(stated, vals))


n_mean = n_par = n_par_only = 0
print(f"   {'workbook':13s} {'column':13s} {'text':27s} {'mean':>8s} {'SD':>8s} {'normal()':>17s}  text equals")
for wb, sheet, c, quote, stated, d, par in claims:
    v = col(wb, sheet, c)
    m = agree(stated, (v.mean(), v.std()), d)
    p = par is not None and agree(stated, par, d)
    n_mean += m
    n_par += p
    n_par_only += p and not m
    ptxt = "not reproduced" if par is None else f"{par[0]}, {par[1]}"
    eq = " and ".join(x for x, y in (("column", m), ("normal() mean", p)) if y) or "neither"
    print(f"   {wb:13s} {c:13s} {quote:27s} {v.mean():8.5f} {v.std():8.5f} {ptxt:>17s}  {eq}")
print(f"   {len(claims)} numbers: {n_mean} equal the column's mean (and SD), {n_par} equal the normal() mean"
      f" (and sd); {n_par_only} equal only the normal() parameters")
print("   (CIC-IDS-2017 DT precision: normal() mean of the first piece; the second piece has mean 0.9969.)")

tt = defaultdict(lambda: defaultdict(list))
with open("training_times.csv", newline="") as f:
    for r in csv.DictReader(f):
        for k in ("traintime", "testtime", "all features traintime", "all features testtime"):
            if r[k]:
                tt[r["sheet"]][k].append(float(r[k]))
s = tt["SABPIO"]
print("   UNSW-NB15 times (RF), not among the reproduced cells: text 'before feature selection was 1.21 s',")
print(f"   column mean {np.mean(s['all features traintime']):.4f} s; 'reduced to 0.29 s', mean {np.mean(s['traintime']):.4f} s; "
      f"'testing time decreased from 0.096 to 0.068 s', means {np.mean(s['all features testtime']):.4f} and {np.mean(s['testtime']):.4f} s")

# 6 ------------------------------------------------------------------------
header(6, "Cut, not rounded, to 15 significant digits (reads compare.csv)")


def sig15(x, mode):
    d = Decimal(x)
    return "%.15g" % float(d.quantize(Decimal(1).scaleb(d.adjusted() - 14), rounding=mode))


drawn = cut_only = round_only = 0
with open("compare.csv", newline="") as f:
    for r in csv.DictReader(f):
        if r["step"] != "draw":
            continue
        drawn += 1
        pub = "%.15g" % float(r["published"])
        c, rd = sig15(r["generated"], ROUND_DOWN) == pub, sig15(r["generated"], ROUND_HALF_EVEN) == pub
        cut_only += c and not rd
        round_only += rd and not c
print(f"   {drawn} drawn cells; {cut_only} match only when cut (rounding would change the 15th digit), "
      f"{round_only} match only when rounded")

# 7 ------------------------------------------------------------------------
header(7, "Fitness against Eq. 8, Fitness = (1 + lambda * Num_SF) / (TPR + 1 - FPR)")
print("   lambda implied by each row of the SABPIO sheets, with Num_SF = the number of features the")
print("   supplement's code lists for SABPIO (6 UNSW-NB15, 6 NSL-KDD, 8 CIC-IDS-2017):")
for wb, nsf in [("UNSW-NB15", 6), ("NSL-KDD", 6), ("CIC-IDS-2017", 8)]:
    for side in ("RF", "DT"):
        t, f, fit = (col(wb, "SABPIO", f"{side} {m}") for m in ("TPR", "FPR", "fitness"))
        lam = (fit * (t + 1 - f) - 1) / nsf
        print(f"   {wb:13s} {side}: lambda from {lam.min():.6f} to {lam.max():.6f}")

# 8 ------------------------------------------------------------------------
header(8, "Figures 6-8 and 10-15 against the workbooks (reads figure_comparison.csv, written by make_overlays.py)")
print("   Bar height read from the article PDF against the mean of the same workbook column; tolerance")
print("   two pixels (raster panels, in percentage points) or 0.0005 (vector F1 figures, Figs 8, 12, 15).")
with open("figure_comparison.csv", newline="") as f:
    fc = list(csv.DictReader(f))
panels = defaultdict(list)
for r in fc:
    panels[(r["figure"], r["panel"], r["metric"])].append(r)
print(f"   {'figure':7s} {'metric':17s} {'bars':>4s} {'= file mean':>11s} {'reproduced-column bars':>23s} {'tolerance':>9s}")
for (fig, pan, met), rs in panels.items():
    rep = [r for r in rs if int(r["reproduced_cells"])]
    ok = sum(r["bar_equals_file_mean"] == "yes" for r in rs)
    rep_ok = sum(r["bar_equals_file_mean"] == "yes" for r in rep)
    print(f"   {fig + pan:7s} {met:17s} {len(rs):4d} {ok:11d} {f'{rep_ok} of {len(rep)}':>23s} {rs[0]['tolerance']:>9s}")
print(f"   total: {sum(r['bar_equals_file_mean'] == 'yes' for r in fc)} of {len(fc)} bars equal the workbook column mean")
print("   Bars of reproduced columns that differ from the column mean, or whose column mean and normal() mean")
print("   differ by more than the tolerance:")
for r in fc:
    if r["normal_mean"] and (abs(float(r["file_mean"]) - float(r["normal_mean"])) > float(r["tolerance"])
                             or r["bar_equals_file_mean"] == "no"):
        errs = [abs(float(x)) for x in (r["figure_error_up"], r["figure_error_down"]) if x]
        e = f"{np.mean(errs):.5f}" if errs else "not readable"
        print(f"     Fig {r['figure']}{r['panel']} {r['classifier']} {r['method']} {r['metric']}: bar {r['figure_bar']}, column mean "
              f"{r['file_mean']}, normal() mean {r['normal_mean']}; error bar {e}, column SD {r['file_sd_population']}, "
              f"normal() sd {r['normal_sd']}")
print("   Bars of the other columns that differ from their own column's mean, with the nearest workbook column:")
for r in fc:
    if r["bar_equals_file_mean"] == "no" and not int(r["reproduced_cells"]):
        print(f"     Fig {r['figure']}{r['panel']} {r['classifier']} {r['method']} {r['metric']}: bar {r['figure_bar']}, own column "
              f"{r['file_mean']} (diff {r['bar_minus_file_mean']}); nearest: {r['nearest_file_column']} (diff {r['bar_minus_nearest_mean']})")
