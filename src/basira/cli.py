"""Basira command-line entry point.

    basira list                      show every stage, grouped by pipeline
    basira <stage> [stage options]   run one stage
    basira run <pipeline>            run a whole pipeline in order (sar, ndvi)

Stages are the former ``src/*.py`` scripts. Paths are relative to the
repository root (the folder that holds ``data/`` and ``outputs/``); the CLI
changes into it before running. Set BASIRA_ROOT to point somewhere else.
"""

from __future__ import annotations

import argparse
import importlib
import os
import sys
from dataclasses import dataclass

from basira import __version__
from basira.core import repo_root


@dataclass(frozen=True)
class Stage:
    name: str
    target: str  # "module:function"
    pipeline: str
    help: str

    def load(self):
        mod_name, func_name = self.target.split(":")
        module = importlib.import_module(mod_name)
        return getattr(module, func_name)


# Order inside each pipeline is the order `basira run <pipeline>` uses.
STAGES: list[Stage] = [
    # ── SAR (Sentinel-1) ────────────────────────────────────────────────
    Stage("sar-preprocess", "basira.sar.preprocess:main", "sar",
          "Georeference, crop, speckle-filter and align two Sentinel-1 GRD scenes"),
    Stage("sar-detect", "basira.sar.change:cli", "sar",
          "Log-ratio change map and figures (--threshold dB)"),
    Stage("sar-classify", "basira.sar.classify:main", "sar",
          "K-means / GMM classes on the SAR feature stack"),
    Stage("sar-validate", "basira.sar.validate:main", "sar",
          "Largest change clusters as candidate validation sites"),
    Stage("sar-optical", "basira.sar.optical_crosscheck:main", "sar",
          "Sentinel-2 RGB change (2020/2023/2026) cross-checked with SAR"),
    # ── Phase 1 timelapses (Sentinel-2, per site) ───────────────────────
    Stage("tl-download", "basira.timelapse.download:main", "timelapse",
          "Monthly 6-band mosaics for one site (--aoi --start --end)"),
    Stage("tl-quicklook", "basira.timelapse.quicklook:main", "timelapse",
          "Preview PNG of the latest month with the site outline (--aoi)"),
    Stage("tl-render", "basira.timelapse.render:main", "timelapse",
          "Animated RGB timelapse (--aoi --format gif|mp4|both)"),
    Stage("tl-endpoints", "basira.timelapse.endpoints:main", "timelapse",
          "First/last month stills for the before/after sliders"),
    Stage("tl-masks", "basira.timelapse.masks:main", "timelapse",
          "Site polygon masks at timelapse resolution"),
    Stage("tl-backdrops", "basira.timelapse.backdrops:main", "timelapse",
          "Wide-context backdrop composites (--dry-run --overwrite)"),
    Stage("tl-blur", "basira.timelapse.blur_backdrops:main", "timelapse",
          "Blurred site backdrops for the homepage"),
    # ── Phase 4 NDVI analytics (Sentinel-2, Riyadh) ─────────────────────
    Stage("ndvi-catalog", "basira.ndvi.catalog:main", "ndvi",
          "Catalog dry-run of every Sentinel-2 L2A scene since 2020 (no PU cost)"),
    Stage("ndvi-download", "basira.ndvi.download:main", "ndvi",
          "Best scene per month, 4 bands, Riyadh AOI"),
    Stage("ndvi-quicklook", "basira.ndvi.quicklook:main", "ndvi",
          "Year x month thumbnail grid"),
    Stage("ndvi-mask", "basira.ndvi.valid_mask:main", "ndvi",
          "Per-pixel coverage count and 80% valid mask"),
    Stage("ndvi-compute", "basira.ndvi.ndvi:main", "ndvi",
          "NDVI rasters for every month"),
    Stage("ndvi-rois", "basira.ndvi.rois:main", "ndvi",
          "Analysis regions (GeoJSON + pixel windows)"),
    Stage("ndvi-timeseries", "basira.ndvi.timeseries:main", "ndvi",
          "Mean/median NDVI per region per month"),
    Stage("ndvi-green-map", "basira.ndvi.green_map:main", "ndvi",
          "Per-pixel vegetation persistence 2020 vs 2025"),
    Stage("ndvi-classify", "basira.ndvi.pixel_classify:main", "ndvi",
          "K-means on per-pixel NDVI trajectories"),
    Stage("ndvi-export-web", "basira.ndvi.export_web:main", "ndvi",
          "Web-ready PNG/JSON for the Leaflet dashboard"),
    Stage("ndvi-anomalies", "basira.ndvi.anomalies:main", "ndvi",
          "Climatology z-scores, flags |z| > 2"),
    Stage("ndvi-anomaly-check", "basira.ndvi.anomaly_check:main", "ndvi",
          "Quicklooks for months with |z| > 3"),
    Stage("ndvi-export-classes", "basira.ndvi.export_pixel_classes:main", "ndvi",
          "Pixel classes as a web PNG"),
    Stage("ndvi-export-coverage", "basira.ndvi.export_coverage:main", "ndvi",
          "Coverage confidence haze as a web PNG"),
    Stage("ndvi-hotspots", "basira.ndvi.hotspots:main", "ndvi",
          "Composite hotspot score per grid cell"),
    Stage("ndvi-cells", "basira.ndvi.cell_timeseries:main", "ndvi",
          "NDVI series and onset dates for hotspot cells (--all for every cell)"),
    # ── Analysis tools (any site, any rasters) ──────────────────────────
    Stage("series", "basira.stac:main", "tools",
          "Monthly NDVI/BSI/... series for a site from Earth Search, no account needed"),
    Stage("change", "basira.sar.ops:main", "tools",
          "SAR log-ratio change between two co-registered rasters"),
    Stage("fuse", "basira.fusion:main", "tools",
          "Fuse optical and SAR change, with a map of which sensor decided each pixel"),
    # ── Report ──────────────────────────────────────────────────────────
    Stage("report", "basira.report:main", "report",
          "One-page analytical report PDF"),
]

