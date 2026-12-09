"""Piece C figure: monthly VV backscatter at the four sites, with reported start dates."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from basira.series import decimal_year  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
SITES = [("mukaab", "Mukaab (New Murabba)", "2023-10"), ("expo_2030", "Expo 2030 site", "2026-04"),
         ("built_control", "Built-up control (Al Malaz)", None), ("desert_control", "Desert control", None)]

fig, axes = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
for ax, (key, label, start) in zip(axes, SITES):
    rows = list(csv.DictReader(open(HERE / "data" / f"series_{key}.csv")))
    t = decimal_year([r["month"] for r in rows])
    vv = np.array([float(r["vv_db"]) if r["vv_db"] else np.nan for r in rows])
    ax.plot(t, vv, "-o", ms=2.5, lw=1, color="#2f5d8a")
    if start:
        ax.axvline(decimal_year([start])[0], color="#c0392b", ls="--", lw=1)
        ax.text(decimal_year([start])[0] + 0.05, np.nanmax(vv), "reported start", color="#c0392b",
                fontsize=8, va="top")
    ax.set_title(label, fontsize=10, loc="left")
    ax.set_ylabel("VV (dB)")
    ax.grid(alpha=0.3)
axes[-1].set_xlabel("Year")
fig.suptitle("Sentinel-1 VV backscatter, monthly, Jan 2020 to Nov 2026 (orbit 72)", fontsize=11)
fig.tight_layout()
fig.savefig(HERE / "figures" / "vv_series.png", dpi=150)
