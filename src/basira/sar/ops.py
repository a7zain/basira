"""Sentinel-1 SAR change detection as plain array functions (no files, no plotting).

The approach used since Phase 1 of Basira:

1. Lee speckle filter on linear backscatter.
2. Convert to decibels.
3. Log-ratio change = dB(after) - dB(before).
4. Threshold (default ±3 dB) into gain / loss / no change, and optionally group
   pixels into K classes with K-means on (before, after, |change|, change).

Backscatter here is relative (not calibrated to sigma-nought), which is enough
for change between two same-sensor, same-geometry images.
"""

from __future__ import annotations

import numpy as np

from basira.core import lee_filter as _core_lee


def lee_filter(img, window_size: int = 7) -> np.ndarray:
    """Lee speckle filter (see :func:`basira.core.lee_filter`); rejects even windows."""
    if window_size % 2 == 0:
        raise ValueError("window_size must be odd")
    return _core_lee(img, window_size)


def to_db(linear) -> np.ndarray:
    """Linear power to decibels; non-positive values map to -100 dB."""
    linear = np.asarray(linear, dtype=np.float64)
    safe = np.where(linear > 0, linear, 1e-10)
    return (10.0 * np.log10(safe)).astype(np.float32)


def from_db(db) -> np.ndarray:
    return (10.0 ** (np.asarray(db, dtype=np.float64) / 10.0)).astype(np.float32)


def amplitude_to_intensity(amplitude) -> np.ndarray:
    return (np.asarray(amplitude, dtype=np.float64) ** 2).astype(np.float32)


def log_ratio(db_before, db_after) -> np.ndarray:
    """Change in dB between two co-registered images (after - before)."""
    return (np.asarray(db_after, np.float32) - np.asarray(db_before, np.float32)).astype(np.float32)


def classify_change(change_db, threshold: float = 3.0) -> np.ndarray:
    """+1 where backscatter rose by more than ``threshold`` dB, -1 where it fell, 0 otherwise."""
    change_db = np.asarray(change_db)
    out = np.zeros(change_db.shape, dtype=np.int8)
    out[change_db > threshold] = 1
    out[change_db < -threshold] = -1
    return out


def change_classes(db_before, db_after, k: int = 5, valid=None, random_state: int = 42) -> np.ndarray:
    """K-means classes on standardized (before, after, |change|, change) features.

    Returns int16 labels 1..k, with 0 for invalid pixels. Labels are descriptive
    clusters, not semantic classes such as "construction".
    """
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler

    b = np.asarray(db_before, np.float64)
    a = np.asarray(db_after, np.float64)
    if valid is None:
        valid = np.isfinite(a) & np.isfinite(b)
    chg = a - b
    feats = np.column_stack([b[valid], a[valid], np.abs(chg[valid]), chg[valid]])
    labels = KMeans(n_clusters=k, n_init=10, random_state=random_state).fit_predict(
        StandardScaler().fit_transform(feats)
    )
    out = np.zeros(b.shape, dtype=np.int16)
    out[valid] = labels + 1
    return out


def main(argv=None) -> int:
    """``basira change BEFORE AFTER --out OUT``: log-ratio change between any two co-registered rasters."""
    import argparse
    import json

    from basira.rasterio_io import read_band, write_band

    ap = argparse.ArgumentParser(prog="basira change", description=main.__doc__)
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--out", required=True)
    ap.add_argument("--threshold", type=float, default=3.0, help="dB (default 3)")
    ap.add_argument("--linear", action="store_true", help="inputs are linear power, not dB")
    ap.add_argument("--lee", type=int, default=7, help="Lee window for --linear inputs (0 = off)")
    a = ap.parse_args(argv)
    b, prof = read_band(a.before)
    f, _ = read_band(a.after)
    if b.shape != f.shape:
        ap.error("before and after rasters must share a grid")
    if a.linear:
        b = to_db(lee_filter(np.nan_to_num(b), a.lee) if a.lee else b)
        f = to_db(lee_filter(np.nan_to_num(f), a.lee) if a.lee else f)
    chg = log_ratio(b, f)
    cls = classify_change(chg, a.threshold)
    write_band(a.out, cls, prof, "int8")
    n = max(int(np.isfinite(chg).sum()), 1)
    print(json.dumps({"pixels": n, "gain_share": round(float((cls == 1).sum() / n), 4),
                      "loss_share": round(float((cls == -1).sum() / n), 4), "threshold_db": a.threshold}))
    return 0
