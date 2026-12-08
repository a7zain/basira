"""Compatibility shim for the pre-registered research scripts.

The research engines in research/dust-honesty and research/construction-substrate-by-site
import ``src.phase1_aois`` and are locked, so they are not edited. The module now
lives at ``basira.timelapse.aois``; this file re-exports it.
"""

from basira.timelapse.aois import *  # noqa: F401,F403
from basira.timelapse.aois import get_aoi, get_bbox, get_polygon, list_aois, list_primary_aois  # noqa: F401
