"""Piece E: the pre-registered tests, exactly as locked in docs/pre_registration.md.

Author: Ahmed Zainaddin (Basira).

Reads data/series_<key>.csv and writes data/results.json.

Usage:
    python research/jeddah-demolition-radar/scripts/analyze.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "data"

ACTIVE = {"bani_malik": "2022-05", "al_wurud": "2022-05", "al_rawabi": "2022-06",
          "al_muntazahat": "2022-06", "al_adl": "2022-07", "al_fadl": "2022-07",
          "umm_al_salam": "2022-08"}
CONTROLS = ["al_hamra", "al_rawdah", "al_zahra", "al_naeem"]
CONTROL_DATE = "2022-06"
SECONDARY = "ghulail"

STEP_DB = 0.5
H1_MIN_SITES, H2_MIN_SITES = 5, 3
MIN_RADAR_MONTHS = 60
MIN_WINDOW_MONTHS = 6


def _f(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return np.nan
    return v if np.isfinite(v) else np.nan


def load(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return [r["month"] for r in rows], {k: np.array([_f(r.get(k)) for r in rows]) for k in ("bsi", "vv_db")}


def month_index(m):
    y, mo = m.split("-")[:2]
    return int(y) * 12 + int(mo) - 1


def step(months, y, start):
    """Mean of the 12 months after start minus the 12 before (start month excluded)."""
    idx = np.array([month_index(m) for m in months])
    s = month_index(start)
    b = y[(idx >= s - 12) & (idx <= s - 1)]
    a = y[(idx >= s + 1) & (idx <= s + 12)]
    b, a = b[np.isfinite(b)], a[np.isfinite(a)]
    ok = len(b) >= MIN_WINDOW_MONTHS and len(a) >= MIN_WINDOW_MONTHS
    return {"step": round(float(a.mean() - b.mean()), 3) if ok else None,
            "n_before": int(len(b)), "n_after": int(len(a)), "ok": ok}


def largest_drop(months, vv, lo="2021-07", hi="2022-12"):
    """Month where the 12-month rolling mean of VV falls most against the 12 months before."""
    best = None
    for m in months:
        if not (month_index(lo) <= month_index(m) <= month_index(hi)):
            continue
        s = step(months, vv, m)
        if s["ok"] and (best is None or s["step"] < best["step"]):
            best = {"month": m, **s}
    return best


def evaluate(data):
    sites, h1_hits, h1_n, h2_hits, h2_n = {}, 0, 0, 0, 0
    for key, (months, col) in data.items():
        n_radar = int(np.isfinite(col["vv_db"]).sum())
        s = {"n_radar": n_radar}
        if n_radar < MIN_RADAR_MONTHS:
            s["dropped"] = "coverage"
            sites[key] = s
            continue
        date = ACTIVE.get(key, CONTROL_DATE)
        st = step(months, col["vv_db"], date)
        s.update(date=date, vv=st, bsi=step(months, col["bsi"], date))
        if key in ACTIVE:
            s["role"] = "active"
            if st["ok"]:
                h1_n += 1
                s["H1_hit"] = st["step"] <= -STEP_DB
                h1_hits += s["H1_hit"]
            idx = np.array([month_index(m) for m in months])
            before = col["vv_db"][(idx >= month_index(date) - 12) & (idx < month_index(date))]
            late = col["vv_db"][idx >= month_index("2025-01")]
            s["recovery_2025_26_vs_before"] = round(float(np.nanmean(late) - np.nanmean(before)), 3)
        elif key in CONTROLS:
            s["role"] = "control"
            if st["ok"]:
                h2_n += 1
                s["H2_hit"] = abs(st["step"]) < STEP_DB
                h2_hits += s["H2_hit"]
        elif key == SECONDARY:
            s["role"] = "secondary"
            s["largest_drop"] = largest_drop(months, col["vv_db"])
        sites[key] = s
    h1 = None if h1_n < H1_MIN_SITES else h1_hits >= H1_MIN_SITES
    h2 = None if h2_n < H2_MIN_SITES else h2_hits >= H2_MIN_SITES
    if h1 is None or h2 is None:
        primary = "halt"
    else:
        primary = "pass" if (h1 and h2) else "null"
    return {"sites": sites, "H1": {"hits": h1_hits, "tested": h1_n, "pass": h1},
            "H2": {"hits": h2_hits, "tested": h2_n, "pass": h2}, "primary_result": primary}


def main():
    keys = list(ACTIVE) + CONTROLS + [SECONDARY]
    data = {k: load(DATA / f"series_{k}.csv") for k in keys if (DATA / f"series_{k}.csv").exists()}
    res = evaluate(data)
    res["missing_sites"] = [k for k in keys if k not in data]
    (DATA / "results.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "sites"}, indent=1))


if __name__ == "__main__":
    main()