BY_NAME = {s.name: s for s in STAGES}
PIPELINES = ("sar", "ndvi")  # timelapse stages need --aoi, so they run one by one


def _run_stage(stage: Stage, argv: list[str]) -> None:
    func = stage.load()
    saved = sys.argv
    sys.argv = [f"basira {stage.name}", *argv]
    try:
        func()
    finally:
        sys.argv = saved


def _list() -> None:
    current = None
    for s in STAGES:
        if s.pipeline != current:
            current = s.pipeline
            print(f"\n{current}:")
        print(f"  {s.name:<22} {s.help}")
    print("\nWhole pipelines: " + ", ".join(f"basira run {p}" for p in PIPELINES))


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(
        prog="basira",
        description="Basira: Sentinel-1/Sentinel-2 change monitoring.",
        epilog="Run 'basira list' to see every stage.",
    )
    parser.add_argument("--version", action="version", version=f"basira {__version__}")
    parser.add_argument("command", nargs="?", help="a stage name, 'list' or 'run'")
    parser.add_argument("args", nargs=argparse.REMAINDER, help="options passed to the stage")
    ns = parser.parse_args(argv)

    if ns.command in (None, "list"):
        _list()
        return 0

    os.chdir(repo_root())

    if ns.command == "run":
        if len(ns.args) != 1 or ns.args[0] not in PIPELINES:
            parser.error(f"usage: basira run {{{','.join(PIPELINES)}}}")
        for stage in (s for s in STAGES if s.pipeline == ns.args[0]):
            print(f"\n=== basira {stage.name} ===", flush=True)
            _run_stage(stage, [])
        return 0

    stage = BY_NAME.get(ns.command)
    if stage is None:
        parser.error(f"unknown stage '{ns.command}'. Run 'basira list'.")
    _run_stage(stage, ns.args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
