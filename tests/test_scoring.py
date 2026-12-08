import numpy as np
import pytest

from basira import scoring as hotspots


def test_composite_weights():
    s = hotspots.composite_score([0, 10], [0, 10], [0, 1])
    assert s[0] == 0 and s[1] == pytest.approx(100.0)
    s = hotspots.composite_score([0, 10], [5, 5], [0, 0])
    assert s[1] == pytest.approx(50.0)  # veg-loss weight only


def test_rank_order():
    assert list(hotspots.rank([1, 9, 5], top_n=2)) == [1, 2]


def test_minmax_constant():
    assert np.all(hotspots.minmax([3, 3, 3]) == 0)
