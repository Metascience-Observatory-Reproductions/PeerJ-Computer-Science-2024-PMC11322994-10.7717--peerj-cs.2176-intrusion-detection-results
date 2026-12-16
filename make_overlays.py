#!/usr/bin/env python3
"""Compare the workbooks' per-run results with the bar charts of the article
(Figures 6-8 and 10-15) and draw the comparison on the published figures.

Every figure plots, for six feature-selection methods and two classifiers
(Decision Tree left, Random Forest right), a bar at the mean of 100 runs and an
error bar for their standard deviation. This script

  * reads each bar's height and the ends of its error bar from the article PDF
    (sources/peerj-cs-2176.pdf): Figures 8, 12 and 15 are vector drawings, read
    from the PDF's drawing commands; the others are embedded raster images, read
    pixel by pixel;
  * recomputes the mean and the population SD (the sheets' own STDEVP rows) of
    the same column from intrusion_detection_results.csv;
  * writes figure_comparison.csv (one row per bar) and one image per figure,
    overlays/figure_<N>_overlay.png: the figure as published above, and the same
    figure with the workbook mean (open circle) and mean +- SD (caps) drawn on
    each bar below; red for columns that replay.py reproduces, blue for the
    others.

Axis calibration uses only the figures' own labelled ticks (constants below).
Run with --ticks to draw a short mark at every labelled tick instead (used to
check the calibration; not part of the final images).

Reads compare.csv (written by replay.py). NumPy, PyMuPDF and matplotlib only.
"""
import csv
import sys
from collections import defaultdict

import fitz
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PDF = "sources/peerj-cs-2176.pdf"
ZOOM = 6.0                      # vector figures rendered at 6 pixels per point
SHOW_TICKS = "--ticks" in sys.argv

METHODS = {
    "UNSW-NB15": ["SABPIO", "CPIO", "SPIO", "XGBoost", "PSO", "ARM"],
    "NSL-KDD": ["SABPIO", "CPIO", "SPIO", "IG", "PSO", "ARM"],
    "CIC-IDS-2017": ["SABPIO", "CPIO", "SPIO", "AdaBoost + EFS", "IG", "WOA"],
}
METRIC_NAME = {"TPR": "detection rate", "FPR": "false alarm rate", "acc": "accuracy",
               "precision": "precision", "F1": "F1-score"}

