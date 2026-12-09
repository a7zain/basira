"""Synthetic checks for the piece E analysis (no real data)."""

import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location(
    "piece_e", Path(__file__).resolve().parents[1]
    / "research/jeddah-demolition-radar/scripts/analyze.py")
pe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pe)

MONTHS = [f"{2020 + i // 12}-{i % 12 + 1:02d}" for i in range(83)]
IDX = np.array([pe.month_index(m) for m in MONTHS])


def site(drop_at=None, size=-2.0):
    vv = np.full(83, -3.0)
    if drop_at:
        vv[IDX > pe.month_index(drop_at)] += size
    return MONTHS, {"vv_db": vv, "bsi": np.full(83, 0.1)}


def test_step_excludes_start_month():
    m, c = site("2022-06")
    c["vv_db"][IDX == pe.month_index("2022-06")] = 99
    s = pe.step(m, c["vv_db"], "2022-06")
    assert s["ok"] and abs(s["step"] + 2.0) < 1e-9


def test_demolition_pattern_passes():
    data = {k: site(d) for k, d in pe.ACTIVE.items()}
    data.update({k: site() for k in pe.CONTROLS})
    data["ghulail"] = site("2022-02")
    res = pe.evaluate(data)
    assert res["primary_result"] == "pass" and res["H1"]["hits"] == 7
    assert res["sites"]["ghulail"]["largest_drop"]["month"] == "2022-02"


def test_flat_actives_null():
    data = {k: site() for k in pe.ACTIVE}
    data.update({k: site() for k in pe.CONTROLS})
    assert pe.evaluate(data)["primary_result"] == "null"


def test_halt_with_few_actives():
    data = {k: site(d) for k, d in list(pe.ACTIVE.items())[:4]}
    data.update({k: site() for k in pe.CONTROLS})
    assert pe.evaluate(data)["primary_result"] == "halt"
