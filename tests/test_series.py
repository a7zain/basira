import numpy as np
import pytest

from basira import series as ts


def seasonal(years=4, spike_at=None):
    months = np.tile(np.arange(1, 13), years)
    vals = 0.2 + 0.05 * np.sin(2 * np.pi * (months - 1) / 12)
    vals = vals + np.random.default_rng(0).normal(0, 0.002, vals.size)
    if spike_at is not None:
        vals[spike_at] += 0.1
    return vals, months


def test_climatology_recovers_season():
    vals, months = seasonal()
    clim = ts.monthly_climatology(vals, months)
    assert clim[3] == pytest.approx(0.2 + 0.05 * np.sin(2 * np.pi * 3 / 12), abs=0.005)


def test_anomaly_flagged():
    vals, months = seasonal(spike_at=30)
    flags = ts.flag_anomalies(vals, months)
    assert flags[30] == 1
    assert (flags == 1).sum() == 1  # the spike also lifts that month's climatology,
    # so the same month in other years may read slightly negative


def test_flat_series_has_no_anomaly():
    months = np.tile(np.arange(1, 13), 2)
    assert (ts.flag_anomalies(np.ones(24), months) == 0).all()


def test_persistence_ignores_missing():
    stack = np.array([[0.5, np.nan], [0.1, np.nan], [0.6, 0.9]])
    p = ts.persistence(stack, 0.3)
    assert p[0] == pytest.approx(2 / 3) and p[1] == 1.0


def test_theil_sen_robust_to_outlier():
    t = np.arange(10.0)
    y = 2 * t + 1
    y[3] = 100
    assert ts.theil_sen_slope(t, y) == pytest.approx(2.0)


def test_decimal_year():
    assert ts.decimal_year(["2020-01", "2021-07-01"]) == pytest.approx([2020 + 14 / 365.25, 2021.5])