# Raster figures: the embedded image (PDF page, image xref) and, per panel, the
# Excel-free calibration measured on that image (pixel rows of the centres of two
# labelled major ticks, 3 px thick, with their labels), the pixel columns of the
# left and right frame lines, and the top row of the legend box (bars are read
# above it). Panel (a) is the left half of the image, (b) the right half.
RASTER = [
    # Figure 6, UNSW-NB15. (a) ticks "100%" at row 19 and "0%" at row 1060.
    # (b) ticks "16%" at row 19 and "0%" at row 1060.
    dict(fig="6", page=22, xref=114, workbook="UNSW-NB15", panels=[
        dict(label="a", metric="TPR", y_hi=19.0, v_hi=100.0, y_lo=1060.0, v_lo=0.0,
             left=158, right=1572, legend_top=990, ticks=np.arange(0, 101, 10)),
        dict(label="b", metric="FPR", y_hi=19.0, v_hi=16.0, y_lo=1060.0, v_lo=0.0,
             left=1863, right=3291, legend_top=990, ticks=np.arange(0, 17, 2)),
    ]),
    # Figure 7, UNSW-NB15. Both panels: ticks "100%" at row 19 and "0%" at row 1068.
    dict(fig="7", page=23, xref=123, workbook="UNSW-NB15", panels=[
        dict(label="a", metric="acc", y_hi=19.0, v_hi=100.0, y_lo=1068.0, v_lo=0.0,
             left=158, right=1575, legend_top=995, ticks=np.arange(0, 101, 10)),
        dict(label="b", metric="precision", y_hi=19.0, v_hi=100.0, y_lo=1068.0, v_lo=0.0,
             left=1875, right=3291, legend_top=995, ticks=np.arange(0, 101, 10)),
    ]),
    # Figure 10, NSL-KDD. (a) "100%" at row 20, "0%" at row 1051.5;
    # (b) "12%" at row 20, "0%" at row 1051.5.
    dict(fig="10", page=25, xref=136, workbook="NSL-KDD", panels=[
        dict(label="a", metric="TPR", y_hi=20.0, v_hi=100.0, y_lo=1051.5, v_lo=0.0,
             left=163, right=1607, legend_top=972, ticks=np.arange(0, 101, 10)),
        dict(label="b", metric="FPR", y_hi=20.0, v_hi=12.0, y_lo=1051.5, v_lo=0.0,
             left=1851, right=3291, legend_top=972, ticks=np.arange(0, 13, 2)),
    ]),
    # Figure 11, NSL-KDD. Both panels: "100%" at row 20, "0%" at row 1054.
    dict(fig="11", page=25, xref=137, workbook="NSL-KDD", panels=[
        dict(label="a", metric="acc", y_hi=20.0, v_hi=100.0, y_lo=1054.0, v_lo=0.0,
             left=163, right=1611, legend_top=973, ticks=np.arange(0, 101, 10)),
        dict(label="b", metric="precision", y_hi=20.0, v_hi=100.0, y_lo=1054.0, v_lo=0.0,
             left=1856, right=3291, legend_top=973, ticks=np.arange(0, 101, 10)),
    ]),
    # Figure 13, CIC-IDS-2017. (a) "100.00%" at row 19, "0.00%" at row 1040;
    # (b) "3.00%" at row 42, "0.00%" at row 1040.
    dict(fig="13", page=26, xref=145, workbook="CIC-IDS-2017", panels=[
        dict(label="a", metric="TPR", y_hi=19.0, v_hi=100.0, y_lo=1040.0, v_lo=0.0,
             left=199, right=1602, legend_top=969, ticks=np.arange(0, 101, 10)),
        dict(label="b", metric="FPR", y_hi=42.0, v_hi=3.0, y_lo=1040.0, v_lo=0.0,
             left=1887, right=3291, legend_top=969, ticks=np.arange(0, 3.01, 0.3)),
    ]),
    # Figure 14, CIC-IDS-2017. Both panels: "100.00%" at row 19, "0.00%" at row 1043.
    dict(fig="14", page=27, xref=153, workbook="CIC-IDS-2017", panels=[
        dict(label="a", metric="acc", y_hi=19.0, v_hi=100.0, y_lo=1043.0, v_lo=0.0,
             left=199, right=1598, legend_top=972, ticks=np.arange(0, 101, 10)),
        dict(label="b", metric="precision", y_hi=19.0, v_hi=100.0, y_lo=1043.0, v_lo=0.0,
             left=1891, right=3291, legend_top=972, ticks=np.arange(0, 101, 10)),
    ]),
]

# Vector figures (F1-score, axis 0.0 to 1.0): the page and the PDF y coordinates
# (points) of the major ticks labelled "1.0" and "0.0". The tick labels are drawn
# as glyph outlines, so they are read from the figure, not from the PDF's text.
VECTOR = [
    dict(fig="8", page=23, workbook="UNSW-NB15", y_hi=345.92, y_lo=500.71,
         clip=(178, 336, 410, 512)),
    dict(fig="12", page=26, workbook="NSL-KDD", y_hi=90.10, y_lo=247.05,
         clip=(176, 80, 410, 259)),
    dict(fig="15", page=27, workbook="CIC-IDS-2017", y_hi=337.48, y_lo=495.17,
         clip=(176, 327, 410, 507)),
]


