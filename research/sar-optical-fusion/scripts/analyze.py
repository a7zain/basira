"""Exploratory note: how well can Sentinel-1 radar stand in for Sentinel-2 in unusable months?

Author: Ahmed Zainaddin (Basira). Reads data/monthly_series_<site>.csv (from build_series.py) and writes
data/summary.json and figures/fusion_series.png.

For each site:
- a month is optically usable when the clear share is at least 0.5;
- trends (Theil-Sen, per year) for NDVI, BSI and VV backscatter on the months each has;
- the radar-optical relation: Pearson r between VV (dB) and BSI, and between VV and NDVI,
  on usable months;
- a held-out test: hide every 4th usable month, predict its BSI from VV with
  basira.fusion.gap_fill_series fitted on the rest, and report the error. This checks the
  gap-filling honestly before it is used on months that really are missing.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from basira.timelapse import aois
from basira.fusion import gap_fill_series
from basira.series import decimal_year, theil_sen_slope

HERE = Path(__file__).resolve().parents[1]
SITES = ["qiddiya_core", "king_salman_park", "diriyah_gate"]


def load():
    rows = []
    for k in SITES:
        rows += list(csv.DictReader(open(HERE / "data" / f"monthly_series_{k}.csv")))
    for r in rows:
        for k in ("clear_share", "ndvi", "bsi", "vv_db"):
            r[k] = float(r[k]) if r[k] not in ("", "None") else np.nan
    return rows


def site_summary(rows):
    months = [r["month"] for r in rows]
    t = decimal_year(months)
    ndvi = np.array([r["ndvi"] for r in rows])
    bsi = np.array([r["bsi"] for r in rows])
    vv = np.array([r["vv_db"] for r in rows])
    usable = np.nan_to_num(np.array([r["clear_share"] for r in rows]), nan=0) >= 0.5
    usable &= np.isfinite(bsi)

    def corr(a, b):
        ok = usable & np.isfinite(a) & np.isfinite(b)
        return (round(float(np.corrcoef(a[ok], b[ok])[0, 1]), 3), int(ok.sum())) if ok.sum() > 5 else (None, int(ok.sum()))

    # held-out test on usable months
    idx = np.where(usable & np.isfinite(vv))[0]
    test = idx[::4]
    train_valid = usable.copy()
    train_valid[test] = False
    filled, was, r2 = gap_fill_series(np.where(usable, bsi, np.nan), train_valid, vv)
    err = filled[test] - bsi[test]
    err = err[np.isfinite(err)]
    sd_bsi = float(np.nanstd(bsi[usable]))

    gap = ~usable & np.isfinite(vv)
    return {
        "months": len(rows),
        "optical_usable": int(usable.sum()),
        "radar_available": int(np.isfinite(vv).sum()),
        "radar_fills_gap_months": int(gap.sum()),
        "trend_per_year": {
            "ndvi": round(theil_sen_slope(t[usable], ndvi[usable]), 5),
            "bsi": round(theil_sen_slope(t[usable], bsi[usable]), 5),
            "vv_db": round(theil_sen_slope(t, vv), 4),
        },
        "r_vv_bsi": corr(vv, bsi),
        "r_vv_ndvi": corr(vv, ndvi),
        "holdout": {
            "n": int(len(err)),
            "train_r2": None if not np.isfinite(r2) else round(r2, 3),
            "mae_bsi": round(float(np.mean(np.abs(err))), 4) if len(err) else None,
            "sd_bsi": round(sd_bsi, 4),
        },
        "_series": (months, ndvi, bsi, vv, usable),
    }


def figure(summ, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                         "axes.spines.top": False, "axes.spines.right": False})
    keys = SITES
    fig, axes = plt.subplots(len(keys), 1, figsize=(9, 2.6 * len(keys)), sharex=True)
    for ax, k in zip(axes, keys, strict=True):
        months, ndvi, bsi, vv, usable = summ[k]["_series"]
        t = decimal_year(months)
        ax.plot(t[usable], bsi[usable], "o-", ms=2.5, lw=1, color="#b5651d", label="BSI, usable months")
        ax.plot(t[~usable], np.full((~usable).sum(), np.nanmin(bsi[usable]) - 0.01), "|", color="#999",
                ms=8, label="Optical month unusable")
        ax.set_ylabel("BSI", color="#b5651d")
        ax2 = ax.twinx()
        ax2.plot(t, vv, "-", lw=0.9, color="#2b6cb0", alpha=0.8, label="Sentinel-1 VV (dB)")
        ax2.set_ylabel("VV dB", color="#2b6cb0")
        ax2.spines["top"].set_visible(False)
        h = summ[k]["holdout"]
        r = summ[k]["r_vv_bsi"][0]
        ax.set_title(f"{aois.get_aoi(k)['name']}: r(VV, BSI) = {r}, held-out MAE {h['mae_bsi']} vs SD {h['sd_bsi']}",
                     loc="left", fontsize=10)
    lines = axes[0].get_legend_handles_labels()[0] + axes[0].figure.axes[len(keys)].get_legend_handles_labels()[0]
    labels = axes[0].get_legend_handles_labels()[1] + axes[0].figure.axes[len(keys)].get_legend_handles_labels()[1]
    axes[0].legend(lines, labels, loc="upper left", frameon=False, fontsize=8, ncol=3)
    fig.suptitle("Monthly Sentinel-2 bare-ground index and Sentinel-1 radar, 2020-2026", x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150)


def main():
    rows = load()
    summ = {}
    for k in SITES:
        summ[k] = site_summary([r for r in rows if r["site"] == k])
    (HERE / "figures").mkdir(exist_ok=True)
    figure(summ, HERE / "figures" / "fusion_series.png")
    out = {k: {kk: vv for kk, vv in v.items() if not kk.startswith("_")} for k, v in summ.items()}
    json.dump(out, open(HERE / "data" / "summary.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
