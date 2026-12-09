"""Piece D figures: VV trend per quiet site, and the cross-site yearly anomaly. Author: Ahmed Zainaddin."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
res = json.loads((HERE / "data" / "results.json").read_text())
sites = sorted(res["sites"], key=lambda k: res["sites"][k]["vv_trend_db_per_year"])
tr = [res["sites"][k]["vv_trend_db_per_year"] for k in sites]

fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1.4, 1]})
a.barh(sites, tr, color="#2f5d8a")
a.axvspan(-0.05, 0.05, color="#999", alpha=0.18, label="piece C's ±0.05 band")
for k, v in res["piece_c_controls_for_comparison"].items():
    a.axvline(v, color="#c0392b", ls="--", lw=1)
a.axvline(res["median_trend"], color="k", lw=1.2, label=f"median {res['median_trend']:+.3f}")
a.plot([], [], color="#c0392b", ls="--", lw=1, label="piece C controls")
a.set_xlabel("VV trend, dB per year (Theil–Sen)")
a.set_title("16 quiet desert sites around Riyadh", loc="left", fontsize=10)
a.legend(fontsize=8, loc="lower right")
a.grid(alpha=0.3, axis="x")
yrs = list(res["year_anomaly_db"])
b.bar(yrs, [res["year_anomaly_db"][y] for y in yrs], color="#7a8fa6")
b.axhline(0, color="k", lw=0.8)
b.set_ylabel("Mean VV anomaly across sites (dB)")
b.set_title("Year to year, all sites together", loc="left", fontsize=10)
b.grid(alpha=0.3, axis="y")
fig.suptitle("Sentinel-1 VV at quiet ground, Jan 2020 to Nov 2026 (orbit 72)", fontsize=11)
fig.tight_layout()
fig.savefig(HERE / "figures" / "quiet_site_trends.png", dpi=150)
