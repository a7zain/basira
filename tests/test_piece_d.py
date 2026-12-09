"""Synthetic checks for the piece D analysis (no real data)."""

import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location(
    "piece_d", Path(__file__).resolve().parents[1]
    / "research/radar-drift-quiet-sites/scripts/analyze.py")
pd_ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pd_)

MONTHS = [f"{2020 + i // 12}-{i % 12 + 1:02d}" for i in range(83)]
T = np.arange(83) / 12.0


def site(vv_slope=0.0, ndvi=0.05, bsi_slope=0.0, noise=0.0, seed=0):
    rng = np.random.default_rng(seed)
    return MONTHS, {"ndvi": np.full(83, ndvi), "bsi": 0.2 + bsi_slope * T,
                    "vv_db": -10 + vv_slope * T + noise * rng.standard_normal(83)}


def test_exclusions():
    assert pd_.screen(*site(ndvi=0.3))["excluded"] == ["vegetation"]
    assert pd_.screen(*site(bsi_slope=0.01))["excluded"] == ["surface_change"]
    m, c = site()
    c["vv_db"][:30] = np.nan
    assert pd_.screen(m, c)["excluded"] == ["coverage"]
    assert pd_.screen(*site())["excluded"] == []


def test_common_drift_detected():
    data = {f"s{i}": site(vv_slope=-0.06, noise=0.1, seed=i) for i in range(12)}
    res = pd_.evaluate(data)
    assert res["primary_result"] == "common drift" and res["H2_material"]
    assert abs(res["median_trend"] + 0.06) < 0.02


def test_no_drift_is_null():
    slopes = np.linspace(-0.05, 0.05, 12)
    data = {f"s{i}": site(vv_slope=s) for i, s in enumerate(slopes)}
    assert pd_.evaluate(data)["primary_result"] == "null"


def test_halt_when_too_few():
    data = {f"s{i}": site(vv_slope=-0.1) for i in range(9)}
    data.update({f"v{i}": site(ndvi=0.4) for i in range(7)})
    res = pd_.evaluate(data)
    assert res["primary_result"] == "halt" and res["n_retained"] == 9
