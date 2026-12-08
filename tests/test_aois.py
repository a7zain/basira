from basira.timelapse import aois


def test_three_primary_sites():
    assert set(aois.list_primary_aois()) == {"qiddiya_core", "king_salman_park", "diriyah_gate"}


def test_bboxes_are_around_riyadh():
    for key in aois.list_primary_aois():
        lon_min, lat_min, lon_max, lat_max = aois.get_bbox(key)
        assert 45.5 < lon_min < lon_max < 47.5
        assert 24.0 < lat_min < lat_max < 25.5
