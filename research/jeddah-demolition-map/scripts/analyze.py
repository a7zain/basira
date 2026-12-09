"""Piece F: the pre-registered blind detector and tests (docs/pre_registration.md).

Author: Ahmed Zainaddin (Basira). Reads data/vv_grid.npz and data/districts.geojson, writes
data/results.json and data/flags.csv.

Usage:
    python research/jeddah-demolition-map/scripts/analyze.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "data"

THRESHOLD = -1.5
SENSITIVITY = (-1.0, -2.0)
SEA_MEDIAN = -15.0
WINDOW, MIN_SIDE = 12, 6
CAND_FIRST, CAND_LAST = "2020-07", "2026-05"
CAMPAIGN = ("2021-10", "2022-12")
H1_MIN_SHARE, H1_RATIO = 0.25, 5.0
H2_TOL, H2_MIN_PASS, MIN_CELLS = 3, 5, 4
MIN_MONTHS = 70

RAZED = {"bani_malik": "2022-05", "al_wurud": "2022-05", "al_rawabi": "2022-06",
         "al_muntazahat": "2022-06", "al_adl": "2022-07", "al_fadl": "2022-07",
         "umm_al_salam": "2022-08", "ghulail": None}
ESTABLISHED = ["al_hamra", "al_rawdah", "al_zahra", "al_naeem", "al_salamah", "al_basateen"]
UNCLEAR = ["al_jamiah", "al_aziziyah", "al_rehab", "al_rabwah"]


def mi(m):
    y, mo = str(m).split("-")[:2]
    return int(y) * 12 + int(mo) - 1


def steps(cube):
    """step[m] = mean(12 after) - mean(12 before), start month excluded; NaN if < MIN_SIDE a side."""
    t = cube.shape[0]
    ok = np.isfinite(cube)
    v = np.where(ok, cube, 0.0)
    cs = np.concatenate([np.zeros((1,) + cube.shape[1:]), np.cumsum(v, 0)])
    cn = np.concatenate([np.zeros((1,) + cube.shape[1:]), np.cumsum(ok, 0)])
    out = np.full(cube.shape, np.nan)
    for i in range(t):
        b0, b1 = max(0, i - WINDOW), i
        a0, a1 = i + 1, min(t, i + 1 + WINDOW)
        nb, na = cn[b1] - cn[b0], cn[a1] - cn[a0]
        with np.errstate(all="ignore"):
            s = (cs[a1] - cs[a0]) / na - (cs[b1] - cs[b0]) / nb
        out[i] = np.where((nb >= MIN_SIDE) & (na >= MIN_SIDE), s, np.nan)
    return out


def detect(cube, months, threshold=THRESHOLD):
    """Returns (valid mask, flagged mask, drop-month index) per cell."""
    with np.errstate(all="ignore"):
        valid = np.nanmedian(cube, axis=0) >= SEA_MEDIAN
    st = steps(cube)
    idx = np.array([mi(m) for m in months])
    cand = (idx >= mi(CAND_FIRST)) & (idx <= mi(CAND_LAST))
    st[~cand] = np.nan
    has = np.isfinite(st).any(axis=0)
    filled = np.where(np.isfinite(st), st, np.inf)
    arg = np.argmin(filled, axis=0)
    best = np.take_along_axis(filled, arg[None], 0)[0]
    flagged = valid & has & (best <= threshold)
    return valid, flagged, arg


def cell_centres(transform, rows, cols):
    from pyproj import Transformer

    c, a, _, f, _, e = transform  # GDAL order: x0, dx, rot, y0, rot, dy
    xs = c + a * (np.arange(cols) + 0.5)
    ys = f + e * (np.arange(rows) + 0.5)
    X, Y = np.meshgrid(xs, ys)
    lon, lat = Transformer.from_crs("EPSG:32637", "EPSG:4326", always_xy=True).transform(X, Y)
    return lon, lat


def district_masks(lon, lat, geojson):
    from matplotlib.path import Path as MPath

    pts = np.column_stack([lon.ravel(), lat.ravel()])
    out = {}
    for f in geojson["features"]:
        ring = f["geometry"]["coordinates"][0]
        out[f["properties"]["key"]] = MPath(ring).contains_points(pts).reshape(lon.shape)
    return out


def evaluate(cube, months, masks, threshold=THRESHOLD):
    valid, flagged, arg = detect(cube, months, threshold)
    idx = np.array([mi(m) for m in months])
    drop_idx = idx[arg]
    in_campaign = flagged & (drop_idx >= mi(CAMPAIGN[0])) & (drop_idx <= mi(CAMPAIGN[1]))

    def share(keys):
        m = np.zeros_like(valid)
        for k in keys:
            m |= masks[k]
        m &= valid
        return (float(in_campaign[m].mean()) if m.any() else float("nan")), int(m.sum())

    r, nr = share(RAZED)
    c, nc = share(ESTABLISHED)
    h1 = bool(r >= H1_MIN_SHARE and (c == 0 or r >= H1_RATIO * c))
    per, h2_pass, h2_tested = {}, 0, 0
    for k in list(RAZED) + ESTABLISHED + UNCLEAR:
        m = masks[k] & valid
        d = {"cells": int(m.sum()), "flagged_any": int((flagged & m).sum()),
             "flagged_campaign": int((in_campaign & m).sum())}
        sel = in_campaign & m
        if sel.any():
            med = int(np.median(drop_idx[sel]))
            d["median_drop_month"] = f"{med // 12}-{med % 12 + 1:02d}"
        if k in RAZED and RAZED[k]:
            d["scheduled"] = RAZED[k]
            if d["cells"] >= MIN_CELLS:
                h2_tested += 1
                ok = sel.any() and abs(int(np.median(drop_idx[sel])) - mi(RAZED[k])) <= H2_TOL
                d["H2_pass"] = bool(ok)
                h2_pass += ok
            else:
                d["H2"] = "too few cells"
        per[k] = d
    h2 = h2_pass >= H2_MIN_PASS
    return {"threshold_db": threshold, "valid_cells": int(valid.sum()), "flagged_cells": int(flagged.sum()),
            "flagged_campaign_cells": int(in_campaign.sum()),
            "H1": {"razed_share": round(r, 3), "razed_cells": nr, "established_share": round(c, 3),
                   "established_cells": nc, "pass": h1},
            "H2": {"passed": h2_pass, "tested": h2_tested, "pass": h2},
            "primary_result": "pass" if (h1 and h2) else "null", "districts": per}, (valid, flagged, drop_idx)


def main():
    z = np.load(DATA / "vv_grid.npz")
    cube, months, transform = z["vv_db"].astype(float), [str(m) for m in z["months"]], z["transform"]
    n_months = int(np.isfinite(cube).reshape(len(months), -1).any(axis=1).sum())
    if n_months < MIN_MONTHS:
        (DATA / "results.json").write_text(json.dumps({"primary_result": "halt", "radar_months": n_months}))
        print("halt: radar months", n_months)
        return
    lon, lat = cell_centres(transform, cube.shape[1], cube.shape[2])
    masks = district_masks(lon, lat, json.loads((DATA / "districts.geojson").read_text()))
    res, (valid, flagged, drop_idx) = evaluate(cube, months, masks)
    res["radar_months"] = n_months
    res["sensitivity"] = {str(t): evaluate(cube, months, masks, t)[0]["H1"] for t in SENSITIVITY}
    labelled = np.zeros_like(valid)
    for k in masks:
        labelled |= masks[k]
    outside = flagged & ~labelled
    years = (drop_idx // 12)
    res["flags_outside_labelled_by_year"] = {int(y): int((outside & (years == y)).sum())
                                            for y in np.unique(years[outside])}
    res["flags_all_by_year"] = {int(y): int((flagged & (years == y)).sum()) for y in np.unique(years[flagged])}
    (DATA / "results.json").write_text(json.dumps(res, indent=1))
    with open(DATA / "flags.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "col", "lon", "lat", "drop_month"])
        for r_, c_ in zip(*np.nonzero(flagged)):
            d = int(drop_idx[r_, c_])
            w.writerow([r_, c_, round(float(lon[r_, c_]), 5), round(float(lat[r_, c_]), 5),
                        f"{d // 12}-{d % 12 + 1:02d}"])
    print(json.dumps({k: v for k, v in res.items() if k != "districts"}, indent=1))


if __name__ == "__main__":
    main()
