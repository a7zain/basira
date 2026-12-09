"""Piece C: monthly Sentinel-2 and Sentinel-1 series for the four pre-registered sites.

Author: Ahmed Zainaddin (Basira). Extraction only, copied from the fusion note's
build_series.py with no method changes; only the site list (explicit boxes from
docs/pre_registration.md) and the output names differ. No tests are run here.

For each site and month:
- Sentinel-2 L2A (Earth Search): the best scene, its clear share from the scene
  classification layer, and the median NDVI and BSI over clear pixels.
- Sentinel-1 RTC (Planetary Computer): the scene from the site's most common
  relative orbit closest to the Sentinel-2 date, and the mean VV backscatter in dB.

Usage:
    python research/radar-construction-signal/scripts/build_series.py [--opener-cafile PATH]
"""

from __future__ import annotations

import argparse
import collections
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from basira import indices, stac
from basira.sar.ops import to_db

OUT = Path(__file__).resolve().parents[1] / "data"
START, END = "2020-01-01", "2026-11-30"


SITES = {  # (lon_min, lat_min, lon_max, lat_max), locked in docs/pre_registration.md
    "mukaab": (46.5657, 24.8057, 46.5725, 24.8115),
    "expo_2030": (46.6947, 24.8693, 46.7219, 24.9004),
    "built_control": (46.7170, 24.6500, 46.7350, 24.6680),
    "desert_control": (47.0000, 25.1500, 47.0200, 25.1700),
}


def s1_monthly(bbox, opener):
    items = stac.search_s1_rtc(bbox, START, END)
    orbits = collections.Counter(i.properties.get("sat:relative_orbit") for i in items)
    orbit = orbits.most_common(1)[0][0]
    by = collections.defaultdict(list)
    for it in items:
        if it.properties.get("sat:relative_orbit") == orbit:
            by[it.datetime.strftime("%Y-%m")].append(it)
    return orbit, by


def s1_value(item, bbox, opener):
    vv, _ = stac.read_bbox(item.assets["vv"].href, bbox, opener=opener)
    lin = vv[np.isfinite(vv) & (vv > 0)]
    return round(float(to_db(lin.mean())), 3) if lin.size else None


def build(key, opener):
    bbox = SITES[key]
    s2 = stac.best_per_month(stac.search_s2(bbox, START, END, max_cloud=60))
    orbit, s1 = s1_monthly(bbox, opener)

    def one(month, tries=3):
        for attempt in range(tries):
            try:
                return _one(month)
            except Exception as exc:  # network reads fail now and then; retry, then record the gap
                if attempt == tries - 1:
                    print(key, month, "failed:", type(exc).__name__, flush=True)
                    return {"site": key, "month": month, "s2_item": "", "clear_share": None, "ndvi": None,
                            "bsi": None, "s1_item": "", "s1_orbit": orbit, "vv_db": None}

    def _one(month):
        row = {"site": key, "month": month, "s2_item": "", "clear_share": None, "ndvi": None, "bsi": None,
               "s1_item": "", "s1_orbit": orbit, "vv_db": None}
        it = s2.get(month)
        if it is not None:
            b = stac.read_s2_bands(it, ["red", "nir", "swir16", "blue", "scl"], bbox, opener=opener)
            clear = stac.clear_mask(b["scl"])
            nd = indices.ndvi(b["nir"], b["red"])
            bs = indices.bsi(b["swir16"], b["red"], b["nir"], b["blue"])
            ok = clear & np.isfinite(nd) & np.isfinite(bs)
            row.update(s2_item=it.id, clear_share=round(float(clear.mean()), 3))
            if ok.any():
                row.update(ndvi=round(float(np.median(nd[ok])), 4), bsi=round(float(np.median(bs[ok])), 4))
        cands = s1.get(month, [])
        if cands:
            ref = it.datetime if it is not None else cands[0].datetime
            best = min(cands, key=lambda c: abs((c.datetime - ref).total_seconds()))
            row.update(s1_item=best.id, vv_db=s1_value(best, bbox, opener))
        print(key, month, flush=True)
        return row

    months = sorted(set(s2) | set(s1))
    with ThreadPoolExecutor(12) as ex:
        return list(ex.map(one, months))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--opener-cafile", help="CA bundle for an HTTPS proxy (optional)")
    ap.add_argument("--site", help="one site key (default: all four)")
    args = ap.parse_args()
    opener = None
    if args.opener_cafile:
        import ssl

        import fsspec

        fs = fsspec.filesystem("https", client_kwargs={"trust_env": True},
                               ssl=ssl.create_default_context(cafile=args.opener_cafile), skip_instance_cache=True)
        opener = fs.open
    OUT.mkdir(parents=True, exist_ok=True)
    for key in [args.site] if args.site else list(SITES):
        if (OUT / f"series_{key}.csv").exists():
            print(key, "already extracted, skipped", flush=True)
            continue
        rows = build(key, opener)
        with open(OUT / f"series_{key}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(key, len(rows), "months", flush=True)


if __name__ == "__main__":
    main()
