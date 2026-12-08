---
title: "Piece A — Construction ground at Riyadh's Vision 2030 sites"
author: Ahmed Zainaddin
date: 2026-12-08
---

# Piece A — Is Qiddiya's "greening" really construction ground?

*Ahmed Zainaddin · Basira research · methods memo · analysis closed 10 May 2026, written up 8 December 2026*

## §0 — Summary

Sentinel-2 shows Qiddiya, an entertainment city being built on desert west of Riyadh, gaining vegetation index (NDVI) between 2020 and 2026, even though no new water reaches most of the site. [Piece B](../dust-honesty/) tested whether airborne dust explains that. It does not: dust moves NDVI by about −0.002 across its normal range. This piece tests the other explanation, which is bare construction ground (graded fill, earthworks and exposed rock).

**At Qiddiya, it does.** In months with more exposed bare ground, the NDVI reading is higher once season and dust are accounted for. The slope is +0.69 NDVI-residual units per unit of the Bare Soil Index (BSI), with a 95% interval of +0.34 to +1.04. Across the normal range of bare ground, that adds up to +0.0074 NDVI. The effect is statistically clear and also larger than the 0.005 threshold piece B set as the smallest change that matters for monitoring. Both pre-registered tests pass.

The result does not carry over to the other two sites. King Salman Park had too few usable months to test (12, against a floor of 20). At Diriyah Gate the estimate points the other way and its interval crosses zero, so it is inconclusive.

Eight pre-registered stop rules fired along the way. They are reported below as results, because most of them say something about the data itself, especially about how thin the harmonized Landsat–Sentinel record is over this part of Saudi Arabia.

## §1 — Design

The question, fixed before any analysis on 4 May 2026 (commit `afcf80c`):

> Does substrate-aware L30+S30 fusion reduce false-positive change detections at active-construction Vision 2030 sites relative to S30-alone?

S30 and L30 are the Sentinel-2 and Landsat 8/9 halves of NASA's Harmonized Landsat Sentinel-2 product (HLS). All three sites fall in a single tile, MGRS 38RPN, so every site sees exactly the same satellite overpasses.

The work was split into six sub-questions, each with its own stop rule:

| Step | Question | Stop rule |
|---|---|---|
| SA1 | What does bare ground look like at each site (BSI per scene)? | fewer than 5 clear bare-ground scenes per sensor |
| SA2 | Can each site be split into construction phases from BSI? | BSI variance below 0.005 |
| SA3 | Does BSI predict the NDVI anomaly once dust is controlled? | fewer than 20 usable months at a site |
| SA4 | Does Landsat's SWIR band separate bare ground from plants better than Sentinel-2 alone? | Landsat on fewer than 50% of Sentinel-2 dates (±1 day) |
| SA5 | Does a bare-ground mask cut false change alarms by at least 30%? | fewer than 15 known-contamination months at Qiddiya |
| SA6 | Does the Qiddiya result hold at the other two sites? | (see §5) |

The piece has no external ground truth of what was actually built. Its claims are therefore of the form "the pipeline behaves differently here", not "this is the real surface change".

One amendment was made under the dated rules (Amendment 01, 9 May 2026). When SA2 halted, later steps that needed SA2's top quartile used SA1's 75th-percentile bare-ground flag instead. That is the same cut point, so the substitution changes nothing of substance.

## §2 — Bare ground, site by site (SA1, SA2)

The Bare Soil Index is BSI = ((SWIR + Red) − (NIR + Blue)) / ((SWIR + Red) + (NIR + Blue)). For Sentinel-2 the bands are B11, B4, B8A and B2; for Landsat they are B6, B4, B5 and B2. B8A is used for NIR so that the two sensors cover the same 855–885 nm window.

The 75th-percentile BSI, the threshold for a "bare-ground month", already separates the sites:

| Site | 75th-percentile BSI | Clear Sentinel-2 scenes (cloud < 10%) |
|---|---|---|
| Qiddiya | +0.1834 | 128 |
| King Salman Park | +0.1498 | 49 |
| Diriyah Gate | +0.1432 | 282 |

Qiddiya's bare-ground threshold is 28% higher than Diriyah's at the same percentile. The bare-ground signal is visible before any inferential test.

SA2 halted at all three sites. Averaged over each site's box, BSI varies 50 to 100 times less than the pre-registered threshold (variance 0.000099 at Qiddiya, 0.000052 at King Salman Park and 0.000055 at Diriyah). Construction phases cannot be recovered from a site-wide average, because grading in one corner and landscaping in another cancel out. That is a finding about spatial scale: phase mapping has to work per parcel, not per site.

## §3 — The mechanism test at Qiddiya (SA3)

The model, fixed in advance (`sa3_implementation.md`, commit `8468395`):

`NDVI residual ~ BSI + dust + site fixed effects`, with HC3 robust standard errors.

The NDVI residual is each month's NDVI minus that site's average for the same calendar month (the climatology from piece B). Dust is MERRA-2 dust optical depth (DUEXTTAU). Sentinel-2 (S30) scenes only.

Two criteria had to pass, both pre-registered:

