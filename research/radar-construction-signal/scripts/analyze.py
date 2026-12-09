"""Piece C: the pre-registered tests, exactly as locked in docs/pre_registration.md.

Author: Ahmed Zainaddin (Basira).

Reads data/series_<key>.csv (columns as the fusion note: month, bsi, vv_db, ...) and writes
data/results.json. Conventions fixed here, before the data are read:
- "Before" = the 12 months ending the month before the reported start; "after" = the 12 months
  starting the month after it. The start month itself is left out of both.
- H1 needs at least 6 radar months after the start, else it halts for that site.
- A site with fewer than 60 radar months halts entirely.

Usage:
    python research/radar-construction-signal/scripts/analyze.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from basira.series import decimal_year, theil_sen_slope

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "data"

ACTIVE = {"mukaab": "2023-10", "expo_2030": "2026-04"}
CONTROLS = ["built_control", "desert_control"]

STEP_MIN_DB = 0.5          # H1
ACTIVE_TREND_MIN = 0.15    # H2, dB a year
CONTROL_TREND_BAND = 0.05  # H2, |trend| below this
MIN_RADAR_MONTHS = 60
MIN_AFTER_MONTHS = 6


def _f(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return float("nan")
    return v


def load(key: str) -> list[dict]:
    with open(DATA / f"series_{key}.csv", newline="") as fh:
        return list(csv.DictReader(fh))


def month_index(ym: str) -> int:
    y, m = ym.split("-")[:2]
    return int(y) * 12 + int(m) - 1


def step_test(months, vv, start: str, window: int = 12):
    s = month_index(start)
    idx = np.array([month_index(m) for m in months])
    vv = np.asarray(vv, dtype=float)
    ok = np.isfinite(vv)
    before = vv[ok & (idx >= s - window) & (idx <= s - 1)]
    after = vv[ok & (idx >= s + 1) & (idx <= s + window)]
    if len(after) < MIN_AFTER_MONTHS or len(before) < MIN_AFTER_MONTHS:
        return {"halt": "too few months around the start", "n_before": len(before), "n_after": len(after)}
    step = float(after.mean() - before.mean())
    return {"step_db": round(step, 3), "n_before": len(before), "n_after": len(after),
            "pass": step >= STEP_MIN_DB}


def site_stats(rows):
    months = [r["month"] for r in rows]
    vv = np.array([_f(r.get("vv_db")) for r in rows])
    bsi = np.array([_f(r.get("bsi")) for r in rows])
    n_radar = int(np.isfinite(vv).sum())
    trend = theil_sen_slope(decimal_year(months), vv)
    both = np.isfinite(vv) & np.isfinite(bsi)
    r = float(np.corrcoef(vv[both], bsi[both])[0, 1]) if both.sum() >= 3 else float("nan")
    return months, vv, {"n_months": len(rows), "n_radar": n_radar,
                        "vv_trend_db_per_year": round(trend, 3),
                        "r_vv_bsi": round(r, 3), "n_r": int(both.sum())}


def evaluate(series: dict[str, list[dict]]) -> dict:
    out = {"sites": {}}
    for key, rows in series.items():
        months, vv, st = site_stats(rows)
        if st["n_radar"] < MIN_RADAR_MONTHS:
            st["halt"] = f"fewer than {MIN_RADAR_MONTHS} radar months"
            out["sites"][key] = st
            continue
        if key in ACTIVE:
            st["role"] = "active"
            st["reported_start"] = ACTIVE[key]
            st["H1"] = step_test(months, vv, ACTIVE[key])
            st["H2_pass"] = st["vv_trend_db_per_year"] >= ACTIVE_TREND_MIN
            st["H3_negative_r"] = st["r_vv_bsi"] < 0
        else:
            st["role"] = "control"
            st["H2_pass"] = abs(st["vv_trend_db_per_year"]) < CONTROL_TREND_BAND
        out["sites"][key] = st

    s = out["sites"]
    h1_ok = all(s.get(k, {}).get("H1", {}).get("pass") is True for k in ACTIVE)
    ctrl_ok = all(s.get(k, {}).get("H2_pass") is True for k in CONTROLS)
    out["primary_result"] = "signal holds" if (h1_ok and ctrl_ok) else "null"
    out["primary_rule"] = ("H1 passes at both active sites AND both controls within "
                           f"±{CONTROL_TREND_BAND} dB/yr")
    return out


def main() -> int:
    keys = list(ACTIVE) + CONTROLS
    series = {k: load(k) for k in keys if (DATA / f"series_{k}.csv").exists()}
    missing = [k for k in keys if k not in series]
    res = evaluate(series)
    res["missing_sites"] = missing
    (DATA / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
