# Piece C: Pre-registration

**Project:** Basira / radar-construction-signal
**Author:** Ahmed Zainaddin
**Locked:** 2026-12-08
**Status:** Pre-registered. No Sentinel data for these sites has been read. No execution before
this document is committed.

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

Boxes come from OpenStreetMap geometry (queried 2026-12-08 through Nominatim and Overpass) and
public news, never from Sentinel imagery. Box = (lon_min, lat_min, lon_max, lat_max), WGS84.

Active sites (construction start reported in public sources, inside the window):

| Key | Site | Box | Reported start used for H1 | Sources |
|---|---|---|---|---|
| mukaab | Mukaab excavation, New Murabba, NW Riyadh | 46.5657, 24.8057, 46.5725, 24.8115 | 2023-10 | OSM way 1360102817 ("Mukaab", landuse=construction); AGBI Oct 2023 (groundwork begins, excavation contract to China Harbour); Saudi Gazette / Argaam late 2024 (excavation 86% complete) |
| expo_2030 | Expo 2030 Riyadh site, north Riyadh | 46.6947, 24.8693, 46.7219, 24.9004 | 2026-04 | OSM way 1230049020 ("الرياض إكسبو 2030", landuse=construction); Gulf News 15 Apr 2026 (construction has begun) |

The start used for Expo 2030 is the latest public date. If works began earlier, the "before"
window already contains some construction, which biases H1 toward a null. That is accepted.

Excluded before any data was read: King Salman International Airport third runway (works reported
around Dec 2025, MEED 31 Dec 2025). No public geometry for the new runway was found in OSM, and a
box drawn without it would be a guess.

Control sites (no reported construction in the window):

| Key | Site | Box | Why |
|---|---|---|---|
| built_control | Western Al Malaz, central Riyadh | 46.7170, 24.6500, 46.7350, 24.6680 | Residential district built decades before 2020 (OSM relation 13254461); the box avoids the Al Malaz metro station (46.7445, 24.6604) |
| desert_control | Open desert NE of Riyadh | 47.0000, 25.1500, 47.0200, 25.1700 | No mapped development in OSM |

If a public source later shows construction inside a control box during the window, that is
reported as a finding and the control is not swapped.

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

**Primary result:** the radar construction signal holds if H1 passes at both active sites AND both
controls pass their H2 band. Anything else is a null result and ships as one. With two active
sites this is a small test; the memo says so.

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
