"""Piece F map: cells flagged by the blind radar detector, coloured by drop year. Author: Ahmed Zainaddin."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import BoundaryNorm, ListedColormap  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "scripts"))
import analyze as a  # noqa: E402

z = np.load(HERE / "data" / "vv_grid.npz")
cube, months = z["vv_db"].astype(float), [str(m) for m in z["months"]]
lon, lat = a.cell_centres(z["transform"], *cube.shape[1:])
gj = json.loads((HERE / "data" / "districts.geojson").read_text())
valid, flagged, arg = a.detect(cube, months)
year = np.array([int(m[:4]) for m in months])[arg].astype(float)
year[~flagged] = np.nan

fig, ax = plt.subplots(figsize=(8, 9))
with np.errstate(all="ignore"):
    base = np.nanmedian(cube, axis=0)
ax.pcolormesh(lon, lat, base, cmap="Greys_r", vmin=-20, vmax=5, shading="nearest")
cols = ["#1b9e77", "#4575b4", "#d73027", "#fc8d59", "#fee090", "#91bfdb", "#542788"]
cmap = ListedColormap(cols)
norm = BoundaryNorm(np.arange(2019.5, 2027.5), cmap.N)
pm = ax.pcolormesh(lon, lat, np.ma.masked_invalid(year), cmap=cmap, norm=norm, shading="nearest", alpha=0.9)
style = {**{k: "#ffffff" for k in a.RAZED}, **{k: "#00c2a8" for k in a.ESTABLISHED},
         **{k: "#bbbbbb" for k in a.UNCLEAR}}
for f in gj["features"]:
    ring = np.array(f["geometry"]["coordinates"][0])
    k = f["properties"]["key"]
    ax.plot(ring[:, 0], ring[:, 1], color=style[k], lw=1.1, ls="--" if k in a.UNCLEAR else "-")
cb = fig.colorbar(pm, ax=ax, ticks=range(2020, 2027), shrink=0.7)
cb.set_label("Year of the largest 12-month VV drop (flagged cells, ≤ −1.5 dB)")
ax.plot([], [], color="#ffffff", label="razed districts (2022)")
ax.plot([], [], color="#00c2a8", label="established districts")
ax.plot([], [], color="#bbbbbb", ls="--", label="reported in part")
ax.legend(loc="lower left", fontsize=8, facecolor="#333333", labelcolor="white")
ax.set_aspect(1 / np.cos(np.radians(21.56)))
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
ax.set_title("Jeddah, 500 m cells, Sentinel-1 VV orbit 14, 2020–2026", fontsize=10, loc="left")
fig.tight_layout()
fig.savefig(HERE / "figures" / "demolition_map.png", dpi=150)