# --------------------------------------------------------------------------- data
def load_file_stats():
    vals = defaultdict(list)
    with open("intrusion_detection_results.csv", newline="") as f:
        for r in csv.DictReader(f):
            for side in ("RF", "DT"):
                for m in ("TPR", "FPR", "acc", "F1", "precision"):
                    v = r[f"{side} {m}"]
                    if v != "":
                        vals[(r["workbook"], r["sheet"], side, m)].append(float(v))
    stats = {k: (float(np.mean(v)), float(np.std(v)), len(v)) for k, v in vals.items()}
    reproduced = defaultdict(int)
    params = defaultdict(set)
    with open("compare.csv", newline="") as f:
        for r in csv.DictReader(f):
            side, m = r["column"].split(" ")
            reproduced[(r["workbook"], r["sheet"], side, m)] += 1
            params[(r["workbook"], r["sheet"], side, m)].add((float(r["mean"]), float(r["sd"])))
    return stats, reproduced, params


# ------------------------------------------------------------------ raster reading
def is_fill(px):
    return (px.max(-1) - px.min(-1) >= 18) & (px.min(-1) >= 100)


def is_dark(px):
    return px.max(-1) < 110


def read_raster_panel(a, p):
    """Bars of one raster panel: list of dicts with pixel x range, top row, error-bar rows."""
    top_scan = int(p["y_hi"]) - 15
    cols = []
    for x in range(p["left"] + 16, p["right"] - 4):
        col = a[top_scan:p["legend_top"], x]
        f = np.where(is_fill(col))[0]
        cols.append((x, top_scan + f[0], col[f[0]]) if len(f) else (x, None, None))
    groups, cur = [], []
    for x, y, c in cols:
        if y is None:
            if cur:
                groups.append(cur)
            cur = []
            continue
        if cur and np.abs(c - cur[-1][2]).max() > 40:
            groups.append(cur)
            cur = []
        cur.append((x, y, c))
    if cur:
        groups.append(cur)
    # the error bar's vertical line splits a bar's columns in two: join pieces of
    # the same fill colour separated by a few columns
    joined = []
    for g in [g for g in groups if len(g) >= 5]:
        if joined and g[0][0] - joined[-1][-1][0] <= 20 and np.abs(
                np.median([c for _, _, c in g], axis=0)
                - np.median([c for _, _, c in joined[-1]], axis=0)).max() <= 30:
            joined[-1] = joined[-1] + g
        else:
            joined.append(g)
    groups = [g for g in joined if len(g) > 40]
    bars = []
    for g in groups:
        x0, x1 = g[0][0], g[-1][0]
        w = x1 - x0
        xc = (x0 + x1) / 2
        tops = []
        for x, y, c in g:
            if abs(x - xc) < 12 or x - x0 < 0.15 * w or x1 - x < 0.15 * w:
                continue
            o = y - 1
            while o > 0 and is_dark(a[o, x]):
                o -= 1
            tops.append((o + 1 + y - 1) / 2)          # centre of the bar's top outline
        top = float(np.median(tops))
        # error bar: the column near the centre with the longest dark run upward
        best = None
        for x in range(int(xc) - 10, int(xc) + 11):
            fy = next((y for xx, y, c in g if xx == x), None)
            if fy is None:
                continue
            o = fy - 1
            while o > 0 and is_dark(a[o, x]):
                o -= 1
            d = fy
            while d < p["legend_top"] and is_dark(a[d, x]):
                d += 1
            if best is None or (fy - o) > best[0]:
                best = (fy - o, o + 1, d - 1, x)
        run, up, dn, xe = best
        outline = top - (up - 0.5) if up is not None else 0
        bars.append(dict(x0=x0, x1=x1, xc=xc, top=top,
                         err_up=up + 1.0 if top - (up + 1.0) > 2.0 else None,
                         err_dn=dn - 1.0 if (dn - 1.0) - top > 2.0 else None,
                         colour=np.median([c for _, _, c in g], axis=0)))
    return bars


