# Piece E: Pre-registration

**Project:** Basira / jeddah-demolition-radar
**Author:** Ahmed Zainaddin
**Locked:** 2026-12-10
**Status:** Pre-registered. No Sentinel data for these sites has been read. No execution before
this document is committed.

## Question

When whole neighbourhoods are demolished, does Sentinel-1 VV backscatter drop?

Piece C found that radar reacted when excavation started at Mukaab, then fell as the pit deepened,
and nothing at the Expo site. That suggests radar responds to some kinds of ground change and not
others. Demolition is the clearest case to test: standing buildings give strong radar returns
(walls and the ground form corner reflectors), and a cleared lot gives a weak one. If radar cannot
see whole neighbourhoods being razed, it will not see subtler change either.

Jeddah's 2021–2022 redevelopment campaign razed 32 informal districts on a public schedule. The
dates below come from the Jeddah Mayoralty's schedule as reported by Okaz / Saudi Gazette,
30 May 2022 ("20 Jeddah districts will have facelift without razing",
saudigazette.com.sa/article/621178) and 22 May 2022 (saudigazette.com.sa/article/620823).

## Sites

District geometry from OpenStreetMap (administrative relations, queried through Nominatim on
2026-12-10). The box is the relation's bounding box, so it also covers some ground outside the
district. That dilutes any step and biases the test toward a null; it is accepted rather than
tuned. Box = (lon_min, lat_min, lon_max, lat_max).

Active sites: demolition start publicly scheduled after Eid al-Fitr 2022.

| Key | District | OSM | Box | Demolition start (reported) | Month used |
|---|---|---|---|---|---|
| bani_malik | Bani Malik | relation 20039303 | 39.1924, 21.5261, 39.2410, 21.5407 | removal 28 May 2022 | 2022-05 |
| al_wurud | Al Wurud | relation 20039309 | 39.1925, 21.5111, 39.2175, 21.5268 | removal 28 May 2022 | 2022-05 |
| al_rawabi | Al Rawabi | relation 20039238 | 39.2603, 21.4525, 39.2793, 21.4886 | razing 11–25 Jun 2022 | 2022-06 |
| al_muntazahat | Al Muntazahat | relation 20039296 | 39.2682, 21.4467, 39.3095, 21.4886 | removal from 25 Jun 2022 | 2022-06 |
| al_adl | Al Adl | relation 20039335 | 39.2793, 21.4361, 39.3053, 21.4525 | demolition from 30 Jul 2022 | 2022-07 |
| al_fadl | Al Fadl | relation 20039333 | 39.3038, 21.4153, 39.3475, 21.4497 | demolition from 30 Jul 2022 | 2022-07 |
| umm_al_salam | Umm Al Salam | relation 20039346 | 39.3054, 21.4238, 39.3889, 21.4835 | removal from 13 Aug 2022 | 2022-08 |

Quwaizah (removal from 9 Jul 2022) and Kilo 14 North have no OSM district geometry and are
excluded. The start month itself is left out of the step test, so a start late in a month does not
matter.

Secondary site (descriptive only, date not public):

| Key | District | OSM | Box | Note |
|---|---|---|---|---|
| ghulail | Ghulail | relation 20039313 | 39.1979, 21.4450, 39.2166, 21.4589 | Named by Amnesty International (June 2022) among districts razed between Oct 2021 and May 2022; among the 20 razed before Ramadan 2022 |

Controls: long-established districts not on any demolition list.

| Key | District | OSM | Box |
|---|---|---|---|
| al_hamra | Al Hamra | relation 20039233 | 39.1496, 21.5088, 39.1794, 21.5418 |
| al_rawdah | Al Rawdah | relation 20039328 | 39.1427, 21.5485, 39.1737, 21.5810 |
| al_zahra | Al Zahra | relation 20039317 | 39.1209, 21.5721, 39.1443, 21.6109 |
| al_naeem | Al Naeem | relation 20039324 | 39.1305, 21.6109, 39.1556, 21.6446 |

If a public source later shows demolition inside a control in 2021–2023, it is reported as a
finding, not swapped.

## Data and method (fixed, same code as pieces C and D)

- Window 2020-01 to 2026-11, monthly. Sentinel-2 L2A (Earth Search): best scene per month, SCL
  clear mask, median NDVI and BSI over clear pixels. Sentinel-1 RTC (Planetary Computer): mean
  linear VV over the box, in dB, from the relative orbit that covers the active sites most often
  (chosen by the extraction script from the catalogue's scene list, before any pixel is read, and
  then fixed for every Jeddah site).
- Step: mean VV over the 12 months after the start month minus the 12 months before it (start
  month excluded), as in piece C.

## Hypotheses

- **H1, step down (primary).** At least 5 of the 7 active sites show a step of −0.5 dB or lower.
- **H2, controls flat (primary).** Using 2022-06 (the median active start) as the date, at least 3
  of the 4 controls show a step between −0.5 and +0.5 dB.
- **Primary rule:** H1 and H2 both pass.
- **H3, optical agrees (descriptive).** Bare-soil index rises across the same dates at active sites.
- **Ghulail (descriptive).** The month of the largest drop in the 12-month rolling mean of VV
  between 2021-07 and 2022-12, and its size.
- **Recovery (descriptive).** Mean VV for 2025–2026 against the before window, at each active site.

## Halts

- A site with fewer than 60 radar months is dropped and reported. If fewer than 5 active sites
  remain, H1 halts.
- A site with fewer than 6 radar months in either step window is dropped from H1 or H2 and
  reported.

## What ships

A memo with the result whichever way it goes, the per-site table, the figure and the data.
Nulls ship as nulls.
