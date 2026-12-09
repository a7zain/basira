# Piece D: Pre-registration

**Project:** Basira / radar-drift-quiet-sites
**Author:** Ahmed Zainaddin
**Locked:** 2026-12-09
**Status:** Pre-registered. No Sentinel data for these sites has been read. No execution before
this document is committed.

## Question

Is there a common downward drift in Sentinel-1 VV backscatter (relative orbit 72) over quiet
ground around Riyadh between 2020 and 2026, and how wide is the normal spread of trends at quiet
sites?

Piece C (`research/radar-construction-signal/`) came back null partly because both of its controls
drifted slightly down (−0.064 and −0.054 dB a year), just outside a ±0.05 dB a year band that was
chosen by judgement, not measured. Its non-Mukaab sites all drifted down. This piece measures that
drift and the spread directly, on sites chosen by a fixed rule.

## Sites (chosen by geometry, not by looking at imagery)

Sixteen 0.02° × 0.02° boxes on two rings around central Riyadh (46.7167, 24.7136), at 45 km and
75 km, on the eight compass bearings 0°, 45°, …, 315°. Box = (lon_min, lat_min, lon_max, lat_max).

| Key | Box |
|---|---|
| q45_000 | 46.7067, 25.1090, 46.7267, 25.1290 |
| q45_045 | 47.0223, 24.9903, 47.0423, 25.0103 |
| q45_090 | 47.1530, 24.7036, 47.1730, 24.7236 |
| q45_135 | 47.0223, 24.4169, 47.0423, 24.4369 |
| q45_180 | 46.7067, 24.2982, 46.7267, 24.3182 |
| q45_225 | 46.3911, 24.4169, 46.4111, 24.4369 |
| q45_270 | 46.2604, 24.7036, 46.2804, 24.7236 |
| q45_315 | 46.3911, 24.9903, 46.4111, 25.0103 |
| q75_000 | 46.7067, 25.3793, 46.7267, 25.3993 |
| q75_045 | 47.2326, 25.1814, 47.2526, 25.2014 |
| q75_090 | 47.4505, 24.7036, 47.4705, 24.7236 |
| q75_135 | 47.2326, 24.2258, 47.2526, 24.2458 |
| q75_180 | 46.7067, 24.0279, 46.7267, 24.0479 |
| q75_225 | 46.1808, 24.2258, 46.2008, 24.2458 |
| q75_270 | 45.9629, 24.7036, 45.9829, 24.7236 |
| q75_315 | 46.1808, 25.1814, 46.2008, 25.2014 |

Some boxes may land on farms, roads, villages or new development. They are not moved by hand.
They are removed only by the optical exclusion rules below, which are applied by the analysis
script before it reads any radar value.

Piece C's two controls have already been seen, so they are not part of the primary test. Their
trends are shown next to the result for comparison only.

## Data and method (fixed, same as piece C)

- Window 2020-01 to 2026-11, monthly. Same extraction code as piece C, with one change: the radar
  orbit is fixed at relative orbit 72 for every site (piece C used each site's most common orbit,
  which was 72 at all four), so that all sites share one viewing geometry.
- Sentinel-2 L2A from Earth Search: best scene per month, SCL clear mask, median NDVI and BSI over
  clear pixels. Sentinel-1 RTC from Planetary Computer: mean linear VV over the box, in dB.
- Trend: Theil–Sen slope of monthly VV against decimal year (`basira.series.theil_sen_slope`).

## Exclusion rules (optical only, applied before radar)

A site is excluded if any of these holds:

1. **Vegetation.** Median NDVI over all clear months is above 0.12 (farms, irrigated land).
2. **Surface change.** The absolute Theil–Sen trend of monthly BSI is 0.005 a year or more
   (development, quarrying, grading).
3. **Coverage.** Fewer than 60 months with an orbit-72 radar value.

## Hypotheses

- **H1, common drift (primary).** Across retained sites, the median VV trend is below zero and the
  95% bootstrap interval for that median (resampling sites, 10,000 draws, seed 0) lies entirely
  below zero.
- **H2, size.** If H1 passes, the drift is called *material for piece C* when the median is at or
  below −0.03 dB a year (more than half of piece C's ±0.05 band).
- **Measured band (descriptive).** The 2.5th to 97.5th percentile range of retained sites' trends
  (and the min–max range) is reported as the normal spread of quiet-site trends. Piece C's controls
  are placed against it. This does not change piece C's locked result; it says what band a future
  test should use.
- **Year means (descriptive).** Mean VV anomaly by calendar year across retained sites (each site's
  anomaly from its own 2020–2026 mean), to show whether any drift is smooth or a step.

## Halts

- Fewer than 10 sites retained after exclusions: halt. The result is reported as a halt with the
  count and the rule that removed each site.
- A site whose extraction fails entirely is reported, not re-picked.

## What ships

A short memo with the result whichever way it goes, the per-site table (including excluded sites
and why), the figure, and the data. Nulls ship as nulls.
