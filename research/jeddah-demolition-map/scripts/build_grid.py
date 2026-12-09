"""Piece F: monthly Sentinel-1 VV on a fixed 500 m grid over Jeddah (orbit 14).

Author: Ahmed Zainaddin (Basira). Extraction only; the detector lives in analyze.py.
Locked in docs/pre_registration.md: area 39.10-39.40 E, 21.40-21.72 N; 500 m cells in EPSG:32637
aligned to the south-west corner; per month, the orbit-14 date nearest the 15th, all scenes from
that date averaged in linear power (GDAL average resampling), then converted to dB.

Writes data/vv_grid.npz with vv_db (months x rows x cols, float32, NaN = no data), months,
transform (GDAL order) and crs.

Usage:
    python research/jeddah-demolition-map/scripts/build_grid.py
"""

from __future__ import annotations

import collections
import datetime as dt
from pathlib import Path

import numpy as np

from basira import stac

OUT = Path(__file__).resolve().parents[1] / "data"
AREA = (39.10, 21.40, 39.40, 21.72)
CELL = 500.0
CRS = "EPSG:32637"
ORBIT = 14
START, END = "2020-01-01", "2026-11-30"


def grid():
    from rasterio.transform import from_origin
    from rasterio.warp import transform_bounds

    x0, y0, x1, y1 = transform_bounds("EPSG:4326", CRS, *AREA)
    cols = int(np.ceil((x1 - x0) / CELL))
    rows = int(np.ceil((y1 - y0) / CELL))
    return from_origin(x0, y0 + rows * CELL, CELL, CELL), rows, cols


def read_scene(href, transform, rows, cols):
    import rasterio
    from rasterio.enums import Resampling
    from rasterio.vrt import WarpedVRT

    with rasterio.open(href) as src:
        src_nodata = src.nodata if src.nodata is not None else 0
        with WarpedVRT(src, crs=CRS, transform=transform, width=cols, height=rows,
                       resampling=Resampling.average, src_nodata=src_nodata, nodata=np.nan,
                       dtype="float32") as vrt:
            arr = vrt.read(1).astype(np.float32)
    arr[~np.isfinite(arr) | (arr <= 0)] = np.nan
    return arr


def main():
    transform, rows, cols = grid()
    items = [i for i in stac.search_s1_rtc(AREA, START, END) if i.properties.get("sat:relative_orbit") == ORBIT]
    by_month = collections.defaultdict(lambda: collections.defaultdict(list))
    for it in items:
        by_month[it.datetime.strftime("%Y-%m")][it.datetime.date()].append(it)
    months, cube = [], []
    y, m = 2020, 1
    while (y, m) <= (2026, 11):
        key = f"{y}-{m:02d}"
        layer = np.full((rows, cols), np.nan, np.float32)
        dates = by_month.get(key, {})
        if dates:
            mid = dt.date(y, m, 15)
            day = min(dates, key=lambda d: (abs((d - mid).days), d))
            stack = []
            for it in dates[day]:
                for attempt in range(3):
                    try:
                        try:
                            import planetary_computer
                            it = planetary_computer.sign(it)
                        except ImportError:
                            pass
                        stack.append(read_scene(it.assets["vv"].href, transform, rows, cols))
                        break
                    except Exception as exc:  # flaky network reads: retry, then record the gap
                        if attempt == 2:
                            print(key, it.id, "failed:", type(exc).__name__, flush=True)
            if stack:
                with np.errstate(all="ignore"):
                    lin = np.nanmean(np.stack(stack), axis=0)
                layer = (10 * np.log10(lin)).astype(np.float32)
            print(key, day, len(dates[day]), "scenes", int(np.isfinite(layer).sum()), "cells", flush=True)
        else:
            print(key, "no scene", flush=True)
        months.append(key)
        cube.append(layer)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "vv_grid.npz", vv_db=np.stack(cube), months=np.array(months),
                        transform=np.array(transform.to_gdal()), crs=CRS)
    print("grid", rows, "x", cols, "cells,", len(months), "months", flush=True)


if __name__ == "__main__":
    main()
