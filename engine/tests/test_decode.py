import pytest

from birdcm import decode


def test_exiftool_refuses_injected_arguments():
    et = decode.ExifTool()
    et._ask = lambda args: pytest.fail("must not reach the exiftool protocol")   # noqa: E731
    for bad in ["/p/a.ARW\n-Artist=x\n-overwrite_original", "/p/a\r.ARW", "relative.ARW", "-tagsFromFile"]:
        with pytest.raises(ValueError):
            et.read(["/p/ok.ARW", bad])


def test_scan_listing_refuses_newline_names(tmp_path):
    (tmp_path / "ok.jpg").write_bytes(b"x")
    assert [p.name for p in decode.list_photos(tmp_path)] == ["ok.jpg"]
    (tmp_path / "a\n-Artist=x.jpg").write_bytes(b"x")
    with pytest.raises(ValueError, match="换行"):
        decode.list_photos(tmp_path)


def test_decode_makes_the_aesthetic_input_from_its_frame(tmp_path):
    """The worker's 224 input is the PIL work Tower.aesthetic did on the returned frame (both branches); none unasked."""
    import numpy as np
    from PIL import Image
    from birdcm.geometry import square
    rng = np.random.default_rng(0)
    p = tmp_path / "a.jpg"
    Image.fromarray(rng.integers(0, 255, (300, 500, 3), np.uint8)).save(p)
    st = p.stat()
    job = {"path": str(p), "size": st.st_size, "mtime_ns": st.st_mtime_ns}
    assert decode.decode(job)["aesthetic"] is None
    for flag in (1, 0):
        d = decode.decode({**job, "aesthetic": flag})
        im = Image.fromarray(d["frame"])
        want = im.resize((224, 224), Image.Resampling.BICUBIC) if flag == 1 else square(im)
        assert d["aesthetic"].shape == (224, 224, 3) and d["aesthetic"].dtype == np.uint8
        assert np.array_equal(d["aesthetic"], np.asarray(want))
    real = decode.aesthetic_input
    decode.aesthetic_input = lambda *a: 1 / 0                # a failing input step leaves the photo to the model thread
    try:
        d = decode.decode({**job, "aesthetic": 0})
        assert d["aesthetic"] is None and d["frame"].shape == (300, 500, 3)
    finally:
        decode.aesthetic_input = real
    a = rng.integers(0, 255, (224, 224, 3), np.uint8)       # Tower.aesthetic takes a 224 item as made: the PIL calls are no-ops
    assert np.array_equal(decode.aesthetic_input(a, True), a) and np.array_equal(decode.aesthetic_input(a, False), a)
