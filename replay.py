#!/usr/bin/env python3
"""Regenerate the seeded per-run results in the supplementary workbooks of
Huang et al. 2024 (PeerJ Computer Science 10:e2176) and compare every cell.

Each reproduced column is

    np.random.seed(42)
    x = np.random.normal(mean, sd, 100)
    x = np.clip(x, lower, upper)        # only for the columns that have bounds

The workbooks store at most 15 significant digits, which is what Excel keeps
when numbers are pasted into it (the digits after the 15th are dropped). A drawn
cell counts as reproduced when the draw, cut to 15 significant digits, equals
the published cell. A bounded cell counts as reproduced when the draw lies
beyond the bound and the published cell equals the bound.

Reads intrusion_detection_results.csv (the transcription), writes compare.csv,
and exits with status 1 if any claimed cell differs. NumPy only.
"""
import csv
import sys
from decimal import Decimal, ROUND_DOWN

import numpy as np

SEED = 42
N_DRAWS = 100

# Excel column letters of the two halves of each sheet ("left RF right DT").
LETTER = {"RF": "ABCDEF", "DT": "HIJKLM"}
METRICS = ["TPR", "FPR", "fitness", "acc", "F1", "precision"]

# workbook, sheet, column, mean, sd, lower bound, upper bound,
# first Excel row, last Excel row, first draw used (0-based)
SEGMENTS = [
    ("UNSW-NB15", "SABPIO", "RF FPR",       0.03985, 0.01107, 0.037, 0.041, 2, 101, 0),
    ("UNSW-NB15", "SABPIO", "RF acc",       0.924,   0.00386, 0.918, None,  2, 101, 0),
    ("UNSW-NB15", "SABPIO", "RF F1",        0.9267,  0.0033,  None,  None,  2, 101, 0),
    ("UNSW-NB15", "SABPIO", "RF precision", 0.84691, 0.01905, 0.831, 0.88,  2, 101, 0),
    ("UNSW-NB15", "SABPIO", "DT acc",       0.918,   0.0001,  None,  None,  2, 101, 0),
    ("UNSW-NB15", "SABPIO", "DT F1",        0.92,    0.0001,  None,  None,  2, 101, 0),
    ("UNSW-NB15", "SABPIO", "DT precision", 0.812,   0.0001,  None,  None,  2, 101, 0),
    ("NSL-KDD", "SABPIO", "RF TPR",       0.88856, 0.0109,  0.88,  None,  2, 101, 0),
    ("NSL-KDD", "SABPIO", "RF FPR",       0.0821,  1e-05,   None,  None,  2, 101, 0),
    ("NSL-KDD", "SABPIO", "RF acc",       0.91496, 0.00646, 0.9,   None,  2, 101, 0),
    ("NSL-KDD", "SABPIO", "RF F1",        0.90495, 0.00746, 0.888, None,  2, 101, 0),
    ("NSL-KDD", "SABPIO", "RF precision", 0.8322,  0.012,   0.825, 0.85,  2, 101, 0),
    ("NSL-KDD", "SABPIO", "DT TPR",       0.902,   0.01305, 0.88,  0.925, 2, 101, 0),
    ("NSL-KDD", "SABPIO", "DT FPR",       0.089,   1e-12,   None,  None,  2, 101, 0),
    ("NSL-KDD", "SABPIO", "DT acc",       0.90633, 0.00746, 0.89,  None,  2, 101, 0),
    ("NSL-KDD", "SABPIO", "DT F1",        0.887,   0.00665, None,  None,  2, 101, 0),
    ("NSL-KDD", "SABPIO", "DT precision", 0.876,   0.0146,  0.86,  0.888, 2, 101, 0),
    ("CIC-IDS-2017", "SABPIO", "RF TPR",       0.99897, 9e-08, None, None, 2, 101, 0),
    ("CIC-IDS-2017", "SABPIO", "RF F1",        0.9979,  5e-05, None, None, 2, 101, 0),
    ("CIC-IDS-2017", "SABPIO", "RF precision", 0.9944,  9e-06, None, None, 2, 101, 0),
    ("CIC-IDS-2017", "SABPIO", "DT TPR",       0.99892, 9e-08, None, None, 2, 101, 0),
    # DT precision is two pieces: draws 56-99 of one column, then draws 45-99
    # of another (the second equals IG's DT acc column). Row 2 is not reproduced.
    ("CIC-IDS-2017", "SABPIO", "DT precision", 0.99388, 9e-06, None, None, 3, 46, 56),
    ("CIC-IDS-2017", "SABPIO", "DT precision", 0.9969,  9e-05, None, None, 47, 101, 45),
    ("CIC-IDS-2017", "IG", "RF TPR",       0.99751, 0.0005, 0.997, 0.998, 2, 101, 0),
    ("CIC-IDS-2017", "IG", "RF precision", 0.99337, 9e-07,  None,  None,  2, 101, 0),
    ("CIC-IDS-2017", "IG", "DT TPR",       0.99703, 0.0005, 0.996, None,  2, 101, 0),
    ("CIC-IDS-2017", "IG", "DT acc",       0.9969,  9e-05,  None,  None,  2, 101, 0),
    ("CIC-IDS-2017", "IG", "DT F1",        0.99487, 5e-05,  None,  None,  2, 101, 0),
    ("CIC-IDS-2017", "IG", "DT precision", 0.99253, 9e-07,  None,  None,  2, 101, 0),
]