# ------------------------------------------------------------------ vector reading
def read_vector_figure(page, v):
    bars, caps = [], []
    for d in page.get_drawings():
        r = d["rect"]
        if not (v["clip"][0] < r.x0 < v["clip"][2] and v["clip"][1] < r.y0 < v["clip"][3]):
            continue
        if d.get("fill") and d["items"][0][0] == "re" and 10 < r.width < 20 \
                and abs(r.y1 - v["y_lo"]) < 0.05 and r.height > 3:
            bars.append(dict(x0=r.x0, x1=r.x1, xc=(r.x0 + r.x1) / 2, top=r.y0, colour=d["fill"]))
        elif d.get("color") and d["items"][0][0] == "l" and r.height < 0.01 \
                and 2.5 < r.width < 3.0 and abs((d.get("width") or 0) - 0.2) < 0.05:
            caps.append(((r.x0 + r.x1) / 2, r.y0))
    bars.sort(key=lambda b: b["x0"])
    for b in bars:
        ys = [y for x, y in caps if abs(x - b["xc"]) < 0.3]
        b["err_up"] = min(ys) if ys else None
        b["err_dn"] = max(ys) if ys else None
    return bars


# --------------------------------------------------------------------- comparison
def compare(fig, panel_label, workbook, metric, bars, to_value, scale, tol, stats, reproduced, params):
    assert len(bars) == 12, (fig, panel_label, len(bars))
    rows = []
    for i, b in enumerate(bars):
        side = "DT" if i < 6 else "RF"
        method = METHODS[workbook][i % 6]
        key = (workbook, method, side, metric)
        mean, sd, n = stats[key]
        fig_mean = to_value(b["top"])
        fig_up = to_value(b["err_up"]) - fig_mean if b["err_up"] is not None else None
        fig_dn = fig_mean - to_value(b["err_dn"]) if b["err_dn"] is not None else None
        par = params.get(key, set())
        # the workbook column (any method, either classifier) whose mean is nearest the bar
        near = min(((abs(fig_mean - st[0] * scale), k) for k, st in stats.items()
                    if k[0] == workbook and k[3] == metric))
        rows.append(dict(
            figure=fig, panel=panel_label, workbook=workbook, classifier=side, method=method,
            metric=metric, n_rows=n, reproduced_cells=reproduced.get(key, 0),
            file_mean=mean * scale, file_sd=sd * scale,
            normal_mean=(next(iter(par))[0] * scale) if len(par) == 1 else None,
            normal_sd=(next(iter(par))[1] * scale) if len(par) == 1 else None,
            nearest=f"{near[1][1]} {near[1][2]}", nearest_diff=fig_mean - stats[near[1]][0] * scale,
            figure_mean=fig_mean, figure_err_up=fig_up, figure_err_down=fig_dn,
            diff=fig_mean - mean * scale, tolerance=tol,
            agrees=abs(fig_mean - mean * scale) <= tol, bar=b))
    return rows


def fmt(x, d=5):
    return "" if x is None else f"{x:.{d}f}"


