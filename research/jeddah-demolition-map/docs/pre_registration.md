# Piece F: Pre-registration

**Project:** Basira / jeddah-demolition-map
**Author:** Ahmed Zainaddin
**Locked:** 2026-12-10
**Status:** Pre-registered. No Sentinel data for this grid has been read. Piece E's district-level
series (same city, same orbit) has been seen; this piece uses a new, finer unit and a blind
detector, and fixes its thresholds here before the grid is read.

## Question

Piece E showed that radar drops when Jeddah districts are razed, *if you already know where and
when to look*. Can a blind radar detector, run over the whole city with no dates or places given,
find the 2021–2022 demolitions and leave established districts alone?

## Grid and data

- Area: 39.10–39.40 E, 21.40–21.72 N (Jeddah from Al Basateen in the north to Al Fadl and Umm Al
  Salam in the south-east).
- Cells: 500 m × 500 m squares in UTM zone 37N (EPSG:32637), aligned to the area's south-west
  corner.
- Radar: Sentinel-1 RTC VV (Planetary Computer), relative orbit 14 (locked in piece E), January
  2020 to November 2026. For each month, the orbit-14 acquisition date nearest the 15th; all scenes
  from that date are averaged in linear power onto the grid (GDAL average resampling), then
  converted to dB. Optical data are not used.

## Detector (fixed)

For every cell and every candidate month *m* from 2020-07 to 2026-05:
step(*m*) = mean VV of the 12 months after *m* minus the 12 months before (*m* excluded), with at
least 6 radar months on each side. A cell is **flagged** if its most negative step is −1.5 dB or
lower; its **drop month** is the month of that step.

Cells whose median VV is below −15 dB (open sea and very smooth ground) are excluded.

## Reference districts (OpenStreetMap polygons, `data/districts.geojson`, fetched 2026-12-10)

A cell belongs to a district if its centre falls inside the polygon.

- **Razed:** Bani Malik, Al Wurud, Al Rawabi, Al Muntazahat, Al Adl, Al Fadl, Umm Al Salam
  (scheduled starts May–Aug 2022, Saudi Gazette 22 and 30 May 2022), and Ghulail (razed before
  Ramadan 2022, Amnesty International June 2022).
- **Established:** Al Hamra, Al Rawdah, Al Zahra, Al Naeem, Al Salamah, Al Basateen.
- **Unclear (reported only in part; not used in H1 or H2):** Al Jamiah, Al Aziziyah, Al Rehab,
  Al Rabwah.

## Hypotheses

- **H1, where (primary).** Counting only flags whose drop month falls in the campaign
  (2021-10 to 2022-12): the flagged share of cells in razed districts is at least 0.25, *and* at
  least 5 times the flagged share in established districts.
- **H2, when (primary).** For each of the seven razed districts with a scheduled start and at least
  4 cells, the median drop month of its campaign-window flags lies within 3 months of the scheduled
  start. At least 5 of the 7 must pass.
- **Primary rule:** H1 and H2 both pass.
- **Descriptive:** the city map of flagged cells coloured by drop year; flags in the four unclear
  districts; flags outside all labelled districts and their drop months; H1 recomputed at −1.0 and
  −2.0 dB thresholds (sensitivity only).

## Halts

- Fewer than 70 radar months in the grid: halt.
- A razed district with fewer than 4 valid cells is reported and left out of H2.

## What ships

A memo, the map, the per-district table and the grid of monthly values (`data/vv_grid.npz`),
whichever way the result goes. Nulls ship as nulls.
