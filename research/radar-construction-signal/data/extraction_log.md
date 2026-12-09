# Piece C extraction log

Extraction run 2026-12-09 with `scripts/build_series.py` (fusion-note method, locked boxes), on
GitHub Actions (workflow "Piece C extraction", run 48411873321). An independent run on Ahmed's Mac
produced the same four files row for row.

Window 2020-01 to 2026-11 (83 months). Radar: Sentinel-1 RTC, relative orbit 72 at every site.

| Site | Months | With radar | With usable optical |
|---|---|---|---|
| mukaab | 83 | 82 | 82 |
| expo_2030 | 83 | 82 | 83 |
| built_control | 83 | 82 | 83 |
| desert_control | 83 | 82 | 83 |

- Missing radar: 2024-01 at every site (no orbit-72 scene in the catalogue that month; the
  fusion-note sites have the same gap).
- Missing optical: mukaab 2026-04 (every pixel flagged unusable by the scene classification).
- No halts fire (all sites have at least 60 radar months).
