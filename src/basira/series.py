"""Monthly time-series tools: climatology, anomalies, persistence and trend."""

from __future__ import annotations

import numpy as np


def monthly_climatology(values, months) -> np.ndarray:
    """Mean value for each calendar month (index 0 = January); NaN for months with no data."""
    values = np.asarray(values, dtype=np.float64)
    months = np.asarray(months, dtype=int)
    clim = np.full(12, np.nan)
    for m in range(1, 13):
        sel = (months == m) & np.isfinite(values)
        if sel.any():
            clim[m - 1] = values[sel].mean()
    return clim


def anomaly_zscores(values, months) -> np.ndarray:
    """Seasonal anomaly z-scores: (value - climatology[month]) / std(anomalies).

    Matches the Phase 4.8 dashboard method. A flat series gets std = 1.
    """
    values = np.asarray(values, dtype=np.float64)
    months = np.asarray(months, dtype=int)
    anom = values - monthly_climatology(values, months)[months - 1]
    std = np.nanstd(anom)
    if not np.isfinite(std) or std < 1e-10:
        std = 1.0
    return anom / std


def flag_anomalies(values, months, z_threshold: float = 2.0) -> np.ndarray:
    """+1 for positive anomalies, -1 for negative, 0 otherwise (|z| > threshold)."""
    z = anomaly_zscores(values, months)
    out = np.zeros(z.shape, dtype=np.int8)
    out[z > z_threshold] = 1
    out[z < -z_threshold] = -1
    return out


def persistence(stack, threshold: float, axis: int = 0) -> np.ndarray:
    """Share of valid observations above ``threshold`` along ``axis`` (NaN = missing)."""
    stack = np.asarray(stack, dtype=np.float64)
    valid = np.isfinite(stack)
    n = valid.sum(axis=axis)
    above = (np.where(valid, stack, -np.inf) > threshold).sum(axis=axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, above / np.maximum(n, 1), np.nan)


def theil_sen_slope(t, y) -> float:
    """Median of pairwise slopes; robust to outliers such as dusty months. NaNs are skipped."""
    t = np.asarray(t, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    ok = np.isfinite(t) & np.isfinite(y)
    t, y = t[ok], y[ok]
    if len(t) < 2:
        return float("nan")
    i, j = np.triu_indices(len(t), k=1)
    dt = t[j] - t[i]
    keep = dt != 0
    return float(np.median((y[j] - y[i])[keep] / dt[keep]))


def decimal_year(dates) -> np.ndarray:
    """'YYYY-MM' or 'YYYY-MM-DD' strings to decimal years (month midpoints for YYYY-MM)."""
    out = []
    for d in dates:
        parts = [int(p) for p in str(d)[:10].split("-")]
        y, m = parts[0], parts[1]
        day = parts[2] if len(parts) > 2 else 15
        out.append(y + (m - 1) / 12 + (day - 1) / 365.25)
    return np.array(out)
