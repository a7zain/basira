---
title: "Piece C — Does radar see construction start at new sites?"
---

*Ahmed Zainaddin · Basira research · pre-registered test · locked 9 December 2026, written up 9 December 2026*

## Summary

The [radar–optical fusion note](../sar-optical-fusion/) found that Sentinel-1 radar backscatter (VV) at Qiddiya rose about +0.31 dB a year from 2020 to 2026, while the vegetation and bare-ground readings told their own story. That was found after looking at the data, so it could be luck. This piece tests it properly: before pulling any data I locked a [pre-registration](docs/pre_registration.md) that says what radar should do at two new construction sites in Riyadh and at two places where nothing should change.

**The primary result is null.** The locked rule needed three things at once: a step up of at least 0.5 dB at both new sites when construction started, and a flat trend (within ±0.05 dB a year) at both control sites. Only one of the four checks passed.

| Site | Role | Step at reported start | Trend 2020–2026 | Test |
|---|---|---|---|---|
| Mukaab (New Murabba) | active, start Oct 2023 | **+3.18 dB** (12 months before, 11 after) | −0.37 dB/yr | step passes, trend fails |
| Expo 2030 site | active, start Apr 2026 | −0.13 dB (7 months after) | −0.01 dB/yr | fails |
| Al Malaz (built-up) | control | — | −0.064 dB/yr | just outside ±0.05 |
| Desert east of Riyadh | control | — | −0.054 dB/yr | just outside ±0.05 |

Radar did react at Mukaab, and on the month the project was reported to start. It did not react at the Expo site, and the controls were not quite flat enough. Under the rule I wrote before seeing the data, that is a null, and it ships as one.

![Monthly Sentinel-1 VV backscatter at the four sites, January 2020 to November 2026. The red dashed line marks the reported construction start.](figures/vv_series.png)

## What was tested

**Question.** If Qiddiya's rising radar signal is really construction, radar should also show a clear change when work starts at other sites, and stay flat where nothing is being built.

**Sites.** Each box comes from public OpenStreetMap geometry, so anyone can check it.

- *Mukaab* (OSM way 1360102817), the cube at the centre of New Murabba. Excavation was reported to start in October 2023.
- *Expo 2030 site* (OSM way 1230049020), north of King Khalid Airport. Site work was reported to start in April 2026.
- *Built-up control*, western Al Malaz: an old, fully built neighbourhood.
- *Desert control*, 0.02° box of open desert east of Riyadh with no development.

A third active site, the King Salman International Airport third runway, was dropped before any data was pulled because there is no public geometry for it.

**Data.** For each site and each month from January 2020 to November 2026 (83 months): Sentinel-1 radiometrically terrain-corrected VV backscatter from relative orbit 72 (Planetary Computer), and Sentinel-2 L2A bare-soil index (BSI) and NDVI with the scene classification cloud mask (Earth Search). The pull ran in a GitHub Actions workflow and was checked row for row against a second run on my own computer. Every site has 82 radar months; January 2024 has no orbit-72 scene anywhere.

**Hypotheses (locked).**

- *H1, step.* Mean VV in the 12 months after the reported start minus the 12 months before is at least +0.5 dB at each active site.
- *H2, trend.* Theil–Sen VV trend is at least +0.15 dB a year at active sites, and inside ±0.05 dB a year at controls.
- *H3, link.* VV and BSI are negatively correlated at active sites, as at Qiddiya (r = −0.47). Descriptive only.
- *Primary rule.* H1 passes at both active sites **and** both controls stay inside the H2 band.
- *Halts.* Fewer than 60 radar months at a site, or fewer than 6 months after a start. Neither halt fired: the Expo site has 7 months after its start, so it was tested, with 7 months instead of 12.

## Results

**Mukaab.** Average VV jumps from about −8.7 dB to about −5.1 dB in October 2023, the reported start month, and stays high through 2024. The 12-month step is +3.18 dB, six times the threshold. Then it falls: the yearly mean goes from −5.3 dB in 2024 to −8.7 dB in 2025 and −11.2 dB in 2026, well below where it started. So the 2020–2026 trend is negative (−0.37 dB a year) and H2 fails. VV and BSI are not negatively linked here (r = +0.13, n = 81).

**Expo 2030 site.** No step: −0.13 dB with 7 months of data after April 2026. The series looks like the years before it, with the same seasonal swing of about one decibel. One very bright month in mid-2025 (about −3 dB) stands out and is not explained.

**Controls.** Both drift slightly down: −0.064 dB a year in Al Malaz and −0.054 dB a year in the desert. Both are just outside the ±0.05 band I set. The desert has a strong seasonal cycle of about 2 dB, low in winter and high in summer, which is the dominant feature of its series.

**H3.** The VV–BSI link is negative at the Expo site (r = −0.06) and both controls (about −0.23), and positive at Mukaab. None of these is near Qiddiya's −0.47.

## What it could mean (exploratory, not tested)

Everything in this section came from looking at the results. None of it was in the pre-registration.

1. **Radar sees the start of excavation, then the pit.** The Mukaab jump at the exact reported month is hard to call chance. A plausible reading is that new machinery, spoil heaps and vertical cut faces raise backscatter at first, and then a deep, smooth, wide pit sends more of the radar signal away from the satellite, so backscatter drops below the old level. If so, "construction raises radar" is only true for some phases. Qiddiya, which is mostly building up on graded ground, and Mukaab, which is digging down, would give opposite trends.

2. **Small common drift.** All four sites drift down, and the three non-Mukaab sites by similar amounts (−0.01 to −0.06 dB a year). That could be a small change in the radar product or calibration over time, rather than anything on the ground. It is too small to matter for Qiddiya's +0.31 dB a year, but it is large enough to break a ±0.05 band. A future control band should be set from a wider set of quiet sites, not chosen in advance.

3. **Seven months is too short at the Expo site.** Early site work on flat desert may not change the surface much. This site should be tested again once 12 full months have passed after April 2026.

4. **Short bright spikes at Mukaab in 2021–2022** (six single months between −2 and +4 dB) look like demolition of the old buildings on the site, but I did not check this.

## Limits

- Construction start dates come from news and project announcements, not site records. A start that was off by a few months would blur the step.
- Each site is one box averaged into one number a month. Mukaab's box is small (about 700 m by 650 m), so a few bright objects can move the average.
- One orbit (72) only, so the viewing angle is fixed. Other orbits were not checked.
- Two active sites and two controls is a small sample. A null here says the locked rule failed at these four sites, not that radar cannot track construction.
- No ground truth. As in the other Basira pieces, the claim is about how the satellite signal behaves, not about what was built.

## What comes next

A follow-up should be pre-registered separately and should (a) model excavation and build-up as different phases rather than one direction, (b) set the control band from many quiet sites, and (c) retest the Expo site after April 2027.

## Reproduce

Everything is in the repository under [`research/radar-construction-signal/`](https://github.com/a7zain/basira/tree/main/research/radar-construction-signal). `scripts/build_series.py` pulls the monthly series (needs internet access to Earth Search and Planetary Computer; the workflow `.github/workflows/piece-c-extract.yml` runs it in GitHub Actions). `scripts/analyze.py` applies the locked tests and writes `data/results.json`. `scripts/figure.py` draws the figure. The pulled series are committed in `data/`, so the analysis runs offline in a second.

**Cite.** Zainaddin, A. (2026). *Piece C: Does radar see construction start at new sites?* Basira research. https://a7zain.github.io/basira/research/radar-construction-signal/
