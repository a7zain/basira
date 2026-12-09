"""Synthetic checks for the piece F detector (no real data)."""

import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location(
    "piece_f", Path(__file__).resolve().parents[1]
    / "research/jeddah-demolition-map/scripts/analyze.py")
pf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pf)

MONTHS = [f"{2020 + i // 12}-{i % 12 + 1:02d}" for i in range(83)]
IDX = np.array([pf.mi(m) for m in MONTHS])


def cube(rows=4, cols=4):
    return np.full((83, rows, cols), -5.0)


def test_step_detects_drop_month():
    c = cube()
    c[IDX > pf.mi("2022-06"), 0, 0] -= 3
    valid, flagged, arg = pf.detect(c, MONTHS)
    assert flagged[0, 0] and flagged.sum() == 1
    assert MONTHS[arg[0, 0]] == "2022-06"


def test_sea_excluded():
    c = cube()
    c[:, 1, 1] = -20
    c[IDX > pf.mi("2022-06"), 1, 1] -= 3
    valid, flagged, _ = pf.detect(c, MONTHS)
    assert not valid[1, 1] and not flagged[1, 1]


def test_evaluate_pass_and_null():
    c = cube(10, 10)
    masks = {k: np.zeros((10, 10), bool) for k in list(pf.RAZED) + pf.ESTABLISHED + pf.UNCLEAR}
    for i, (k, d) in enumerate(pf.RAZED.items()):
        masks[k][i, :] = True
        c[IDX > pf.mi(d or "2022-02"), i, :] -= 3
    masks["al_hamra"][9, :] = True
    res, _ = pf.evaluate(c, MONTHS, masks)
    assert res["H1"]["pass"] and res["H2"]["passed"] == 7 and res["primary_result"] == "pass"
    flat, _ = pf.evaluate(cube(10, 10), MONTHS, masks)
    assert flat["primary_result"] == "null"
