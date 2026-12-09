*Ahmed Zainaddin · Basira research · pre-registered test · locked and written up 10 December 2026*

## Summary

[Piece C](../radar-construction-signal/) failed partly because its two control sites drifted slightly down over 2020–2026 (−0.064 and −0.054 dB a year), just outside a ±0.05 dB a year band I had picked by judgement. This piece asks whether that drift is real across quiet ground, and how wide the normal spread of trends is. Before reading any data, I [pre-registered](docs/pre_registration.md) 16 desert boxes on two rings around Riyadh, chosen by geometry alone.

**The primary result is null: there is no common drift.** All 16 sites passed the optical screens (no farms, no surface change). Their median VV trend is −0.020 dB a year, and its 95% bootstrap interval runs from −0.035 to +0.036, so it includes zero.

**The useful finding is the spread.** Quiet desert trends range from −0.077 to +0.174 dB a year (2.5th to 97.5th percentile: −0.067 to +0.170). Both of piece C's controls sit inside that range. Piece C's locked result stays null, but its ±0.05 band was too tight for seven years of single-box radar. A future test should use a band measured like this, not a guessed one.

![Left: VV trend at each quiet site, with piece C's band and controls. Right: mean VV anomaly by year across all sites.](figures/quiet_site_trends.png)

## What was tested

- **Sites.** 0.02° boxes (about 2 km) at 45 km and 75 km from central Riyadh on the eight compass bearings. Same Sentinel-1 RTC VV (relative orbit 72) and Sentinel-2 L2A extraction as piece C, January 2020 to November 2026, 82 radar months per site.
- **Optical screens, applied before reading radar.** A site was dropped if its median NDVI was above 0.12, its bare-soil index trended by 0.005 a year or more, or it had fewer than 60 radar months. None was dropped. The highest NDVI was 0.112, at the box nearest Al Kharj's farms.
- **H1 (primary).** Median trend below zero, with the bootstrap 95% interval entirely below zero. Result: median −0.020, interval [−0.035, +0.036]. **Fails.**
- **H2.** Only applies if H1 passes. Not reached.

## What the data show (descriptive)

- **Most sites drift slightly down and a few drift up.** Ten of 16 trends are negative, all small (−0.01 to −0.08 dB a year), and one is zero. Five rise, three of them clearly: q75_090 (+0.17), q45_045 (+0.16) and q45_135 (+0.09 dB a year). These are the reason there is no common drift. I did not check what is on the ground there. A rising trend on bare desert could be new tracks, fencing or gravel works too small to move the bare-soil index. Or it could be a moisture or roughness change.
- **Years matter more than trend.** Averaged over all sites, 2021 sits +0.48 dB above normal and 2023 sits −0.36 dB below. A swing of that size, in only one or two years, can tilt a seven-year trend by a few hundredths of a dB a year. It is enough to push a site out of a ±0.05 band on its own. I have not tested why those years differ. Rain and soil moisture are the obvious candidate.
- **Satellite changes.** On orbit 72, every scene up to May 2026 is from Sentinel-1A, and Sentinel-1D takes over from June 2026. In June 2026, when both appear, the two agree within 0.05 dB on average. So the switch does not explain the drift.

## Limits

- Desert only. Built-up quiet ground, like piece C's Al Malaz control, may behave differently.
- One orbit, one region, seven years. The bootstrap resamples sites, not months, so it ignores the shared year-to-year swings. That makes the interval honest about site-to-site spread, but not about a drift that all sites share every year.
- The four rising sites were not inspected on imagery. Doing so would be exploratory.

## Reproduce

`scripts/build_series.py` (run by `.github/workflows/piece-d-extract.yml`) pulls the series. `scripts/analyze.py` applies the locked tests and writes `data/results.json`. `scripts/figure.py` draws the figure. All data are in `data/`.

**Cite.** Zainaddin, A. (2026). *Piece D: Is there a radar drift over quiet ground around Riyadh?* Basira research. https://a7zain.github.io/basira/research/radar-drift-quiet-sites/
