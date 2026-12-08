# Basira (بصيرة)

**What can free satellite data honestly say about Saudi Arabia's transformation?**

Basira watches three Vision 2030 sites around Riyadh (Qiddiya, King Salman Park and Diriyah Gate) from Sentinel-1 radar and Sentinel-2 optical imagery, every month from January 2020 to April 2026. It then tests which of the changes it sees are real and which come from dust, bare construction ground or gaps in the data.

[![Tests](https://github.com/a7zain/basira/actions/workflows/tests.yml/badge.svg)](https://github.com/a7zain/basira/actions/workflows/tests.yml)

**Live site:** https://a7zain.github.io/basira/
**Author:** Ahmed Zainaddin · [LinkedIn](https://www.linkedin.com/in/ahmed-zainaddin)

---

## Results so far

| Study | Question | Result |
|---|---|---|
| [Dust honesty](https://a7zain.github.io/basira/research/dust-honesty/) (complete) | Does airborne dust inflate Sentinel-2 vegetation readings over Riyadh? | No, not in practice. The bias is about −0.002 NDVI across the normal range of dust (aerosol optical depth), too small to matter. |
| Construction substrate (analysis complete, write-up in progress) | Is the apparent "greening" at construction sites really bare construction ground? | **Qiddiya: yes.** More exposed bare ground goes with a higher vegetation reading (slope +0.69, 95% CI +0.34 to +1.04). King Salman Park: too few clear scenes to test (49). Diriyah: inconclusive. |

Both studies were pre-registered: the questions, tests and stop rules were written and committed before the analysis ran. When data ran short, the work stopped and the stop is reported as a result. The documents are in [`research/`](research/).

## What the pipeline does

- **Sentinel-2 monthly time series:** 76 cloud-screened monthly scenes, Jan 2020 to Apr 2026, at 10–20 m.
- **Sentinel-1 SAR change detection:** ground-control-point geometric correction, Lee speckle filter, log-ratio change between dates, K-means classes.
- **Vegetation analytics:** per-pixel NDVI time series, monthly climatology, anomaly flags (|z| > 2), hotspot ranking.
- **Research engines:** HLS (harmonized Landsat–Sentinel) on Google Earth Engine, plus MERRA-2, CAMS and TROPOMI aerosol records.
- **Outputs:** quarterly timelapses, before/after sliders, a static site with no backend.

## Repository layout

```
index.html, css/, js/, assets/   Public site (GitHub Pages)
research/                        Pre-registered research pieces, scripts and write-ups
src/basira/                      The pipeline as one Python package
  sar/                           Sentinel-1 preprocessing, log-ratio change, classes
  timelapse/                     Per-site Sentinel-2 monthly series and timelapses
  ndvi/                          Riyadh NDVI time series, anomalies, hotspots
  cli.py                         The `basira` command
tests/                           Unit tests (run on every push)
webapp/                          Earlier Riyadh dashboard (Leaflet)
archive/                         Superseded first-version scripts, kept for reference
docs/                            Design notes and session logs
```

## Run it

Python 3.11+, a free Copernicus Data Space account with a Sentinel Hub OAuth client, and (for the research engines) a Google Earth Engine project.

```bash
pip install -e ".[report]"     # installs the `basira` command
cp .env.example .env           # add your Sentinel Hub client ID and secret

basira list                    # every stage, grouped by pipeline
basira run sar                 # Sentinel-1: preprocess -> change -> classes -> validation sites
basira run ndvi                # Sentinel-2: monthly scenes -> NDVI -> anomalies -> hotspots
basira tl-download --aoi qiddiya_core --start 2020-01 --end 2026-04
basira tl-render --aoi qiddiya_core --format mp4
basira sar-detect --threshold 2.5   # any single stage, with its own options
```

Run commands from inside the repository; outputs go to `data/`, `outputs/` and `webapp/data/` as before. For development: `pip install -e ".[report,dev]"`, then `pytest` and `ruff check .`.

## Limits

- No ground-truth survey of the sites. Basira reports where the satellite signal behaves differently, not what was built.
- One region (Riyadh) and three sites.
- SAR change is relative and not calibrated to sigma-nought. K-means classes are descriptive, not labels such as "construction."
- 10 of the 76 monthly scenes have partial coverage.

## Next

1. Write up the construction-substrate study (methods memo plus site pieces).
2. Fuse radar and optical data month by month, so dust and cloud stop leaving gaps.
3. Use Basira as the change-detection engine for the Tayf case studies (gas flares, mangroves), on the same code.

---

Built by Ahmed Zainaddin, an electrical engineer (BS, University of Colorado Boulder) with satellite hardware experience from the SHAMS nanosatellite at KACST, building the data side of the same chain. *Basira* means insight.
