# Basira — Working Context for Claude

## Purpose

Working context for all Claude sessions on Basira. Lives in repo root, not shipped to readers. Read at session start, update at session end.

## Current State (as of 2026-12-10)

**Project:** Basira (بصيرة) — Saudi satellite change monitoring. Portfolio-with-research-engine: cinematic homepage (Qiddiya hero, KSP, Diriyah Gate) linking to research deep-dives under one umbrella question. Live at https://a7zain.github.io/basira/ (legacy branch build from `main` root, plus `static.yml`). Repo `a7zain/basira` (old name `sar-change-detection` redirects). Basira is also the change-detection engine of Tayf (طيف), Ahmed's Earth-observation initiative.

**Author rule:** every output names Ahmed Zainaddin as author.

**Piece B (dust-honesty):** SHIPPED (`research/dust-honesty/`, V1 at `8c83854`). NDVI bias from Sen2Cor aerosol underestimation is sub-operational at Riyadh (−0.002 NDVI per IQR AOD, 95% CI lower bound −0.003).

**Piece A (construction-substrate-by-site):** SHIPPED 2026-12-08 as a methods memo (`research/construction-substrate-by-site/memo.md`, rendered to `index.html` with pandoc; linked from the homepage). Engine closed 2026-05-10. Qiddiya substrate_primary: β_bsi = +0.6892, 95% CI [+0.34, +1.04], β × IQR = +0.0074 (dual criterion passes). KSP halted (n=12 < 20). Diriyah inconclusive, opposite sign (β_bsi = −0.3767, CI [−0.91, +0.15]). Eight halts (SA2 ×3, SA3 ×1, SA4 ×3, SA5 ×1); SA6 closed by SA3's heterogeneity arm. Separate KSP/Diriyah site pieces are optional; the memo carries their results.

**Package:** `src/basira/` (src layout) with the `basira` command.
- Pipeline stages (former `src/*.py`, moved with `git mv`): `sar/`, `timelapse/`, `ndvi/`, `report.py`, `core.py`. `basira list`, `basira run sar|ndvi`, `basira <stage>`. Paths resolve through `basira.core.repo_root()` (BASIRA_ROOT overrides).
- Tools that need no account: `basira series` (Earth Search S2 monthly index series), `basira change` (SAR log-ratio on any two rasters), `basira fuse` (radar–optical fusion with a per-pixel source map).
- Library modules: `indices`, `sar/ops`, `series` (climatology, anomalies, persistence, Theil–Sen), `scoring` (hotspot composite), `fusion`, `stac`, `rasterio_io`, `detectors` (Tayf: flare hotspots, site persistence, shore-vegetation mask, sea mask).
- `src/phase1_aois.py` is a shim re-exporting `basira.timelapse.aois`, because the locked research scripts import `src.phase1_aois`. Do not edit the research scripts to fix imports.
- Install `pip install -e ".[stac,report,dev]"`. Tests in `tests/` (92, synthetic, no network). CI `.github/workflows/tests.yml` (ruff correctness rules + pytest on 3.11/3.12 + `basira list`).
- Superseded v1 scripts live in `archive/src-v1/`.

**SAR-optical fusion (exploratory, 2026-12-08):** `research/sar-optical-fusion/` (README + `index.html`) builds monthly S2 (clear share, NDVI, BSI) and S1 RTC VV (orbit 72) series for the three sites, Jan 2020 to Nov 2026, 83 months each. Findings: cloud gaps are rare (248 of 249 site-months usable by SCL); radar cannot replace BSI month by month (held-out MAE 0.0075–0.0089 vs BSI SD 0.0098–0.0117; R² 0.27 Qiddiya, ~0 elsewhere); Qiddiya VV rises +0.31 dB/yr (13× Diriyah), an independent construction signal, r(VV, BSI) = −0.47. Fusion = two witnesses with a per-pixel agreement map, not gap-filling. KSP VV has unexplained high values in early 2020. Not pre-registered; next step is a pre-registered fusion study.

