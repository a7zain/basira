"""Synthetic checks for the piece C analysis (no real data)."""

import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location(
    "piece_c", Path(__file__).resolve().parents[1]
    / "research/radar-construction-signal/scripts/analyze.py")
pc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pc)


def months(n=83, start=2020):
    return [f"{start + i // 12}-{i % 12 + 1:02d}" for i in range(n)]


def rows(vv, bsi=None):
    m = months(len(vv))
    bsi = bsi if bsi is not None else [0.2] * len(vv)
    return [{"month": a, "vv_db": b, "bsi": c} for a, b, c in zip(m, vv, bsi)]


def test_step_detects_jump():
    m = months()
    vv = np.where(np.array([pc.month_index(x) for x in m]) > pc.month_index("2023-10"), -4.0, -5.0)
    res = pc.step_test(m, vv, "2023-10")
    assert res["pass"] and abs(res["step_db"] - 1.0) < 1e-9
    assert res["n_before"] == 12 and res["n_after"] == 12


def test_step_halts_near_window_end():
    m = months()  # ends 2026-11
    res = pc.step_test(m, np.zeros(len(m)), "2026-08")
    assert "halt" in res


def test_primary_null_when_control_drifts():
    rng = np.random.default_rng(1)
    flat = list(-6 + 0.01 * rng.standard_normal(83))
    jump = [-6.0 if pc.month_index(x) <= pc.month_index("2023-10") else -4.0 for x in months()]
    jump2 = [-6.0 if pc.month_index(x) <= pc.month_index("2026-04") else -5.0 for x in months()]
    drift = list(-6 + 0.3 * np.arange(83) / 12)
    out = pc.evaluate({"mukaab": rows(jump), "expo_2030": rows(jump2),
                       "built_control": rows(flat), "desert_control": rows(drift)})
    assert out["sites"]["mukaab"]["H1"]["pass"]
    assert out["sites"]["expo_2030"]["H1"]["pass"]
    assert out["sites"]["built_control"]["H2_pass"]
    assert not out["sites"]["desert_control"]["H2_pass"]
    assert out["primary_result"] == "null"


def test_halt_on_short_radar():
    vv = [float("nan")] * 40 + [-5.0] * 43
    out = pc.evaluate({"built_control": rows(vv)})
    assert "halt" in out["sites"]["built_control"]
