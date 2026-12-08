import numpy as np

from basira import detectors


def test_flare_hotspot_found_and_roof_rejected():
    b8a = np.full((30, 30), 0.3, np.float32)
    b11 = np.full((30, 30), 0.35, np.float32)
    b12 = np.full((30, 30), 0.3, np.float32)
    b12[10, 10], b11[10, 10], b8a[10, 10] = 1.4, 0.9, 0.4  # flame: very bright SWIR, modest NIR
    b12[20, 20], b11[20, 20], b8a[20, 20] = 1.2, 0.9, 0.9  # bright roof: bright in NIR too
    hot = detectors.flare_hotspots(b8a, b11, b12)
    assert hot[10, 10] and not hot[20, 20] and hot.sum() == 1


def test_site_persistence():
    hot = np.zeros((4, 20, 20), bool)
    hot[:, 5, 5] = [True, True, True, False]  # lit 3 of 4
    hot[0, 15, 15] = True  # lit once
    labels, sites = detectors.site_persistence(hot)
    assert labels.max() == 2
    by_pixels = {(round(s["row"]), round(s["col"])): s for s in sites}
    assert by_pixels[(5, 5)]["share"] == 0.75 and by_pixels[(5, 5)]["persistent"]
    assert not by_pixels[(15, 15)]["persistent"]


def _coast(h=120, w=120):
    sea = np.zeros((h, w), bool)
    sea[:, 80:] = True
    return sea


def test_shore_vegetation_keeps_mangrove_drops_inland_and_tidal_algae():
    sea = _coast()
    scenes = np.zeros((5, 120, 120), np.float32)
    scenes[:, 40:60, 70:80] = 0.5  # mangrove fringe touching the sea, green every scene
    scenes[:, 40:60, 5:15] = 0.6  # palm grove 650 m inland: within 1 km but not touching shore
    scenes[:2, 90:110, 70:80] = 0.5  # algae green in 2 of 5 scenes only
    med = np.median(scenes, axis=0)
    mask = detectors.shore_vegetation(med, scenes, sea)
    assert mask[50, 75] and not mask[50, 10] and not mask[100, 75]


def test_sea_mask_ignores_small_ponds():
    wf = np.zeros((300, 300), np.float32)
    wf[:, 200:] = 1.0  # sea, 30 000 px
    wf[10:20, 10:20] = 1.0  # pond, 100 px
    sea = detectors.sea_mask(wf)
    assert sea[5, 250] and not sea[15, 15]
