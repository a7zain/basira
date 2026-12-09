"""Piece E figure: monthly VV at the Jeddah districts, aligned on the demolition start. Author: Ahmed Zainaddin."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from basira.series import decimal_year  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
ACTIVE = {"bani_malik": ("Bani Malik", "2022-05"), "al_wurud": ("Al Wurud", "2022-05"),
          "al_rawabi": ("Al Rawabi", "2022-06"), "al_muntazahat": ("Al Muntazahat", "2022-06"),
          "al_adl": ("Al Adl", "2022-07"), "al_fadl": ("Al Fadl", "2022-07"),
          "umm_al_salam": ("Umm Al Salam", "2022-08"), "ghulail": ("Ghulail (date not public)", None)}
CONTROLS = {"al_hamra": "Al Hamra", "al_rawdah": "Al Rawdah", "al_zahra": "Al Zahra", "al_naeem": "Al Naeem"}


def load(k):
    rows = list(csv.DictReader(open(HERE / "data" / f"series_{k}.csv")))
    t = decimal_year([r["month"] for r in rows])
    vv = np.array([float(r["vv_db"]) if r["vv_db"] else np.nan for r in rows])
    return t, vv - np.nanmean(vv[(t >= 2021) & (t < 2022)])


fig, axes = plt.subplots(3, 4, figsize=(12, 7.5), sharex=True, sharey=True)
for ax, (k, (label, start)) in zip(axes.flat, list(ACTIVE.items()) + [(k, (v, None)) for k, v in CONTROLS.items()]):
    t, vv = load(k)
    color = "#7a8fa6" if k in CONTROLS else "#2f5d8a"
    ax.plot(t, vv, "-", lw=1, color=color)
    ax.axvspan(2021.75, 2022.875, color="#c0392b", alpha=0.07)
    if start:
        ax.axvline(decimal_year([start])[0], color="#c0392b", ls="--", lw=1)
    ax.axhline(0, color="k", lw=0.5)
    ax.set_title(label + ("  (control)" if k in CONTROLS else ""), fontsize=9, loc="left")
    ax.grid(alpha=0.3)
for ax in axes[:, 0]:
    ax.set_ylabel("VV vs 2021 mean (dB)")
fig.suptitle("Sentinel-1 VV over Jeddah districts, Jan 2020 to Nov 2026 (orbit 14). Dashed: scheduled "
             "demolition start. Shaded: campaign, Oct 2021 to Nov 2022.", fontsize=10)
fig.tight_layout()
fig.savefig(HERE / "figures" / "vv_districts.png", dpi=150)
