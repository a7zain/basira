# Basira (بصيرة)

**What can free satellite data honestly say about Saudi Arabia's transformation?**

Basira watches three Vision 2030 sites around Riyadh (Qiddiya, King Salman Park and Diriyah Gate) from Sentinel-1 radar and Sentinel-2 optical imagery, every month from January 2020 to April 2026. It then tests which of the changes it sees are real and which come from dust, bare construction ground or gaps in the data.

[![Tests](https://github.com/a7zain/basira/actions/workflows/tests.yml/badge.svg)](https://github.com/a7zain/basira/actions/workflows/tests.yml)

**Live site:** https://a7zain.github.io/basira/
**Author:** Ahmed Zainaddin · [LinkedIn](https://www.linkedin.com/in/ahmed-zainaddin) · License: MIT (code), CC BY 4.0 (research text and data) · [How to cite](CITATION.cff)

---

## Results so far

| Study | Question | Result |
|---|---|---|
| [Dust honesty](https://a7zain.github.io/basira/research/dust-honesty/) (complete) | Does airborne dust inflate Sentinel-2 vegetation readings over Riyadh? | No, not in practice. The bias is about −0.002 NDVI across the normal range of dust (aerosol optical depth), too small to matter. |
| [Construction ground](https://a7zain.github.io/basira/research/construction-substrate-by-site/) (complete) | Is the apparent "greening" at construction sites really bare construction ground? | **Qiddiya: yes.** More exposed bare ground goes with a higher vegetation reading (slope +0.69, 95% CI +0.34 to +1.04; the effect passes the 0.005 NDVI threshold that matters). King Salman Park: too few clear scenes to test. Diriyah: inconclusive. |
| [Radar–optical fusion](https://a7zain.github.io/basira/research/sar-optical-fusion/) (exploratory) | Can Sentinel-1 radar fill the months that cloud or dust make unusable? | Not month by month: on held-out months its bare-ground prediction is about as good as guessing the average. But at Qiddiya radar backscatter rose about 2 dB over 2020–2026 (+0.31 dB a year, 13 times Diriyah's rate), an independent record of construction. |
| [Radar at new sites](https://a7zain.github.io/basira/research/radar-construction-signal/) (complete, pre-registered) | Does radar backscatter step up when construction starts at new Riyadh sites, and stay flat where nothing changes? | **Null under the locked rule.** Mukaab steps up 3.2 dB in its reported start month (Oct 2023), then falls as the pit deepens. The Expo 2030 site shows no step after 7 months, and both controls drift slightly (about −0.06 dB a year). |
| [Radar drift at quiet ground](https://a7zain.github.io/basira/research/radar-drift-quiet-sites/) (complete, pre-registered) | Is there a common radar drift over quiet desert around Riyadh? | **No.** Median trend at 16 quiet sites −0.020 dB a year (95% CI −0.035 to +0.036). Quiet-site trends span −0.08 to +0.17 dB a year, so piece C's ±0.05 band was too tight. |
| [Jeddah demolitions](https://a7zain.github.io/basira/research/jeddah-demolition-radar/) (complete, pre-registered) | Can radar see whole neighbourhoods being razed? | **Yes.** VV fell by 0.5 dB or more at 5 of 7 Jeddah districts razed in 2022, on their scheduled dates (up to −1.8 dB), while 4 control districts stayed flat. |
| [Jeddah demolition map](https://a7zain.github.io/basira/research/jeddah-demolition-map/) (complete, pre-registered) | Can a blind radar detector, given no dates or places, map the demolitions across Jeddah? | **Null on the locked test, useful map.** 11% of razed-district cells flagged in the 2022 campaign window vs 0.6% in established districts (19 times fewer, but the test needed 25%). The largest drop often comes in 2023 as clearance continues. The map also shows a large cleared area in central-south Jeddah that was not in the reference set. |

The first two studies were pre-registered: the questions, tests and stop rules were written and committed before the analysis ran. When data ran short, the work stopped and the stop is reported as a result. The documents are in [`research/`](research/).

## What the pipeline does

- **Sentinel-2 monthly time series:** 76 cloud-screened monthly scenes, Jan 2020 to Apr 2026, at 10–20 m.
- **Sentinel-1 SAR change detection:** ground-control-point geometric correction, Lee speckle filter, log-ratio change between dates, K-means classes.
- **Vegetation analytics:** per-pixel NDVI time series, monthly climatology, anomaly flags (|z| > 2), hotspot ranking.
- **Radar–optical fusion:** an audited change map that records which sensor decided each pixel, plus radar gap-filling for unusable optical months.
- **Research engines:** HLS (harmonized Landsat–Sentinel) on Google Earth Engine, plus MERRA-2, CAMS and TROPOMI aerosol records.
- **Outputs:** quarterly timelapses, before/after sliders, a static site with no backend.

## Install

```bash
pip install -e ".[stac,report]"    # the `basira` command, credential-free Sentinel access, PDF report
basira list                        # every stage and tool
```

For development: `pip install -e ".[stac,report,dev]"`, then `pytest` and `ruff check .`. The tests use synthetic data, need no network, and run on every push.

## Use

**Tools that need no account** (any site, any rasters):

```bash
basira series qiddiya --index ndvi --start 2020-01-01 --end 2026-04-30 --out qiddiya_ndvi.csv
basira series qiddiya --index bsi --out qiddiya_bsi.csv
basira change before_vv.tif after_vv.tif --linear --out change.tif     # SAR log-ratio, ±3 dB
basira fuse --optical-before a.tif --optical-after b.tif \
            --sar-before c.tif --sar-after d.tif --linear --out fused.tif
```

`basira series` reads Sentinel-2 Level-2A from Earth Search with HTTP range requests and keeps one best scene per month. Months that cloud makes unusable stay in the output as gaps. Sentinel-1 RTC radar comes from Microsoft Planetary Computer (`basira.stac.search_s1_rtc`).

**The original pipelines** need a free Copernicus Data Space account with a Sentinel Hub OAuth client in `.env` (see `.env.example`):

```bash
basira run sar                     # Sentinel-1: preprocess -> change -> classes -> validation sites
basira run ndvi                    # Sentinel-2: monthly scenes -> NDVI -> anomalies -> hotspots
basira tl-download --aoi qiddiya_core --start 2020-01 --end 2026-04
basira tl-render --aoi qiddiya_core --format mp4
basira sar-detect --threshold 2.5  # any single stage, with its own options
```

Run these from inside the repository; outputs go to `data/`, `outputs/` and `webapp/data/`.

**From Python:**

```python
from basira import fusion, indices, series
from basira.stac import index_series
from basira.timelapse.aois import get_bbox

rows = index_series(get_bbox("qiddiya_core"), "bsi", "2024-01-01", "2024-12-31")
```

| Module | What it holds |
|---|---|
| `basira.indices` | NDVI, NDWI, MNDWI, NBR, BSI |
| `basira.sar.ops` | Lee filter, dB conversion, log-ratio change and change classes, as plain array functions |
| `basira.series` | Monthly climatology, anomaly z-scores, persistence, Theil–Sen trend |
| `basira.scoring` | Composite hotspot score (0.5 vegetation loss, 0.4 change, 0.1 anomaly) |
| `basira.fusion` | Radar–optical change fusion and gap-filling, with a per-pixel source map |
| `basira.stac` | Earth Search (Sentinel-2) and Planetary Computer (Sentinel-1 RTC) access |
| `basira.detectors` | Detectors shared with the Tayf case studies: Sentinel-2 gas-flare hotspots, site persistence, shore vegetation (mangrove) mask |
| `basira.sar`, `basira.ndvi`, `basira.timelapse`, `basira.report` | The pipeline stages that built the site and the Riyadh dashboard |

## Repository layout

```
index.html, css/, js/, assets/   Public site (GitHub Pages)
research/                        Research pieces: pre-registrations, scripts, write-ups
src/basira/                      The Python package and the `basira` command
  sar/  timelapse/  ndvi/        Pipeline stages
src/phase1_aois.py               Shim so the locked research scripts can still import src.phase1_aois
tests/                           Unit tests
webapp/                          Earlier Riyadh dashboard (Leaflet)
archive/                         Superseded first-version scripts, kept for reference
docs/                            Design notes and session logs
```

## Limits

- No ground-truth survey of the sites. Basira reports where the satellite signal behaves differently, not what was built.
- One region (Riyadh) and three sites.
- SAR change is relative and not calibrated to sigma-nought. K-means classes are descriptive, not labels such as "construction."
- 10 of the 76 monthly scenes have partial coverage.

## Next

1. Pre-register a fusion study that tests radar gap-filling against held-out clear months.
2. Map construction phases per parcel instead of per site (piece A showed that site averages wash them out).
3. Run the Tayf case studies (gas flares, Tarut Bay mangroves) directly from `basira.detectors`, so one tested codebase serves both projects.

---

Built by Ahmed Zainaddin, an electrical engineer (BS, University of Colorado Boulder) with satellite hardware experience from the SHAMS nanosatellite at KACST, building the data side of the same chain. *Basira* means insight.
