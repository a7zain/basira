"""Basira (بصيرة): Sentinel-1 / Sentinel-2 change monitoring for Saudi sites.

Subpackages
-----------
basira.sar        Sentinel-1 SAR preprocessing, log-ratio change, K-means classes
basira.timelapse  Phase 1: per-site Sentinel-2 monthly downloads and timelapses
basira.ndvi       Phase 4: Riyadh NDVI time series, anomalies, hotspots, web export
basira.report     One-page analytical report PDF

Run ``basira --help`` for the command-line entry point.
"""

__version__ = "0.2.0"