1. **Significance:** the 95% interval for the BSI coefficient excludes zero.
2. **Magnitude:** coefficient × interquartile range of BSI is above 0.005 NDVI, the smallest change piece B defined as mattering for monitoring.

| | BSI coefficient | 95% interval | Effect over normal BSI range | Verdict |
|---|---|---|---|---|
| Pooled, three sites | — | — | +0.00131 | inconclusive |
| **Qiddiya** | **+0.6892** | **+0.34 to +1.04** | **+0.0074** | **bare ground drives the signal** |
| King Salman Park | — | — | — | halted: 12 usable months (floor 20) |
| Diriyah Gate | −0.3767 | −0.91 to +0.15 | −0.0044 | inconclusive, opposite sign |

A dash means the value was not computed, either because the step halted or because only the pooled effect is reported.

The pooled result fails because Diriyah's negative estimate cancels Qiddiya's positive one. That is exactly the case the per-site arm was built to catch. At Qiddiya both criteria pass. With piece B's dust result, that closes the question. The apparent greening at Qiddiya is partly the satellite reading exposed construction ground, not plants.

Why would bare ground raise NDVI? A plausible account is that fresh fill and crushed rock reflect more strongly in the near-infrared than the darker desert surface they replace. That pushes NDVI up a little without any vegetation. This piece measures the effect but does not test the mineral cause, which is out of scope (§6).

## §4 — The cross-sensor and operational tests halted (SA4, SA5)

**SA4: Landsat coverage.** The paired Sentinel-2/Landsat design needed a Landsat scene within ±1 day of at least half of Sentinel-2's dates. The real shares were 16.4% at Qiddiya, 20.4% at King Salman Park and 18.8% at Diriyah, so it halted at all three. This is a property of the sensor schedule at tile 38RPN, not of any one site: the harmonized record is structurally thin here, whichever sensor is denser. The pre-scoped fallback (SA4C, native Landsat pairs) was not run, because it needs its own pre-registration.

**SA5: false-alarm test.** The operational test compares a plain Sentinel-2 change detector with one that masks bare-ground months. It needed at least 15 "known contamination" months at Qiddiya: months flagged both by piece B's vegetation-ramp test (V4) and by the SA1 bare-ground flag. There were 10, so it halted.

The reason is itself the third piece of evidence. V4 fires when NDVI rises the way real vegetation does. At Qiddiya, bare ground raises NDVI *without* that pattern, so the two flags rarely coincide. The bare-ground signal ate the overlap the test depended on. SA5B, the fallback with a wider window, was not run, because it needs its own pre-registration.

## §5 — Generalization (SA6)

SA6 asked whether the Qiddiya result holds at the other sites. SA3's per-site arm had already run exactly that analysis, so SA6 was closed on 10 May 2026 without new computation (commit `a9a4f8e`):

- **King Salman Park:** not testable. It had only 49 clear scenes against 128 and 282 at the other sites, on identical overpasses, and 12 usable months after matching with dust data.
- **Diriyah Gate:** inconclusive, with the opposite sign. One hypothesis is that finished, landscaped surfaces couple BSI and NDVI differently from active earthworks. That is a hypothesis, not a claim.
- **Qiddiya:** confirmed by both criteria. This is a single-site result.

The bounded conclusion: bare-ground-aware change detection matters at sites under active construction, which Qiddiya shows. Whether it matters at finished or stalled sites is not answered here.

## §6 — What this cannot claim

- There is no ground-truth survey. The contamination labels in SA5 come from Basira's own flags (piece B's V4 and SA1's bare-ground flag), not from an external source.
- It covers one region, one HLS tile and one period (2020–2026).
- Out of scope: SAR-optical fusion, bare-ground mineralogy (fill versus alluvium versus rock), and other cities.

## §7 — Halts and receipts

Eight stop rules fired: SA2 three times, SA3 once (King Salman Park), SA4 three times and SA5 once (Qiddiya). Each halted step was reported as it stood. No step was redesigned mid-run to get past its rule.

| Halt | Rule | Value |
|---|---|---|
| SA2 Qiddiya, King Salman Park, Diriyah | BSI variance ≥ 0.005 | 0.000099, 0.000052, 0.000055 |
| SA3 King Salman Park | ≥ 20 usable months | 12 |
| SA4 Qiddiya, King Salman Park, Diriyah | Landsat on ≥ 50% of dates | 16.4%, 20.4%, 18.8% |
| SA5 Qiddiya | ≥ 15 contamination months | 10 |

**Reproduce.** The pre-registration, amendment, implementation spec and closure are in [`docs/`](https://github.com/a7zain/basira/tree/main/research/construction-substrate-by-site/docs), and the scripts are in [`scripts/`](https://github.com/a7zain/basira/tree/main/research/construction-substrate-by-site/scripts). SA1 runs on Google Earth Engine in about 7 hours. SA3 to SA5 take under a minute each over SA1's outputs. Halt receipts are written to `data/halts/`, which is regenerated from the locked HLS catalog rather than committed.

**Cite.** Zainaddin, A. (2026). *Piece A: Is Qiddiya's "greening" really construction ground?* Basira research. https://a7zain.github.io/basira/research/construction-substrate-by-site/
