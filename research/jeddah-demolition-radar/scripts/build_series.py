"""Piece E: monthly Sentinel-2 and Sentinel-1 series for the pre-registered Jeddah districts.

Author: Ahmed Zainaddin (Basira). Extraction only, copied from the fusion note's
build_series.py (pieces C and D). Locked orbit rule: the relative orbit that appears most
often in the catalogue over the seven active districts, fixed for every Jeddah site. Site boxes are from docs/pre_registration.md. No tests are run here.

For each site and month:
- Sentinel-2 L2A (Earth Search): the best scene, its clear share from the scene
  classification layer, and the median NDVI and BSI over clear pixels.
- Sentinel-1 RTC (Planetary Computer): the scene from the site's most common
  relative orbit closest to the Sentinel-2 date, and the mean VV backscatter in dB.

Usage:
    python research/jeddah-demolition-radar/scripts/build_series.py [--opener-cafile PATH]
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
    "bani_malik": (39.1924, 21.5261, 39.2410, 21.5407),
    "al_wurud": (39.1925, 21.5111, 39.2175, 21.5268),
    "al_rawabi": (39.2603, 21.4525, 39.2793, 21.4886),
    "al_muntazahat": (39.2682, 21.4467, 39.3095, 21.4886),
    "al_adl": (39.2793, 21.4361, 39.3053, 21.4525),
    "al_fadl": (39.3038, 21.4153, 39.3475, 21.4497),
    "umm_al_salam": (39.3054, 21.4238, 39.3889, 21.4835),
    "ghulail": (39.1979, 21.4450, 39.2166, 21.4589),
    "al_hamra": (39.1496, 21.5088, 39.1794, 21.5418),
    "al_rawdah": (39.1427, 21.5485, 39.1737, 21.5810),
    "al_zahra": (39.1209, 21.5721, 39.1443, 21.6109),
    "al_naeem": (39.1305, 21.6109, 39.1556, 21.6446),
}
ACTIVE = ["bani_malik", "al_wurud", "al_rawabi", "al_muntazahat", "al_adl", "al_fadl", "umm_al_salam"]


def locked_orbit():
    """Most common relative orbit over the active districts (scene list only, no pixels)."""
    c = collections.Counter()
    for k in ACTIVE:
        c.update(i.properties.get("sat:relative_orbit") for i in stac.search_s1_rtc(SITES[k], START, END))
    return c.most_common(1)[0][0]


ORBIT = None


def s1_monthly(bbox, opener):
    items = stac.search_s1_rtc(bbox, START, END)
    global ORBIT
    if ORBIT is None:
        ORBIT = locked_orbit()
        print("locked orbit", ORBIT, flush=True)
    orbit = ORBIT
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
    ap.add_argument("--site", help="one site key (default: all)")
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
