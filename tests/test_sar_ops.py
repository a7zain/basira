import numpy as np
import pytest

from basira.sar import ops as sar


def test_lee_reduces_speckle_and_keeps_mean():
    rng = np.random.default_rng(0)
    clean = np.full((64, 64), 0.1)
    noisy = clean * rng.gamma(4, 1 / 4, clean.shape)
    out = sar.lee_filter(noisy, 7)
    assert out.std() < 0.6 * noisy.std()
    assert out.mean() == pytest.approx(noisy.mean(), rel=0.05)


def test_lee_rejects_even_window():
    with pytest.raises(ValueError):
        sar.lee_filter(np.ones((5, 5)), 4)


def test_db_roundtrip():
    x = np.array([0.01, 0.1, 1.0])
    assert np.allclose(sar.from_db(sar.to_db(x)), x, rtol=1e-5)
    assert sar.to_db(1.0) == 0


def test_log_ratio_and_classes():
    before = np.zeros((3, 3), np.float32)
    after = before.copy()
    after[0, 0], after[2, 2] = 5, -4
    cls = sar.classify_change(sar.log_ratio(before, after), 3.0)
    assert cls[0, 0] == 1 and cls[2, 2] == -1 and cls[1, 1] == 0


def test_change_classes_separates_groups():
    rng = np.random.default_rng(1)
    before = rng.normal(-12, 0.3, (40, 40))
    after = before.copy()
    after[:20] += 8  # strong gain in the top half
    labels = sar.change_classes(before, after, k=2)
    assert set(np.unique(labels)) == {1, 2}
    assert len(np.unique(labels[:20])) == 1 and labels[0, 0] != labels[-1, -1]
