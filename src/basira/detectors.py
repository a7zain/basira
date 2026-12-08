"""Detectors shared with the Tayf case studies (Ahmed Zainaddin).

- :func:`flare_hotspots`: active gas flares in Sentinel-2 short-wave infrared
  (Tayf Case Study 02, Eastern Province gas flares 2025-2026).
- :func:`site_persistence`: group hot pixels from many scenes into sites and
  measure how often each site is lit.
- :func:`shore_vegetation`: persistent green vegetation connected to the
  shoreline, such as mangrove (Tayf Case Study 03, Tarut Bay 2019-2026).

All functions take reflectance arrays scaled 0-1 on a common grid.
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage


def flare_hotspots(b8a, b11, b12, background_size: int = 9) -> np.ndarray:
    """Boolean map of pixels that look like an active flame.

    A 20 m pixel is hot when B12 > 0.8, B11 > 0.6, B12 > 1.5 × B8A (bright roofs
    and sand are also bright in NIR, flames are not), and B12 is at least 0.3
    above its ``background_size`` × ``background_size`` median.
    """
    b8a, b11, b12 = (np.asarray(x, dtype=np.float32) for x in (b8a, b11, b12))
    valid = (b8a > 0) & (b11 > 0) & (b12 > 0)
    bg = ndimage.median_filter(np.nan_to_num(b12), size=background_size)
    return valid & (b12 > 0.8) & (b11 > 0.6) & (b12 > 1.5 * b8a) & (b12 - bg > 0.3)


def site_persistence(hot_stack, covered_stack=None, min_share: float = 0.5):
    """Group hot pixels across scenes into sites and score each site's persistence.

    Parameters
    ----------
    hot_stack : (T, H, W) bool, one hot map per scene.
    covered_stack : (T, H, W) bool, where each scene had valid data (default: everywhere).
    min_share : share of covering scenes a site must be hot in to count as persistent.

    Returns
    -------
    labels : (H, W) int, site id per pixel (0 = none).
    sites : list of dicts with id, n_pixels, row, col (centroid), scenes_hot,
        scenes_covered, share and persistent.
    """
    hot = np.asarray(hot_stack, dtype=bool)
    cov = np.ones_like(hot) if covered_stack is None else np.asarray(covered_stack, dtype=bool)
    ever = hot.any(axis=0)
    labels, n = ndimage.label(ever, structure=np.ones((3, 3)))
    sites = []
    for i in range(1, n + 1):
        m = labels == i
        lit = hot[:, m].any(axis=1)
        seen = cov[:, m].any(axis=1)
        share = float(lit.sum() / max(seen.sum(), 1))
        r, c = ndimage.center_of_mass(m)
        sites.append({"id": i, "n_pixels": int(m.sum()), "row": float(r), "col": float(c),
                      "scenes_hot": int(lit.sum()), "scenes_covered": int(seen.sum()),
                      "share": round(share, 3), "persistent": share >= min_share})
    return labels, sites


def shore_vegetation(ndvi_median, ndvi_scenes, sea, threshold: float = 0.3, min_share: float = 0.6,
                     max_inland_px: int = 100, shore_px: int = 30, min_patch_px: int = 10) -> np.ndarray:
    """Persistent green vegetation that belongs to the shoreline (mangrove and salt marsh).

    A pixel qualifies when its median NDVI is above ``threshold`` and NDVI is
    above ``threshold`` in at least ``min_share`` of the scenes (algae on tidal
    flats only look green at low tide, so they fail this), it lies within
    ``max_inland_px`` pixels of the sea, and its patch reaches within
    ``shore_px`` pixels of the sea. Patches smaller than ``min_patch_px``
    pixels are dropped. At 10 m, the defaults are 1 km, 300 m and 0.1 ha.
    """
    nd = np.asarray(ndvi_median, dtype=np.float32)
    scenes = np.nan_to_num(np.asarray(ndvi_scenes, dtype=np.float32))
    sea = np.asarray(sea, dtype=bool)
    green = (np.nan_to_num(nd) > threshold) & ((scenes > threshold).mean(axis=0) >= min_share) & ~sea
    green &= ndimage.binary_dilation(sea, iterations=max_inland_px)
    green = ndimage.binary_opening(green, np.ones((2, 2)))
    shore = ndimage.binary_dilation(sea, iterations=shore_px)
    labels, n = ndimage.label(green, structure=np.ones((3, 3)))
    if n == 0:
        return green
    touching = np.unique(labels[shore & green])
    sizes = ndimage.sum(green, labels, range(1, n + 1))
    keep = [t for t in touching if t > 0 and sizes[t - 1] >= min_patch_px]
    return np.isin(labels, keep)


def sea_mask(water_frequency, min_body_px: int = 20000, threshold: float = 0.5) -> np.ndarray:
    """Water bodies of at least ``min_body_px`` pixels where water was seen in ≥ ``threshold`` of scenes."""
    water = np.nan_to_num(np.asarray(water_frequency, dtype=np.float32)) >= threshold
    labels, n = ndimage.label(water)
    if n == 0:
        return water
    sizes = ndimage.sum(water, labels, range(1, n + 1))
    return np.isin(labels, 1 + np.where(sizes >= min_body_px)[0])
