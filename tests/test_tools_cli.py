import json

import numpy as np

from basira import cli


def _raster(path, arr):
    import rasterio
    from rasterio.transform import from_origin

    with rasterio.open(path, "w", driver="GTiff", height=arr.shape[0], width=arr.shape[1], count=1,
                       dtype="float32", crs="EPSG:32638", transform=from_origin(600000, 2730000, 10, 10)) as d:
        d.write(arr.astype("float32"), 1)


def test_change_and_fuse_stages(tmp_path, capsys):
    b = np.full((10, 10), -12.0)
    a = b.copy()
    a[:5] += 6
    _raster(tmp_path / "b.tif", b)
    _raster(tmp_path / "a.tif", a)
    assert cli.main(["change", str(tmp_path / "b.tif"), str(tmp_path / "a.tif"), "--out", str(tmp_path / "c.tif")]) == 0
    assert json.loads(capsys.readouterr().out)["gain_share"] == 0.5

    ob = np.full((10, 10), 0.1)
    oa = ob.copy()
    oa[:5] = 0.4
    oa[9, 9] = np.nan  # a dusty pixel the radar fills
    _raster(tmp_path / "ob.tif", ob)
    _raster(tmp_path / "oa.tif", oa)
    assert cli.main(["fuse", "--optical-before", str(tmp_path / "ob.tif"), "--optical-after", str(tmp_path / "oa.tif"),
                     "--sar-before", str(tmp_path / "b.tif"), "--sar-after", str(tmp_path / "a.tif"),
                     "--out", str(tmp_path / "f.tif")]) == 0
    res = json.loads(capsys.readouterr().out)
    assert res["agreement"] == 1.0 and res["gap_filled"] == 0.01


def test_tools_listed(capsys):
    cli.main(["list"])
    out = capsys.readouterr().out
    for name in ("series", "change", "fuse"):
        assert name in out


def test_research_shim_imports():
    import importlib
    import sys

    from basira.core import repo_root

    sys.path.insert(0, str(repo_root()))
    mod = importlib.import_module("src.phase1_aois")
    assert len(mod.get_bbox("qiddiya_core")) == 4
