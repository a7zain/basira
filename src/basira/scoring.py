"""Composite hotspot score, as used for the Phase 4 dashboard.

score = 100 × (0.50 × vegetation-loss share + 0.40 × change share + 0.10 × recent anomaly),
with the two shares min-max normalized across cells.
"""

from __future__ import annotations

import numpy as np

WEIGHTS = {"veg_loss": 0.50, "change": 0.40, "anomaly": 0.10}


def minmax(x) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    lo, hi = np.nanmin(x), np.nanmax(x)
    rng = hi - lo if hi > lo else 1.0
    return (x - lo) / rng


def composite_score(veg_loss_pct, change_pct, anomaly_overlap, weights=WEIGHTS) -> np.ndarray:
    v = minmax(veg_loss_pct)
    c = minmax(change_pct)
    a = np.asarray(anomaly_overlap, dtype=np.float64)
    return 100.0 * (weights["veg_loss"] * v + weights["change"] * c + weights["anomaly"] * a)


def rank(scores, top_n: int = 10) -> np.ndarray:
    """Indices of the ``top_n`` highest scores, highest first (ties keep input order)."""
    scores = np.asarray(scores, dtype=np.float64)
    order = np.argsort(-scores, kind="stable")
    return order[:top_n]
