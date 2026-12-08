# Piece C: Pre-registration (DRAFT, not locked)

**Project:** Basira / radar-construction-signal
**Author:** Ahmed Zainaddin
**Status:** DRAFT. Not locked. No data for the new sites may be pulled until this document is
committed with status LOCKED and the site boxes below are filled in.

## Question

Does Sentinel-1 VV backscatter rise at Saudi sites where construction is publicly reported to have
started, and stay flat where nothing is being built?

The exploratory fusion note (`research/sar-optical-fusion/`, 2026-12-08) found that Qiddiya's VV
backscatter rose about +0.31 dB a year from 2020 to 2026, 13 times faster than Diriyah Gate, and
moved against the bare-soil index (r = −0.47). That note was not pre-registered, and it used the
three sites whose data we have already seen. Piece C tests the radar signal on sites we have not
looked at.

## What already counts against the idea (stated before the test)

- Diriyah Gate is under heavy construction, yet its VV trend was only +0.02 dB a year.
- King Salman Park's series has unexplained high values in early 2020.
So a site-box radar trend may miss construction that does not add tall, hard structures, and the
test may fail. A failure ships as the result.

## Sites

Qiddiya, King Salman Park and Diriyah Gate are excluded: their data shaped the hypotheses.

Active sites (construction start reported in public sources, inside the window):

| Key | Site | Reported start | Source | Box (lon_min, lat_min, lon_max, lat_max) |
|---|---|---|---|---|
| new_murabba | New Murabba / Mukaab excavation, NW Riyadh | groundwork Oct 2023; excavation 86% by late 2024 | AGBI Oct 2023; Saudi Gazette / Argaam 2024 | TBD from published site plan |
| expo_2030 | Expo 2030 Riyadh site | construction reported begun by Apr 2026 | Gulf News 15 Apr 2026 | TBD |
| ksia_runway3 | King Salman International Airport, third runway | works begun ~Dec 2025 | MEED 31 Dec 2025 | TBD |
| (one more, optional) | | | | |

Control sites (no reported construction in the window):

| Key | Site | Why | Box |
|---|---|---|---|
| desert_control | Undisturbed desert outside Riyadh | no development | TBD |
| built_control | Established built-up district | already built before 2020 | TBD |

Boxes are fixed from public maps and news before any Sentinel data for these sites is read. Each
box is about the size of the exploratory site boxes. Their sources are recorded here at lock.

## Data and method (fixed, same as the exploratory note)

- Window: 2020-01 to 2026-11, monthly.
- Sentinel-1 RTC (Planetary Computer): the site's most common relative orbit, the scene closest
  to the Sentinel-2 date each month, mean VV over the box, in dB.
- Sentinel-2 L2A (Earth Search): best scene each month; median BSI over clear pixels (SCL).
- Code: `research/sar-optical-fusion/scripts/build_series.py` with a new site list. No changes to
  the extraction.

## Hypotheses and tests

- **H1 (step):** at each active site, mean VV in the 12 months after the reported start minus the
  12 months before is at least **+0.5 dB**. Where fewer than 12 months follow the start, use all
  months after it (minimum 6; see halts).
- **H2 (trend):** Theil–Sen VV trend over the whole window: at least **+0.15 dB a year** at active
  sites; between **−0.05 and +0.05 dB a year** at control sites.
- **H3 (disagreement):** Pearson r(VV, BSI) is negative at active sites. Reported with n; no
  threshold, descriptive.

**Primary result:** the radar construction signal holds if H1 passes at all but at most one active
site AND both controls pass their H2 band. Anything else is a null result and ships as one.

## Halts (pre-registered, reported as findings)

- Fewer than 60 radar months in the chosen orbit at a site: halt that site.
- Fewer than 6 radar months after the reported start: H1 halts for that site (H2 still runs).
- Box falls partly outside one radar orbit's footprint: halt that site.

## Out of scope

Parcel-level maps, ascending/descending orbit mixing, VH, terrain or moisture corrections,
ground truth.

## Deliverables

`data/series_<site>.csv`, `data/results.json`, one figure of VV series with reported start dates,
and a short memo in Ahmed's plain voice. Cite as: Zainaddin, A. (2027). Basira piece C.
