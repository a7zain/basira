import numpy as np

from basira.core import amplitude_to_db, arr_to_intensity, lee_filter, repo_root


def test_repo_root_finds_pyproject(monkeypatch, tmp_path):
    monkeypatch.delenv("BASIRA_ROOT", raising=False)
    root = repo_root()
    assert (root / "pyproject.toml").is_file()
    monkeypatch.setenv("BASIRA_ROOT", str(tmp_path))
    assert repo_root() == tmp_path.resolve()


def test_amplitude_to_db():
    out = amplitude_to_db(np.array([1.0, 10.0, 100.0]))
    np.testing.assert_allclose(out, [0.0, 10.0, 20.0], atol=1e-6)


def test_amplitude_to_db_handles_zero():
    assert np.isfinite(amplitude_to_db(np.array([0.0]))).all()


def test_intensity_is_square():
    np.testing.assert_allclose(arr_to_intensity(np.array([2.0, 3.0])), [4.0, 9.0])


def test_lee_filter_keeps_flat_image_flat():
    img = np.full((21, 21), 5.0)
    np.testing.assert_allclose(lee_filter(img), 5.0, rtol=1e-5)


def test_lee_filter_reduces_speckle():
    rng = np.random.default_rng(0)
    img = 10.0 * rng.exponential(1.0, size=(64, 64))
    out = lee_filter(img)
    assert out.shape == img.shape
    assert out.std() < img.std()
