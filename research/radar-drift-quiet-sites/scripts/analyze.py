"""Piece D: the pre-registered tests, exactly as locked in docs/pre_registration.md.

Author: Ahmed Zainaddin (Basira).

Reads data/series_<key>.csv for the sixteen quiet sites, applies the optical exclusion rules
before touching any radar value, then tests for a common VV drift. Writes data/results.json.

Usage:
    python research/radar-drift-quiet-sites/scripts/analyze.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from basira.series import decimal_year, theil_sen_slope

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "data"
PIECE_C = HERE.parent / "radar-construction-signal" / "data"

SITES = [f"q{r}_{b:03d}" for r in (45, 75) for b in range(0, 360, 45)]
NDVI_MAX = 0.12            # exclusion 1
BSI_TREND_MAX = 0.005      # exclusion 2, per year (absolute)
MIN_RADAR_MONTHS = 60      # exclusion 3
MIN_SITES = 10             # halt
MATERIAL_DB = -0.03        # H2
N_BOOT, SEED = 10_000, 0


def _f(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return np.nan
    return v if np.isfinite(v) else np.nan


def load(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    month = [r["month"] for r in rows]
    col = {k: np.array([_f(r.get(k)) for r in rows]) for k in ("ndvi", "bsi", "vv_db")}
    return month, col


def trend(months, y):
    ok = np.isfinite(y)
    if ok.sum() < 3:
        return np.nan
    t = decimal_year([m + "-15" for m in np.asarray(months)[ok]])
    return float(theil_sen_slope(t, y[ok]))


def screen(months, col):
    """Optical exclusion rules. Reads only NDVI, BSI and the count of radar months."""
    reasons = []
    ndvi = col["ndvi"][np.isfinite(col["ndvi"])]
    med_ndvi = float(np.median(ndvi)) if ndvi.size else np.nan
    bsi_tr = trend(months, col["bsi"])
    n_radar = int(np.isfinite(col["vv_db"]).sum())
    if not np.isfinite(med_ndvi) or med_ndvi > NDVI_MAX:
        reasons.append("vegetation")
    if not np.isfinite(bsi_tr) or abs(bsi_tr) >= BSI_TREND_MAX:
        reasons.append("surface_change")
    if n_radar < MIN_RADAR_MONTHS:
        reasons.append("coverage")
    return {"median_ndvi": round(med_ndvi, 4), "bsi_trend_per_year": round(bsi_tr, 5),
            "n_radar": n_radar, "excluded": reasons}


def boot_median_ci(x, n=N_BOOT, seed=SEED):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    meds = np.median(rng.choice(x, size=(n, x.size), replace=True), axis=1)
    return float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))


def year_anomalies(series):
    """Mean VV anomaly by calendar year across sites (each site against its own mean)."""
    by = {}
    for months, vv in series:
        a = vv - np.nanmean(vv)
        for m, v in zip(months, a):
            if np.isfinite(v):
                by.setdefault(m[:4], []).append(v)
    return {y: round(float(np.mean(v)), 3) for y, v in sorted(by.items())}


def evaluate(site_data):
    """site_data: {key: (months, col)}. Returns the results dict."""
    sites, kept, series = {}, [], []
    for key, (months, col) in site_data.items():
        s = screen(months, col)
        if not s["excluded"]:
            s["vv_trend_db_per_year"] = round(trend(months, col["vv_db"]), 4)
            kept.append(s["vv_trend_db_per_year"])
            series.append((months, col["vv_db"]))
        sites[key] = s
    out = {"sites": sites, "n_retained": len(kept), "n_extracted": len(site_data)}
    if len(kept) < MIN_SITES:
        out["primary_result"] = "halt"
        return out
    med = float(np.median(kept))
    lo, hi = boot_median_ci(kept)
    h1 = med < 0 and hi < 0
    out.update(
        median_trend=round(med, 4), ci95=[round(lo, 4), round(hi, 4)], H1_pass=h1,
        H2_material=bool(h1 and med <= MATERIAL_DB),
        band_p2_5_p97_5=[round(float(np.percentile(kept, 2.5)), 4), round(float(np.percentile(kept, 97.5)), 4)],
        band_min_max=[round(min(kept), 4), round(max(kept), 4)],
        year_anomaly_db=year_anomalies(series),
        primary_result="common drift" if h1 else "null",
    )
    return out


def main():
    data = {}
    for key in SITES:
        p = DATA / f"series_{key}.csv"
        if p.exists():
            data[key] = load(p)
    res = evaluate(data)
    res["missing_sites"] = [k for k in SITES if k not in data]
    ref = {}
    for key in ("built_control", "desert_control"):
        p = PIECE_C / f"series_{key}.csv"
        if p.exists():
            m, c = load(p)
            ref[key] = round(trend(m, c["vv_db"]), 4)
    res["piece_c_controls_for_comparison"] = ref
    (DATA / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in res.items() if k != "sites"}, indent=1))


if __name__ == "__main__":
    main()
