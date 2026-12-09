*Ahmed Zainaddin · Basira research · pre-registered test · locked and written up 10 December 2026*

## Summary

[Piece E](../jeddah-demolition-radar/) showed that Sentinel-1 radar drops when Jeddah districts are razed, *as long as you already know where and when to look*. This piece removes that help. It cuts Jeddah into 4,085 land cells of 500 m. In each cell, a fixed rule looks for the largest 12-month drop in radar backscatter (VV) between mid-2020 and mid-2026, and flags the cell if the drop is 1.5 dB or more. The detector is given no dates and no places. Its output was then compared with OpenStreetMap boundaries of eight districts razed in 2021–2022 and six established districts. All of these rules were [pre-registered](docs/pre_registration.md) before the grid was read.

**The primary result is null, and the map is the finding.**

- **Where (H1).** 11.2% of cells in razed districts were flagged with a drop during the campaign (October 2021 to December 2022). In established districts the figure was 0.6%, which is 19 times lower. The locked test needed both at least 25% and at least 5 times lower. The ratio passed and the share did not.
- **When (H2).** In 4 of the 7 districts with a published schedule, the median drop month came within 3 months of the scheduled start. The test needed 5.

The share fails for a clear reason. **In razed districts, the largest radar drop often comes in 2023, not 2022.** 31% of razed-district cells were flagged at some point, against under 2% of established cells. But for most of them, the biggest 12-month fall lands after the campaign window. Radar keeps falling as rubble is cleared and the ground is graded, which piece E also showed at district level. Counting "any time" instead of "during the campaign" would pass. That reading came after the data, so it does not change the result.

![Jeddah cells flagged by the blind detector, coloured by the year of their largest radar drop. White outlines: razed districts. Green: established districts. Dashed grey: districts reported razed only in part. Grey background: median VV, where brighter means more built up.](figures/demolition_map.png)

## What the map shows (exploratory)

- **A large cluster I did not label.** In central-south Jeddah (about 39.17–39.25 E, 21.45–21.50 N), 101 of 176 land cells are flagged, and 56 of them drop in 2022. Using OpenStreetMap boundaries, this area covers Al Hindawiyah, Ath Thaalibah, Al Quraiyat, As Sabil, Al Kandarah and An Nazlah. They were not in my reference set because I had no published schedule for them. The radar says they were cleared in 2022 and 2023. That needs checking against news and imagery before it is stated as fact.
- **Established districts stay quiet.** Across Al Rawdah, Al Zahra and Al Salamah, no cell is flagged at any time. Al Hamra, Al Naeem and Al Basateen have one flagged cell each.
- **Districts reported only in part.** Every one of Al Jamiah's 19 cells is flagged, but mostly with drops in 2023. Al Rabwah has 9 cells flagged, around August 2022, and Al Aziziyah has 6, around July 2022. Al Rehab has 1.
- **Later change.** Flags outside all labelled districts peak in 2022 (130 cells) and again in 2025 (108 cells). The 2025 flags sit mostly on the northern and eastern edges and along the coast. I have not checked what they are. Candidates include later redevelopment (for example, Al Ruwais, where evacuation notices were later served on old buildings), new construction on open ground, and noise.

## Why the null still helps

The detector is very specific: established districts almost never trigger it. Its sensitivity, measured inside a fixed window, is low because demolition plays out over more than a year. A better design would score the total fall over two years, or flag a cell when its post-period level stays below its 2020–2021 level. Either would need its own pre-registration, and this result gives a fair threshold to start from.

For Basira, this means a city-scale radar demolition map is possible from free data, with very few false alarms in stable areas. It should report *when clearance finished* as well as when it started.

## Method

- **Grid.** 39.10–39.40 E, 21.40–21.72 N, in 500 m cells in UTM zone 37N, 71 × 63 cells. Cells with median VV below −15 dB (sea and very smooth ground) are excluded, which leaves 4,085 cells.
- **Radar.** Sentinel-1 RTC VV, relative orbit 14 (Planetary Computer). For each month, the acquisition nearest the 15th is averaged onto the grid in linear power. That gives 82 months from January 2020 to November 2026. January 2022 has no scene because Sentinel-1B failed.
- **Detector.** In each cell, the step is the mean of the 12 months after a candidate month minus the mean of the 12 months before. The candidate month itself is excluded, and each side needs at least 6 months. Candidates run from 2020-07 to 2026-05. A cell is flagged if its most negative step is −1.5 dB or lower.
- **Sensitivity.** At −1.0 dB, the shares are 14.1% in razed and 2.5% in established districts. At −2.0 dB they are 9.7% and 0.6%. Neither threshold passes H1.

## Limits

- District boundaries are OpenStreetMap administrative lines, not the actual demolition footprints. A razed district can include streets, schools and blocks that were left standing, so its share can never reach 100%.
- The only reference for dates is a published schedule, and actual clearance may have run later. The H2 misses are all late: Bani Malik October against May, Al Rawabi October against June, and Al Fadl November against July.
- One orbit and one city. The cell size and threshold were fixed in advance and not tuned.

## Reproduce

`scripts/build_grid.py` (run by `.github/workflows/piece-f-extract.yml`) builds `data/vv_grid.npz`. `scripts/analyze.py` runs the locked detector and writes `data/results.json` and `data/flags.csv`, which lists every flagged cell with its coordinates and drop month. `scripts/figure.py` draws the map. District polygons are in `data/districts.geojson` (© OpenStreetMap contributors, ODbL).

**Cite.** Zainaddin, A. (2026). *Piece F: Can a blind radar detector map Jeddah's demolitions?* Basira research. https://a7zain.github.io/basira/research/jeddah-demolition-map/
