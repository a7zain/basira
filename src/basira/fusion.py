"""SAR-optical change fusion.

Optical indices (NDVI, BSI) say *what* changed but go blind in dust and cloud.
Sentinel-1 radar sees through both but says less about what the change is.
Basira fuses the two at decision level, pixel by pixel:

- where the optical pair is valid, the optical change decides, and radar is
  used to check it (agreement statistics);
- where the optical pair is invalid (cloud, dust, nodata), the radar change
  fills the gap.

The ``source`` map records which sensor decided each pixel, so every fused
result can be traced and audited.

Source codes
------------
0  no valid data
1  optical only (radar unavailable)
2  radar only (optical invalid: the gap-fill case)
3  both valid, sensors agree
4  both valid, sensors disagree (optical decides)
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

NO_DATA, OPTICAL_ONLY, RADAR_ONLY, AGREE, DISAGREE = 0, 1, 2, 3, 4


@dataclass
class FusionResult:
    change: np.ndarray  # bool: fused "changed" decision
    source: np.ndarray  # uint8 codes above
    agreement: float  # share of both-valid pixels where sensors agree
    gap_filled: float  # share of all pixels decided by radar alone
    coverage_optical: float
    coverage_fused: float


def fuse_change(
    optical_delta,
    optical_valid,
    sar_delta_db,
    sar_valid=None,
    optical_threshold: float = 0.1,
    sar_threshold_db: float = 3.0,
) -> FusionResult:
    """Fuse an optical index difference with a SAR log-ratio into one change map.

    Parameters
    ----------
    optical_delta : index(after) - index(before), e.g. NDVI or BSI difference.
    optical_valid : bool mask, True where both optical dates are clear.
    sar_delta_db  : dB(after) - dB(before) from :func:`basira.sar.log_ratio`.
    sar_valid     : bool mask for radar (default: finite values).
    """
    od = np.asarray(optical_delta, dtype=np.float64)
    ov = np.asarray(optical_valid, dtype=bool) & np.isfinite(od)
    sd = np.asarray(sar_delta_db, dtype=np.float64)
    sv = np.isfinite(sd) if sar_valid is None else (np.asarray(sar_valid, bool) & np.isfinite(sd))

    oc = ov & (np.abs(np.nan_to_num(od)) > optical_threshold)
    sc = sv & (np.abs(np.nan_to_num(sd)) > sar_threshold_db)

    source = np.zeros(od.shape, dtype=np.uint8)
    both = ov & sv
    source[ov & ~sv] = OPTICAL_ONLY
    source[~ov & sv] = RADAR_ONLY
    source[both & (oc == sc)] = AGREE
    source[both & (oc != sc)] = DISAGREE

    change = np.where(ov, oc, sc)
    n = od.size
    nb = int(both.sum())
    return FusionResult(
        change=change,
        source=source,
        agreement=float((both & (oc == sc)).sum() / nb) if nb else float("nan"),
        gap_filled=float((~ov & sv).sum() / n),
        coverage_optical=float(ov.sum() / n),
        coverage_fused=float((ov | sv).sum() / n),
    )


def gap_fill_series(optical, optical_valid, sar, min_pairs: int = 6):
    """Fill invalid months of an optical series from a radar series by linear regression.

    Fits optical ~ a + b·sar on months where both exist and fills the rest.
    Returns (filled_series, was_filled_mask, r2). With fewer than ``min_pairs``
    overlapping months nothing is filled and r2 is NaN, so a weak relation is
    never used silently.
    """
    o = np.asarray(optical, dtype=np.float64)
    v = np.asarray(optical_valid, dtype=bool) & np.isfinite(o)
    s = np.asarray(sar, dtype=np.float64)
    pair = v & np.isfinite(s)
    filled = np.where(v, o, np.nan)
    was = np.zeros(o.shape, dtype=bool)
    if pair.sum() < min_pairs:
        return filled, was, float("nan")
    b, a = np.polyfit(s[pair], o[pair], 1)
    pred = a + b * s
    resid = o[pair] - pred[pair]
    ss_tot = ((o[pair] - o[pair].mean()) ** 2).sum()
    r2 = float(1 - (resid**2).sum() / ss_tot) if ss_tot > 0 else float("nan")
    fill = ~v & np.isfinite(s)
    filled[fill] = pred[fill]
    was[fill] = True
    return filled, was, r2


def main(argv=None) -> int:
    """``basira fuse``: fuse an optical index pair with a SAR pair into one audited change map.

    Output value = source * 10 + changed, where source is 0 none, 1 optical only,
    2 radar only (gap filled), 3 both agree, 4 both disagree (optical decides).
    """
    import argparse
    import json

    from basira.rasterio_io import read_band, write_band
    from basira.sar.ops import lee_filter, log_ratio, to_db

    ap = argparse.ArgumentParser(prog="basira fuse", description=main.__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("optical-before", "optical-after", "sar-before", "sar-after", "out"):
        ap.add_argument(f"--{name}", required=True)
    ap.add_argument("--optical-threshold", type=float, default=0.1)
    ap.add_argument("--sar-threshold", type=float, default=3.0, help="dB")
    ap.add_argument("--linear", action="store_true", help="SAR inputs are linear power, not dB")
    ap.add_argument("--lee", type=int, default=7)
    a = ap.parse_args(argv)
    ob, prof = read_band(a.optical_before)
    oa, _ = read_band(a.optical_after)
    sb, _ = read_band(a.sar_before)
    sa, _ = read_band(a.sar_after)
    if not (ob.shape == oa.shape == sb.shape == sa.shape):
        ap.error("all four rasters must share a grid")
    if a.linear:
        sb = to_db(lee_filter(np.nan_to_num(sb), a.lee) if a.lee else sb)
        sa = to_db(lee_filter(np.nan_to_num(sa), a.lee) if a.lee else sa)
    res = fuse_change(oa - ob, np.isfinite(oa) & np.isfinite(ob), log_ratio(sb, sa),
                      optical_threshold=a.optical_threshold, sar_threshold_db=a.sar_threshold)
    write_band(a.out, res.source * 10 + res.change.astype(np.uint8), prof, "uint8")
    print(json.dumps({"agreement": round(res.agreement, 4), "gap_filled": round(res.gap_filled, 4),
                      "coverage_optical": round(res.coverage_optical, 4),
                      "coverage_fused": round(res.coverage_fused, 4)}))
    return 0