# ------------------------------------------------------------------------ drawing
def draw(fig_id, image, panels_rows, out_path, title, tick_marks):
    """image: HxWx3 array; panels_rows: list of (rows, to_pixel)."""
    h, w = image.shape[:2]
    if h > 0.6 * w:     # a tall single-panel figure: published and overlay side by side
        fig, axes = plt.subplots(1, 2, figsize=(14.0, 7.0 * h / w + 1.6))
    else:               # a wide two-panel figure: published above, overlay below
        fig, axes = plt.subplots(2, 1, figsize=(16.0, 16.0 * 2 * h / w + 1.4))
    for ax in axes:
        ax.imshow(image, interpolation="lanczos")
        ax.set_axis_off()
    axes[0].set_title(f"Figure {fig_id} as published", fontsize=11)
    ax = axes[1]
    for rows, to_pixel, ticks in panels_rows:
        if tick_marks:
            for t in ticks:
                ax.plot([to_pixel.x_axis - 30, to_pixel.x_axis + 30], [to_pixel(t)] * 2, color="m", lw=1)
            continue
        for r in rows:
            b = r["bar"]
            colour = "red" if r["reproduced_cells"] else "blue"
            xm = b["xc"] + 0.28 * (b["x1"] - b["x0"])
            y = to_pixel(r["file_mean"])
            ax.plot([b["x0"], b["x1"]], [y, y], color=colour, lw=0.8)
            ax.plot([xm], [y], marker="o", mfc="none", mec=colour, ms=5, mew=1.2)
            if r["file_sd"] > 0:
                ylo, yhi = to_pixel(r["file_mean"] - r["file_sd"]), to_pixel(r["file_mean"] + r["file_sd"])
                ax.plot([xm, xm], [ylo, yhi], color=colour, lw=1.0)
                cw = 0.08 * (b["x1"] - b["x0"])
                ax.plot([xm - cw, xm + cw], [ylo, ylo], color=colour, lw=1.0)
                ax.plot([xm - cw, xm + cw], [yhi, yhi], color=colour, lw=1.0)
    ax.plot([], [], marker="o", mfc="none", mec="red", color="red", lw=1.0,
            label="workbook mean and mean ± SD, column reproduced by replay.py")
    ax.plot([], [], marker="o", mfc="none", mec="blue", color="blue", lw=1.0,
            label="workbook mean and mean ± SD, other columns")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2, fontsize=9, frameon=False)
    ax.set_title(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(out_path, dpi=110, bbox_inches="tight")
    plt.close(fig)


class Calib:
    def __init__(self, y_hi, v_hi, y_lo, v_lo, x_axis, offset=0.0, zoom=1.0):
        self.y_hi, self.v_hi, self.y_lo, self.v_lo = y_hi, v_hi, y_lo, v_lo
        self.x_axis, self.offset, self.zoom = x_axis, offset, zoom

    def value(self, y):            # source coordinate (pixel row or PDF point) -> value
        return self.v_lo + (y - self.y_lo) * (self.v_hi - self.v_lo) / (self.y_hi - self.y_lo)

    def __call__(self, v):         # value -> pixel row of the drawn image
        y = self.y_lo + (v - self.v_lo) * (self.y_hi - self.y_lo) / (self.v_hi - self.v_lo)
        return (y - self.offset) * self.zoom


def main():
    stats, reproduced, params = load_file_stats()
    doc = fitz.open(PDF)
    all_rows = []
    for spec in RASTER:
        info = doc.extract_image(spec["xref"])
        pix = fitz.Pixmap(info["image"])
        if pix.alpha:
            pix = fitz.Pixmap(pix, 0)
        if pix.n < 3:
            pix = fitz.Pixmap(fitz.csRGB, pix)
        a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(int)
        panels_rows = []
        for p in spec["panels"]:
            cal = Calib(p["y_hi"], p["v_hi"], p["y_lo"], p["v_lo"], x_axis=p["left"])
            bars = read_raster_panel(a, p)
            px_per_unit = (p["y_lo"] - p["y_hi"]) / (p["v_hi"] - p["v_lo"])
            tol = round(2.0 / px_per_unit, 4)        # two pixels, in percentage points
            rows = compare(spec["fig"], p["label"], spec["workbook"], p["metric"], bars,
                           cal.value, 100.0, tol, stats, reproduced, params)
            all_rows += rows
            panels_rows.append((rows, cal, p["ticks"]))
        figrows = [r for pr in panels_rows for r in pr[0]]
        title = figure_title(spec["fig"], figrows, "%")
        draw(spec["fig"], a.astype(np.uint8), panels_rows,
             f"overlays/figure_{spec['fig']}_overlay.png", title, SHOW_TICKS)
    for v in VECTOR:
        page = doc[v["page"] - 1]
        bars = read_vector_figure(page, v)
        bars = [b for b in bars if b["top"] < v["y_lo"] - 3]   # the 12 bars, not the legend swatches
        cal_pt = Calib(v["y_hi"], 1.0, v["y_lo"], 0.0, x_axis=0)
        tol = 0.0005
        rows = compare(v["fig"], "", v["workbook"], "F1", bars, cal_pt.value, 1.0, tol,
                       stats, reproduced, params)
        all_rows += rows
        clip = fitz.Rect(*v["clip"])
        pm = page.get_pixmap(clip=clip, matrix=fitz.Matrix(ZOOM, ZOOM))
        img = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3]
        cal_px = Calib(v["y_hi"], 1.0, v["y_lo"], 0.0, x_axis=0, offset=clip.y0, zoom=ZOOM)
        for b in bars:                                           # bar x in image pixels
            b["x0"], b["x1"], b["xc"] = [(b[k] - clip.x0) * ZOOM for k in ("x0", "x1", "xc")]
        cal_px.x_axis = (206.0 - clip.x0) * ZOOM
        title = figure_title(v["fig"], rows, "")
        draw(v["fig"], img, [(rows, cal_px, np.arange(0, 1.01, 0.1))],
             f"overlays/figure_{v['fig']}_overlay.png", title, SHOW_TICKS)

    order = {f: i for i, f in enumerate(["6", "7", "8", "10", "11", "12", "13", "14", "15"])}
    all_rows.sort(key=lambda r: (order[r["figure"]], r["panel"]))
    with open("figure_comparison.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["figure", "panel", "metric", "workbook", "classifier", "method", "n_rows",
                    "reproduced_cells", "file_mean", "file_sd_population", "normal_mean", "normal_sd",
                    "figure_bar", "figure_error_up", "figure_error_down", "bar_minus_file_mean",
                    "bar_minus_normal_mean", "tolerance", "bar_equals_file_mean",
                    "bar_equals_normal_mean", "nearest_file_column", "bar_minus_nearest_mean"])
        for r in all_rows:
            w.writerow([r["figure"], r["panel"], METRIC_NAME[r["metric"]], r["workbook"], r["classifier"],
                        r["method"], r["n_rows"], r["reproduced_cells"], fmt(r["file_mean"]),
                        fmt(r["file_sd"]), fmt(r["normal_mean"]), fmt(r["normal_sd"]), fmt(r["figure_mean"]),
                        fmt(r["figure_err_up"]), fmt(r["figure_err_down"]), fmt(r["diff"]),
                        fmt(None if r["normal_mean"] is None else r["figure_mean"] - r["normal_mean"]),
                        r["tolerance"], "yes" if r["agrees"] else "no",
                        "" if r["normal_mean"] is None else
                        ("yes" if abs(r["figure_mean"] - r["normal_mean"]) <= r["tolerance"] else "no"),
                        r["nearest"], fmt(r["nearest_diff"])])
    n_ok = sum(r["agrees"] for r in all_rows)
    print(f"{len(all_rows)} bars in 9 figures; {n_ok} within tolerance of the workbook column mean")
    print("wrote figure_comparison.csv and overlays/figure_<N>_overlay.png")


def figure_title(fig, rows, unit):
    n_ok = sum(r["agrees"] for r in rows)
    rep = [r for r in rows if r["reproduced_cells"]]
    tol = sorted(set(r["tolerance"] for r in rows))
    tol_txt = " / ".join(f"±{t:g}{unit}" for t in tol)
    return (f"Fig. {fig}: {n_ok} of {len(rows)} bars equal the workbook column mean ({tol_txt}); "
            f"{sum(r['agrees'] for r in rep)} of {len(rep)} bars of reproduced columns")


if __name__ == "__main__":
    main()