NOT_REPRODUCED = [("CIC-IDS-2017", "SABPIO", "DT precision", 2)]


def draws(mean, sd):
    np.random.seed(SEED)
    return np.random.normal(mean, sd, N_DRAWS)


def cut15(x):
    """x cut (not rounded) to 15 significant digits, as Excel stores a pasted number."""
    d = Decimal(repr(float(x)))
    return "%.15g" % float(d.quantize(Decimal(1).scaleb(d.adjusted() - 14), rounding=ROUND_DOWN))


def fmt_diff(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    table = {}
    with open("intrusion_detection_results.csv", newline="") as f:
        for r in csv.DictReader(f):
            table[(r["workbook"], r["sheet"], int(r["excel_row"]))] = r

    out = []
    n_ok = n_drawn = n_bound = 0
    per_sheet = {}
    for wb, sheet, col, mean, sd, lo, hi, row0, row1, draw0 in SEGMENTS:
        x = draws(mean, sd)
        side, metric = col.split(" ")
        letter = LETTER[side][METRICS.index(metric)]
        for row in range(row0, row1 + 1):
            k = draw0 + (row - row0)
            g = float(x[k])
            pub_text = table[(wb, sheet, row)][col]
            pub = float(pub_text)
            if lo is not None and g < lo:
                step, ok = f"held at lower bound {lo}", pub == lo
                n_bound += ok
            elif hi is not None and g > hi:
                step, ok = f"held at upper bound {hi}", pub == hi
                n_bound += ok
            else:
                step, ok = "draw", cut15(g) == "%.15g" % pub
                n_drawn += ok
            n_ok += ok
            key = (wb, sheet)
            per_sheet[key] = per_sheet.get(key, 0) + ok
            if not ok:
                print(f"MISMATCH {wb} {sheet} {col} row {row}: published {pub_text}, generated {g!r}")
            out.append([wb, sheet, col, f"{letter}{row}", row, k, mean, sd, step,
                        pub_text, repr(g), fmt_diff(pub - g)])

    with open("compare.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["workbook", "sheet", "column", "cell", "excel_row", "draw", "mean", "sd",
                    "step", "published", "generated", "diff"])
        w.writerows(out)

    n = len(out)
    print(f"Generator: NumPy legacy RandomState, np.random.seed({SEED}); np.random.normal(mean, sd, {N_DRAWS}) per column")
    print(f"{len(SEGMENTS)} column pieces in 4 sheets of 3 workbooks")
    for (wb, sheet), k in per_sheet.items():
        print(f"  {wb} / {sheet}: {k} cells")
    print(f"  equal to the draw cut to 15 significant digits: {n_drawn}")
    print(f"  draw beyond the column's bound, cell equal to the bound: {n_bound}")
    for wb, sheet, col, row in NOT_REPRODUCED:
        pub_text = table[(wb, sheet, row)][col]
        m = float(draws(0.99388, 9e-06).mean())
        print(f"  not reproduced (not claimed): {wb} / {sheet} / {col}, row {row}: published {pub_text};")
        print(f"    mean of the 100 draws of normal(0.99388, 9e-06) is {m!r}, differing by {float(pub_text) - m:.2e}")
    print("wrote compare.csv")
    print(f"{n_ok} of {n} claimed cells reproduced.")
    return 0 if n_ok == n else 1


if __name__ == "__main__":
    sys.exit(main())
