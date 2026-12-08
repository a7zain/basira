"""Spectral indices.

All functions take reflectance arrays (any shape, same shape for all bands) and
return float32 arrays. Pixels where the denominator is zero or any input is NaN
come back as NaN.

Sentinel-2 band mapping: blue B02, green B03, red B04, NIR B08 (or B8A for the
narrow 865 nm band), SWIR1 B11, SWIR2 B12. The construction-substrate study
uses B8A for NIR so that S30 matches Landsat OLI band 5 (see
``research/construction-substrate-by-site``).
"""

from __future__ import annotations

import numpy as np


def normalized_difference(a, b) -> np.ndarray:
    """(a - b) / (a + b), NaN where a + b == 0."""
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    den = a + b
    with np.errstate(divide="ignore", invalid="ignore"):
        out = np.where(den != 0, (a - b) / den, np.nan)
    return out.astype(np.float32)


def ndvi(nir, red) -> np.ndarray:
    """Normalized Difference Vegetation Index."""
    return normalized_difference(nir, red)


def ndwi(green, nir) -> np.ndarray:
    """McFeeters NDWI: positive over open water."""
    return normalized_difference(green, nir)


def mndwi(green, swir1) -> np.ndarray:
    """Modified NDWI (Xu 2006): separates water from built-up land better than NDWI."""
    return normalized_difference(green, swir1)


def nbr(nir, swir2) -> np.ndarray:
    """Normalized Burn Ratio."""
    return normalized_difference(nir, swir2)


def bsi(swir1, red, nir, blue) -> np.ndarray:
    """Bare Soil Index: ((SWIR + Red) - (NIR + Blue)) / ((SWIR + Red) + (NIR + Blue))."""
    s = np.asarray(swir1, dtype=np.float64) + np.asarray(red, dtype=np.float64)
    v = np.asarray(nir, dtype=np.float64) + np.asarray(blue, dtype=np.float64)
    return normalized_difference(s, v)


INDICES = {
    "ndvi": (ndvi, ("nir", "red")),
    "ndwi": (ndwi, ("green", "nir")),
    "mndwi": (mndwi, ("green", "swir16")),
    "nbr": (nbr, ("nir", "swir22")),
    "bsi": (bsi, ("swir16", "red", "nir", "blue")),
}
"""Index name -> (function, Earth Search asset names in argument order)."""
