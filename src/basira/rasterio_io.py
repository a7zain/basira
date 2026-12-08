"""Small raster read/write helpers shared by the command-line tools."""

from __future__ import annotations

import numpy as np


def read_band(path):
    """First band as float32 with nodata as NaN, plus the rasterio profile."""
    import rasterio

    with rasterio.open(path) as src:
        arr = src.read(1).astype(np.float32)
        if src.nodata is not None:
            arr[arr == src.nodata] = np.nan
        return arr, src.profile


def write_band(path, arr, profile, dtype):
    import rasterio

    p = dict(profile)
    p.update(count=1, dtype=dtype, nodata=None, compress="deflate")
    with rasterio.open(path, "w", **p) as dst:
        dst.write(np.asarray(arr).astype(dtype), 1)