**Piece C (radar-construction-signal):** SHIPPED 2026-12-09 (`research/radar-construction-signal/`, memo + `index.html`, pre-reg locked `7287aa8`). Sentinel-1 VV orbit 72 at Mukaab, Expo 2030 site, Al Malaz and desert controls, 83 months each, pulled by `.github/workflows/piece-c-extract.yml` (Claude sandbox cannot reach STAC). Primary result NULL: Mukaab step +3.18 dB at Oct 2023 (passes) but trend −0.37 dB/yr as the pit deepens; Expo step −0.13 dB (7 months after); controls −0.064 and −0.054 dB/yr (outside ±0.05). Exploratory: excavation vs build-up give opposite radar trends; small common downward drift. Follow-up needs its own pre-registration; retest Expo after Apr 2027.

**Piece D (radar-drift-quiet-sites):** SHIPPED 2026-12-10 (pre-reg `a6b6a5f`). 16 desert boxes on 45/75 km rings around Riyadh, orbit 72. NULL: no common drift (median −0.020 dB/yr, CI [−0.035, +0.036]); quiet-site trend spread −0.077 to +0.174 dB/yr, so piece C's ±0.05 band was too tight. Year swings (2021 +0.48, 2023 −0.36 dB) dominate.

**Piece E (jeddah-demolition-radar):** SHIPPED 2026-12-10 (pre-reg `c63c409`). 7 Jeddah districts razed May–Aug 2022 (dates: Saudi Gazette 30 May 2022), 4 controls, orbit 14, OSM district bounding boxes. PASS: 5/7 step ≤ −0.5 dB (Rawabi −1.77, Muntazahat −1.29), controls 4/4 flat. Ghulail largest drop Feb 2022 (−2.74 dB). Orbit 14 switches S1B→S1A (Jan 2022)→S1C (2025); controls flat across it. Next: polygon masks instead of bounding boxes (needs own pre-reg).

**Piece F (jeddah-demolition-map):** SHIPPED 2026-12-10 (pre-reg `998a52f`). Blind detector on 4,085 Jeddah 500 m cells (orbit 14, `data/vv_grid.npz` from `piece-f-extract.yml`). NULL: campaign-window flags 11.2% razed vs 0.6% established (ratio passes, share < 0.25 fails); H2 4/7. Largest drop often in 2023 (any-time flags 31% razed). Exploratory: big flagged cluster in Hindawiyah/Sabil/Kandarah/Nazlah not in reference set; 2025 flag peak unexplained. Next: two-year total-fall detector (own pre-reg).

**Repo hygiene (2026-12-08):** README rewritten; homepage placeholders replaced with real prose and links; `deploy.yml` removed (it deployed only `webapp/`); timelapse GIFs removed from the tree (still in git history before `a6b775e`, regenerable with `basira tl-render`; Claude sessions cannot create GitHub Releases); MIT LICENSE (research text and data CC BY 4.0); CITATION.cff.

**Multi-city expansion** parked on `wip/phase5-multicity`.

## Piece A Umbrella Question (Locked)

Does substrate-aware L30+S30 fusion reduce false-positive change detections at active-construction Vision 2030 sites relative to S30-alone?

Audience: TPM-track Saudi space-sector hire. Primary deliverable: technical methods memo (3–5 pages, SARsatX read). Three site-level research pieces (Qiddiya hero, KSP, Diriyah) as supporting assets. Time budget: 6–10 weeks SA1–SA6 + 4 weeks prose. Hard cap, halt and re-scope if blown.

Scope conditional pre-registered: piece A has no external ground-truth label set. SA5 uses piece B V4-fire + high-BSI as contamination labels. Answer is conditional on that framing — claim "pipeline flags differently," not "this is real change."

## Key Decisions (Locked, Not to Be Relitigated)

- Cinematic over dashboard; single-page scroll; Qiddiya hero
- AI-generated imagery prohibited (every pixel real satellite data)
- No toggles on main scroll; methodology chapter multi-mode figure carries that weight
- Phase 4 analytics hidden not deleted
- B8A locked for S30 NIR in BSI (cross-sensor matching)
- Stop-rule philosophy carries from piece B: halts ride into prose as findings, not appendix
- Fallback sub-questions (SA4C, SA5B) pre-scoped but require own pre-registration before execution
- Out of scope for piece A: SQ8B (KAUST coastal), SAR-optical fusion, substrate composition by mineralogy, multi-city

