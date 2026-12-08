# Can radar stand in for optical data at Riyadh's Vision 2030 sites?

*Ahmed Zainaddin · Basira research · exploratory note · 8 December 2026*

**Status: exploratory, not pre-registered.** This note sizes the question before a pre-registered fusion study is written. Treat its numbers as a first look.

## Why ask

Sentinel-2 vegetation and bare-ground indices go blind when dust or cloud fills a scene. Sentinel-1 radar sees through both. If radar could predict the optical indices, it could fill the blind months. This note tests that at Qiddiya, King Salman Park and Diriyah Gate, January 2020 to November 2026 (83 months).

## What was built

For each site and month, using the `basira` package (`basira.stac`, `basira.indices`, `basira.fusion`):

- **Sentinel-2 L2A** (Earth Search): the best scene of the month, its clear share from the scene classification layer, and the median NDVI and Bare Soil Index (BSI) over clear pixels in the site box.
- **Sentinel-1 RTC** (Planetary Computer): from the relative orbit most common over the site (orbit 72), the scene closest to the Sentinel-2 date, and the mean VV backscatter in dB.
- **Held-out test:** every fourth usable month was hidden, its BSI was predicted from radar with `basira.fusion.gap_fill_series` fitted on the other months, and the error was compared with the plain spread (standard deviation) of BSI.

Data: [`data/monthly_series_<site>.csv`](data/), [`data/summary.json`](data/summary.json). Code: [`scripts/build_series.py`](scripts/build_series.py), [`scripts/analyze.py`](scripts/analyze.py).

![Monthly Sentinel-2 bare-ground index and Sentinel-1 radar, 2020–2026](figures/fusion_series.png)

## What it shows

| Site | Usable optical months | Radar trend | r(radar, BSI) | Held-out BSI error vs spread | Fit R² |
|---|---|---|---|---|---|
| Qiddiya | 83 of 83 | **+0.31 dB a year** | −0.47 | 0.0089 vs 0.0117 | 0.27 |
| King Salman Park | 83 of 83 | +0.18 dB a year | +0.06 | 0.0075 vs 0.0098 | 0.01 |
| Diriyah Gate | 82 of 83 | +0.02 dB a year | +0.26 | 0.0089 vs 0.0106 | 0.06 |

1. **Cloud gaps are rare at Riyadh.** Taking the best scene of each month, the scene classification layer marked 248 of 249 site-months as usable. Cloud is not what limits optical monitoring here. Dust is, and the scene classification layer does not flag dust; that is what [piece B](../dust-honesty/) measured.
2. **Radar cannot stand in for the bare-ground index month by month.** On hidden months, the error of the radar prediction (mean absolute error 0.0075–0.0089) was almost as large as the ordinary month-to-month spread of BSI (standard deviation 0.0098–0.0117). That is about what you would get by guessing the site's average every month. At two of the three sites the fit explains almost nothing (R² 0.01 and 0.06). Filling BSI from radar would add noise dressed up as data.
3. **Radar is a second witness of its own.** At Qiddiya, VV backscatter rose steadily, by about 2 dB from 2020 to 2026, 13 times faster than at Diriyah. That is what new walls, roofs and steel do to a radar signal, and it does not depend on dust. The construction ground that inflates Qiddiya's NDVI ([piece A](../construction-substrate-by-site/)) moves the opposite way to radar (r = −0.47), so the two sensors disagree in a way that can be read.

**Reading:** the right fusion at these sites is not gap-filling one sensor with the other. It is two independent witnesses whose agreement and disagreement are recorded pixel by pixel, which is what `basira.fusion.fuse_change` and `basira fuse` do.

## Limits

- Site-box averages hide parcel-level change, as piece A found for BSI.
- One radar orbit and one polarization (VV), with no terrain or moisture correction beyond RTC.
- King Salman Park's radar series has unusually high values in early 2020 (near 0 dB). These are not yet explained and may come from a scene edge or a processing change. They are kept as recorded.
- In this extraction (median over the whole site box, best scene each month), Qiddiya's NDVI drifts slightly down (−0.002 a year). The rise in vegetation index discussed in pieces A and B comes from a different aggregation and scene set, so the two are not directly comparable.
- Not pre-registered. The next step is a pre-registered study that fixes the held-out design and the error threshold in advance.

**Cite:** Zainaddin, A. (2026). *Can radar stand in for optical data at Riyadh's Vision 2030 sites?* Basira research note. Data CC BY 4.0, code MIT. Contains modified Copernicus Sentinel data (2020–2026).
