import numpy as np
import pytest

from basira import fusion


def test_fusion_sources_and_gap_fill():
    opt = np.array([0.5, 0.0, np.nan, 0.0, 0.5])
    ov = np.array([True, True, False, True, True])
    sar = np.array([5.0, 0.0, 6.0, 5.0, np.nan])
    r = fusion.fuse_change(opt, ov, sar)
    assert list(r.source) == [fusion.AGREE, fusion.AGREE, fusion.RADAR_ONLY, fusion.DISAGREE, fusion.OPTICAL_ONLY]
    assert list(r.change) == [True, False, True, False, True]
    assert r.agreement == pytest.approx(2 / 3)
    assert r.gap_filled == pytest.approx(1 / 5)
    assert r.coverage_fused == 1.0


def test_no_data_pixel():
    r = fusion.fuse_change([np.nan], [False], [np.nan])
    assert r.source[0] == fusion.NO_DATA and not r.change[0] and np.isnan(r.agreement)


def test_gap_fill_series():
    sar = np.linspace(-15, -10, 12)
    opt = 0.1 + 0.02 * (sar + 15)
    valid = np.ones(12, bool)
    valid[[3, 7]] = False
    filled, was, r2 = fusion.gap_fill_series(np.where(valid, opt, np.nan), valid, sar)
    assert was.sum() == 2 and r2 == pytest.approx(1.0)
    assert np.allclose(filled, opt)


def test_gap_fill_refuses_weak_overlap():
    filled, was, r2 = fusion.gap_fill_series([0.1, np.nan], [True, False], [1.0, 2.0])
    assert not was.any() and np.isnan(r2)
