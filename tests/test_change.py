import numpy as np
import rasterio
from rasterio.transform import from_origin

from basira.ndvi.ndvi import compute_ndvi
from basira.sar.change import classify_change, log_ratio_change


def test_log_ratio_is_db_difference():
    before = np.array([[-10.0, -5.0]])
    after = np.array([[-7.0, -9.0]])
    np.testing.assert_allclose(log_ratio_change(before, after), [[3.0, -4.0]])


def test_classify_change_threshold():
    change = np.array([-4.0, -3.0, 0.0, 3.0, 3.5])
    np.testing.assert_array_equal(classify_change(change, 3.0), [-1, 0, 0, 0, 1])


def test_compute_ndvi(tmp_path):
    # 4-band stack: B02, B03, B04 (red), B08 (nir); one nodata pixel.
    red = np.array([[100, 200], [0, 50]], dtype=np.uint16)
    nir = np.array([[300, 200], [0, 450]], dtype=np.uint16)
    data = np.stack([red, red, red, nir])
    src = tmp_path / "in.tif"
    profile = dict(driver="GTiff", width=2, height=2, count=4, dtype="uint16",
                   crs="EPSG:32638", transform=from_origin(0, 20, 10, 10))
    with rasterio.open(src, "w", **profile) as dst:
        dst.write(data)

    mean = compute_ndvi(str(src), str(tmp_path / "out" / "ndvi.tif"))

    with rasterio.open(tmp_path / "out" / "ndvi.tif") as ds:
        ndvi = ds.read(1)
        assert ds.nodata == -9999.0
    np.testing.assert_allclose(ndvi[0], [0.5, 0.0], atol=1e-6)
    assert ndvi[1, 0] == -9999.0
    np.testing.assert_allclose(ndvi[1, 1], 0.8, atol=1e-6)
    np.testing.assert_allclose(mean, (0.5 + 0.0 + 0.8) / 3, atol=1e-6)
