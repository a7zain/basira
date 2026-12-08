"""Credential-free Sentinel access through STAC.

- Sentinel-2 Level-2A from Element 84's Earth Search
  (https://earth-search.aws.element84.com/v1). Cloud-optimized GeoTIFFs are read
  with HTTP range requests, so only the pixels inside the box are downloaded.
  Reflectance = DN × 0.0001 (Earth Search has already removed the 2022+
  processing-baseline offset; see ``earthsearch:boa_offset_applied``).
- Sentinel-1 RTC (radiometrically terrain-corrected gamma-nought) from
  Microsoft Planetary Computer, signed with the optional
  ``planetary-computer`` package.

Needs the ``stac`` extra: ``pip install -e ".[stac]"``.
"""

from __future__ import annotations

from collections import defaultdict

import numpy as np

EARTH_SEARCH = "https://earth-search.aws.element84.com/v1"
PLANETARY_COMPUTER = "https://planetarycomputer.microsoft.com/api/stac/v1"

S2_SCALE = 1e-4
SCL_CLEAR = (4, 5, 6, 7)  # vegetation, bare soil, water, unclassified
"""Sentinel-2 scene-classification values counted as clear."""


def _client(url: str):
    import pystac_client

    return pystac_client.Client.open(url)


def search_s2(bbox, start: str, end: str, max_cloud: float = 30.0) -> list:
    """Sentinel-2 L2A items over ``bbox`` between ``start`` and ``end`` (ISO dates)."""
    search = _client(EARTH_SEARCH).search(
        collections=["sentinel-2-l2a"],
        bbox=list(bbox),
        datetime=f"{start}/{end}",
        query={"eo:cloud_cover": {"lt": max_cloud}},
    )
    return list(search.items())


def search_s1_rtc(bbox, start: str, end: str) -> list:
    """Sentinel-1 RTC items from Planetary Computer, signed for reading."""
    items = list(
        _client(PLANETARY_COMPUTER)
        .search(collections=["sentinel-1-rtc"], bbox=list(bbox), datetime=f"{start}/{end}")
        .items()
    )
    try:
        import planetary_computer

        items = [planetary_computer.sign(i) for i in items]
    except ImportError:  # pragma: no cover - reading unsigned assets will fail
        pass
    return items


def best_per_month(items) -> dict[str, object]:
    """Pick one item per calendar month: full tiles first, then least cloud."""
    by = defaultdict(list)
    for it in items:
        by[it.datetime.strftime("%Y-%m")].append(it)

    def key(it):
        p = it.properties
        return (p.get("s2:nodata_pixel_percentage", 0) > 5, p.get("eo:cloud_cover", 0))

    return {m: min(v, key=key) for m, v in sorted(by.items())}


def read_bbox(href: str, bbox, out_shape=None, opener=None) -> tuple[np.ndarray, object]:
    """Read the first band of a (cloud-optimized) raster inside a WGS84 ``bbox``.

    Returns (array as float32 with nodata as NaN, affine transform of the window).
    """
    import rasterio
    from rasterio.warp import transform_bounds
    from rasterio.windows import from_bounds

    kw = {"opener": opener} if opener else {}
    src = rasterio.open(href, **kw)
    try:
        bounds = transform_bounds("EPSG:4326", src.crs, *bbox)
        win = from_bounds(*bounds, transform=src.transform)
        read_kw = {"window": win, "boundless": True, "fill_value": 0}
        if out_shape is not None:
            read_kw["out_shape"] = out_shape
        arr = src.read(1, **read_kw).astype(np.float32)
        nodata = src.nodata
        transform = src.window_transform(win)
    finally:
        try:
            src.close()
        except Exception:  # some custom openers raise on close; the data is already read
            pass
    if nodata is not None:
        arr[arr == nodata] = np.nan
    arr[arr == 0] = np.nan
    return arr, transform


def read_s2_bands(item, bands, bbox, opener=None) -> dict[str, np.ndarray]:
    """Read Earth Search assets (e.g. ``["red", "nir", "scl"]``) on one grid.

    Every band is resampled to the shape of the first band. Reflectance bands
    are scaled to 0-1; ``scl`` is returned as class values.
    """
    out, shape = {}, None
    for b in bands:
        arr, _ = read_bbox(item.assets[b].href, bbox, out_shape=shape, opener=opener)
        shape = shape or arr.shape
        out[b] = arr if b == "scl" else arr * S2_SCALE
    return out


def clear_mask(scl: np.ndarray) -> np.ndarray:
    return np.isin(np.nan_to_num(scl, nan=0).astype(int), SCL_CLEAR)


def index_series(aoi_bbox, index: str = "ndvi", start: str = "2020-01-01", end: str = "2026-12-31",
                 max_cloud: float = 30.0, min_clear: float = 0.5, opener=None) -> list[dict]:
    """Monthly median of a spectral index over a box, one best scene per month.

    Months whose clear share (by the scene classification layer) is below
    ``min_clear`` are kept with ``value = None`` so gaps stay visible.
    """
    from basira import indices

    fn, assets = indices.INDICES[index]
    rows = []
    for month, it in best_per_month(search_s2(aoi_bbox, start, end, max_cloud)).items():
        bands = read_s2_bands(it, list(assets) + ["scl"], aoi_bbox, opener=opener)
        clear = clear_mask(bands["scl"])
        share = float(clear.mean()) if clear.size else 0.0
        val = fn(*[bands[a] for a in assets])
        ok = clear & np.isfinite(val)
        rows.append({
            "month": month,
            "item": it.id,
            "cloud_cover": round(float(it.properties.get("eo:cloud_cover", np.nan)), 2),
            "clear_share": round(share, 3),
            "value": round(float(np.median(val[ok])), 4) if share >= min_clear and ok.any() else None,
        })
    return rows


def main(argv=None) -> int:
    """``basira series SITE``: monthly spectral-index series for a study site, no account needed."""
    import argparse
    import csv
    import sys

    from basira.timelapse.aois import get_bbox

    aliases = {"qiddiya": "qiddiya_core", "ksp": "king_salman_park", "diriyah": "diriyah_gate"}
    ap = argparse.ArgumentParser(prog="basira series", description=main.__doc__)
    ap.add_argument("site", help="qiddiya_core, king_salman_park, diriyah_gate (or qiddiya, ksp, diriyah)")
    ap.add_argument("--index", default="ndvi", choices=["ndvi", "ndwi", "mndwi", "nbr", "bsi"])
    ap.add_argument("--start", default="2020-01-01")
    ap.add_argument("--end", default="2026-12-31")
    ap.add_argument("--max-cloud", type=float, default=30.0)
    ap.add_argument("--min-clear", type=float, default=0.5)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    bbox = get_bbox(aliases.get(a.site, a.site))
    rows = index_series(bbox, a.index, a.start, a.end, a.max_cloud, a.min_clear)
    out = open(a.out, "w", newline="") if a.out else sys.stdout
    w = csv.DictWriter(out, fieldnames=["month", "item", "cloud_cover", "clear_share", "value"])
    w.writeheader()
    w.writerows(rows)
    if a.out:
        out.close()
        print(f"wrote {len(rows)} months to {a.out}", file=sys.stderr)
    return 0
