import numpy as np
import pytest

from basira import indices


def test_ndvi_values():
    nir = np.array([0.5, 0.3, 0.0])
    red = np.array([0.1, 0.3, 0.0])
    out = indices.ndvi(nir, red)
    assert out[0] == pytest.approx(0.4 / 0.6)
    assert out[1] == 0
    assert np.isnan(out[2])  # zero denominator


def test_bsi_matches_formula():
    swir, red, nir, blue = 0.35, 0.25, 0.30, 0.10
    expected = ((swir + red) - (nir + blue)) / ((swir + red) + (nir + blue))
    assert indices.bsi(swir, red, nir, blue) == pytest.approx(expected, rel=1e-6)


def test_water_indices_positive_over_water():
    green, nir, swir = 0.08, 0.02, 0.01
    assert indices.ndwi(green, nir) > 0
    assert indices.mndwi(green, swir) > 0


def test_registry_covers_all():
    for name, (fn, assets) in indices.INDICES.items():
        args = [np.full(3, 0.2 + 0.05 * i) for i in range(len(assets))]
        assert fn(*args).shape == (3,), name
