*Ahmed Zainaddin · Basira research · pre-registered test · locked and written up 10 December 2026*

## Summary

In 2021 and 2022 Jeddah razed 32 informal districts on a public schedule. This piece asks a simple question: can Sentinel-1 radar see whole neighbourhoods being demolished? Standing buildings return a strong radar echo, because walls and the ground act like corner reflectors, and cleared lots return a weak one. Before reading any data, I [pre-registered](docs/pre_registration.md) seven districts with published demolition dates and four long-established districts as controls. The test asked for a VV drop of at least 0.5 dB, comparing the 12 months after each scheduled start with the 12 months before.

**The primary result is a pass.** Five of seven demolished districts dropped by at least 0.5 dB at their scheduled start, and all four controls stayed within ±0.5 dB.

| District | Scheduled start | VV step (12 after − 12 before) | 2025–26 vs before | Test |
|---|---|---|---|---|
| Al Rawabi | Jun 2022 | **−1.77 dB** | −3.53 dB | hit |
| Al Muntazahat | Jun 2022 | **−1.29 dB** | −2.61 dB | hit |
| Al Fadl | Jul 2022 | **−0.80 dB** | −2.30 dB | hit |
| Al Adl | Jul 2022 | **−0.69 dB** | −1.62 dB | hit |
| Al Wurud | May 2022 | **−0.56 dB** | −0.84 dB | hit |
| Bani Malik | May 2022 | −0.46 dB | −0.73 dB | miss |
| Umm Al Salam | Aug 2022 | −0.45 dB | −0.89 dB | miss |
| Al Hamra (control) | Jun 2022 | −0.23 dB | | flat |
| Al Rawdah (control) | Jun 2022 | +0.00 dB | | flat |
| Al Zahra (control) | Jun 2022 | +0.05 dB | | flat |
| Al Naeem (control) | Jun 2022 | +0.03 dB | | flat |

The two misses came very close (−0.46 and −0.45 dB), and both kept falling afterwards. The bare-soil index rose at all seven demolished districts across the same dates, by 0.003 to 0.026, so the optical record agrees.

![Monthly VV at each district, relative to its 2021 mean. Dashed line: scheduled demolition start. Shaded: the campaign, October 2021 to November 2022.](figures/vv_districts.png)

## Why this matters for Basira

[Piece C](../radar-construction-signal/) found radar ambiguous at construction sites. At Mukaab it jumped when digging started and then fell as the pit deepened, and at the Expo site it showed nothing. Demolition gives the clearest answer so far. When buildings come down at neighbourhood scale, radar drops on the scheduled month and stays down for years. It does this even though each box is a rough rectangle that also covers streets and neighbouring blocks.

So radar is a reliable witness to *loss of structures*, and a less predictable one for construction, which can raise or lower backscatter depending on the phase. That fits the two-witness design from the [fusion note](../sar-optical-fusion/): radar and optical each answer a different question.

## What was tested

- **Sites.** District boundaries come from OpenStreetMap administrative relations, and each box is the district's bounding rectangle. Demolition dates come from the Jeddah Mayoralty schedule as reported by Okaz / Saudi Gazette on 22 and 30 May 2022. Quwaizah and Kilo 14 North had no OSM geometry and were left out before any data was read.
- **Data.** Sentinel-1 RTC VV and Sentinel-2 L2A, monthly, January 2020 to November 2026. The extraction script locked the radar orbit (relative orbit 14) from the catalogue's scene list before reading any pixels, and used it for every site. Each site has 81 or 82 radar months.
- **H1.** At least 5 of 7 demolished districts step down by 0.5 dB or more. Result: 5 of 7. **Pass.**
- **H2.** At least 3 of 4 controls step by less than 0.5 dB either way at June 2022, the median start. Result: 4 of 4. **Pass.**

## Descriptive results

- **Ghulail.** Its date was not public, so it was tested only descriptively. Its largest 12-month drop falls at **February 2022, at −2.74 dB**. That fits Amnesty International's report of a demolition round in January 2022, and of residents told to leave in February. December 2021 to January 2022 has no radar scene, because Sentinel-1B failed on 23 December 2021.
- **No rebuilding yet.** In 2025–2026, every demolished district sits further below its pre-demolition level than it did in the first year after. Rubble removal and grading took the signal down further, and nothing has gone back up yet.
- **Satellite switches.** Orbit 14 over Jeddah was imaged by Sentinel-1B until December 2021, by Sentinel-1A from 2022, and by Sentinel-1C from 2025. The first switch falls inside the before window. The controls cross the same switch with steps between −0.23 and +0.05 dB, so the switch does not explain the drops.

## Limits

- Bounding boxes include ground outside each district, which dilutes the step. The two misses may be dilution: Umm Al Salam's box is about 9 km by 7 km and partly open land. A polygon mask would sharpen this. That is a method change for a future test, not a fix for this one.
- The dates are scheduled starts, not observed ones. A delay would blur the step, and would bias the test toward a miss.
- One city, one orbit, one kind of demolition, which here means dense low-rise informal housing. Towers or industrial sites may behave differently.
- No ground truth beyond the published schedule. As in the other Basira pieces, the claim is that the satellite signal drops where and when demolition was scheduled.

## Reproduce

`scripts/build_series.py` (run by `.github/workflows/piece-e-extract.yml`) pulls the series. `scripts/analyze.py` applies the locked tests and writes `data/results.json`. `scripts/figure.py` draws the figure. All data are in `data/`.

**Cite.** Zainaddin, A. (2026). *Piece E: Can radar see Jeddah's 2022 demolitions?* Basira research. https://a7zain.github.io/basira/research/jeddah-demolition-radar/