## How I Work (Session Protocol)

**Division of labor:** This chat = strategy, scoping, pushback, exact Claude Code prompts. Claude Code = all execution.

**Claude Code prompt rules (mandatory):**
1. Open with: *"Work directly on the main working tree. Do NOT create a git worktree under `.claude/worktrees/`. If you think you need one, stop and ask."*
2. No "show me each diff" gates. Autonomous end-to-end. Stop only for destructive/irreversible cases.
3. Verify with `git status` + `git log --oneline -10` at end. Single review point.

**Pacing:** Default is continue. Keep prompts compact, less back-and-forth. Flag genuine concerns (time cap, scope risk, real fork) but do not pause-and-check at natural junctures.

**End-of-session ritual:** Full file replacements for `CLAUDE.md` + dated `docs/sessions/YYYY-MM-DD.md`. Ahmed overwrites local, commits, pushes, clicks "Sync now" in Project.

**Push state note:** Since 2026-12-08 the Claude GitHub App is installed on `a7zain/basira`, so Claude sessions push to `main` directly. Releases and repo settings cannot be changed from a Claude session. Two Claude sessions worked on `main` the same evening: always `git fetch` before starting and rebase, never force-push.

## Worktree Hygiene Warning

Claude Code has historically created silent worktrees and reported success while editing off-main. Guardrail in every prompt. Post-commit verification: `git status`, `git log --oneline -10`, `find . -name <file> -not -path '*/.git/*'` before trusting any "committed" report.

## Tools & Resources

**Satellite data:**
- Sentinel Hub (Copernicus Dataspace): `ahmadxgpx@gmail.com`, OAuth in `.env`
- Google Earth Engine: project `basira-494617` (HLS S30/L30, MERRA-2, CAMS, TROPOMI)

**Processing:**
- Python, rasterio, `sarsat` conda environment (`/opt/anaconda3/envs/sarsat/bin/python`); `pip install -e ".[stac,report,dev]"`
- Piece B engine: `research/dust-honesty/scripts/` (61 .py files, full pre-reg + findings chain)
- Piece A engine: `research/construction-substrate-by-site/` (closed; memo shipped)
- Fusion note: `research/sar-optical-fusion/` (exploratory)

**Site & deployment:**
- Static HTML/CSS/JS, Leaflet.js, Chart.js 4.4.1
- Live at `a7zain.github.io/basira` (GitHub Pages auto-deploy from main)

**Key repo files:**
- `CLAUDE.md` (this file)
- `basira_master_plan.md`
- `site_spec.md`
- `research/dust-honesty/piece_b.md` (V1 shipped)
- `research/construction-substrate-by-site/docs/pre_registration.md` (locked)
- `docs/sessions/YYYY-MM-DD.md`
- `.private/context.md` (gitignored)

## Recent Commit Trail

- 2026-12-10: pieces D (null, no common radar drift) and E (pass, radar sees Jeddah demolitions) pre-registered, extracted and shipped (see `docs/sessions/2026-12-10.md`)
- 2026-12-09: piece C pre-registered, extracted, analysed, memo shipped (null result) (see `docs/sessions/2026-12-09.md`)
- 2026-12-08: piece A memo, analysis tools, fusion note, licence, README (see `docs/sessions/2026-12-08.md`)
- `633673c` package the pipeline as `basira` with one CLI, tests and CI
- `6f46744` site and README: placeholders replaced, links fixed
- `023cd3a` piece A: prose skeleton revised post-engine-close
- `26c7cdd` piece A SA1: compute script committed, EE quota throttle parked execution
- `afcf80c` piece A: pre-registration locked (SA1–SA6)
- `8c83854` piece B: structural-review pass (6 edits, V1 ships)
- `e49df27` piece B: cosmetic docstring/comment sweep
- `560f8c3` piece B: V1 prose ships (post-structural-review) [superseded by 8c83854]
- `66af2f1` piece B: V1 prose draft (post-polish)