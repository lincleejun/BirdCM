"""Engine.run without models: a decode worker that crashes on one file must fail only that file."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import crashy  # noqa: E402

from birdcm.pipeline import Engine  # noqa: E402


class NoExif:
    def read(self, paths):
        return {}

    def close(self):
        pass


def fake_engine():
    e = Engine.__new__(Engine)
    e.workers, e.det_batch, e.tower_batch, e.mode, e.device = 2, 4, 8, "embedded", "cpu"
    e.stats, e._pool, e.exif, e._own_exif = {}, None, NoExif(), False
    e.decode_fn = crashy.decode
    e.geo = None
    e.detector = lambda frames: [[(0.9, (0.1, 0.1, 0.5, 0.5))] for _ in frames]
    e.tower = FakeTower()
    e._sync = lambda: None
    return e


LOOK = {"top5": [{"sci": "A b", "en": "A", "zh": None, "p": 0.9}] * 5, "level": "species",
        "label": {"sci": "A b", "en": "A", "zh": None, "p": 0.9}, "beak": [10, 10], "eyes": [[20, 20], [30, 30]],
        "p_beak": 0.9, "p_eyes": [0.8, 0.1], "p_fly": 0.2, "clear": True}


class FakeTower:
    """Looks at crops; a crop whose first pixel value is in `oom` runs out of memory every time, alone or in a batch."""

    def __init__(self, oom=(), clear=True):
        self.oom, self.clear, self.calls = set(oom), clear, 0

    def __call__(self, crops):
        crops = [c[0] if isinstance(c, tuple) else c for c in crops]       # (crop, p_geo) as the engine passes them
        self.calls += 1
        if any(c.getpixel((0, 0))[0] in self.oom for c in crops):
            raise RuntimeError("MPS backend out of memory")
        return [{**LOOK, "clear": self.clear} for _ in crops]

    def aesthetic(self, frames):
        return [0.5 for _ in frames]


def items(names):
    return [{"id": i, "path": f"/x/{n}", "size": 1, "mtime_ns": 1} for i, n in enumerate(names)]


def test_crash_isolates_bad_file_and_engine_survives(tmp_path, monkeypatch):
    monkeypatch.setenv("BIRDCM_CACHE_DIR", str(tmp_path))
    e = fake_engine()
    try:
        names = [f"ok{i}" for i in range(6)] + ["bad"] + [f"ok{i}" for i in range(6, 12)]
        out = {it["path"]: (res, err) for it, res, err in e.run(items(names))}
        assert len(out) == 13
        assert out["/x/bad"][0] is None and "崩溃" in out["/x/bad"][1]
        assert all(res and not err for p, (res, err) in out.items() if p != "/x/bad")
        again = list(e.run(items(["ok20", "ok21"])))                     # same Engine, rebuilt pool
        assert [err for _, _, err in again] == [None, None]
    finally:
        e.close()


def test_stop_drops_unstarted_work(tmp_path, monkeypatch):
    monkeypatch.setenv("BIRDCM_CACHE_DIR", str(tmp_path))
    e = fake_engine()
    try:
        got, t = [], time.monotonic()
        for it, res, err in e.run(items([f"ok{i}" for i in range(40)]), should_stop=lambda: len(got) >= 4):
            got.append(it["id"])
        assert 4 <= len(got) < 40 and time.monotonic() - t < 30
    finally:
        e.close()


def test_one_persistent_oom_fails_only_its_photo(tmp_path, monkeypatch):
    """Box widths differ per photo, so the crops differ; the one whose crop always runs out of memory fails alone."""
    import numpy as np

    from birdcm.pipeline import per_item
    e = fake_engine()
    e._sync = lambda: None
    widths = [0.1, 0.2, 0.3, 0.4]
    e.detector = lambda frames: [[(0.9, (0.0, 0.0, widths[int(f[0, 0, 0])], 0.5))] for f in frames]
    batch = []
    for k in range(4):
        f = np.full((600, 900, 3), k, np.uint8)
        batch.append(({"id": k, "path": f"/x/{k}", "size": 1, "mtime_ns": 1},
                      {"frame": f, "gray": None, "width": 900, "height": 600, "orientation": 1, "source": "fake"}))
    e.tower = FakeTower(oom={2})                                                 # photo 2's crop always runs out
    futs = {}
    for it, _ in batch:
        from concurrent.futures import Future
        futs[it["path"]] = Future()
        futs[it["path"]].set_result({})
    out = list(e._gpu(batch, futs, None))
    assert [err is None for _, _, err in out] == [True, True, False, True]
    assert "out of memory" in out[2][2]
    assert per_item(lambda xs: [x * 2 for x in xs], [1, 2, 3]) == [2, 4, 6]
    r = per_item(lambda xs: (_ for _ in ()).throw(RuntimeError("out of memory")) if 2 in xs else [x for x in xs], [1, 2, 3])
    assert r[0] == 1 and isinstance(r[1], RuntimeError) and r[2] == 3


def test_detector_oom_isolated_too(tmp_path):
    import numpy as np
    from concurrent.futures import Future
    e = fake_engine()

    def det(frames):
        if any(f[0, 0, 0] == 9 for f in frames):
            raise RuntimeError("CUDA out of memory")
        return [[(0.9, (0.1, 0.1, 0.5, 0.5))] for _ in frames]
    e.detector = det
    batch, futs = [], {}
    for k in (1, 9, 3):
        f = np.zeros((60, 90, 3), np.uint8)
        f[0, 0, 0] = k
        batch.append(({"id": k, "path": f"/x/{k}", "size": 1, "mtime_ns": 1},
                      {"frame": f, "gray": None, "width": 900, "height": 600, "orientation": 1, "source": "fake"}))
        futs[f"/x/{k}"] = Future()
        futs[f"/x/{k}"].set_result({})
    out = list(e._gpu(batch, futs, None))
    assert [err is None for _, _, err in out] == [True, False, True]
    assert out[0][1]["aesthetic"] == 0.5 and out[0][1]["subject"] == 0


def test_clear_gate_rejects_and_forced_box_bypasses(tmp_path):
    import numpy as np
    from concurrent.futures import Future
    e = fake_engine()
    e.tower = FakeTower(clear=False)
    f = np.zeros((60, 90, 3), np.uint8)
    d = {"frame": f, "gray": None, "width": 900, "height": 600, "orientation": 1, "source": "fake"}
    fut = Future()
    fut.set_result({})
    _, r, _ = next(e._gpu([({"id": 1, "path": "/x/1", "size": 1, "mtime_ns": 1}, d)], {"/x/1": fut}, None))
    assert r["rejected"] and r["reject_reason"] == "没有清楚的鸟" and r["eye"] is None and r["boxes"][0]["eye"] is None
    assert r["species"] is not None and r["species"] == r["boxes"][0]["species"]       # still names the bird
    fut2 = Future()
    fut2.set_result({})
    _, r, _ = next(e._gpu([({"id": 1, "path": "/x/1", "size": 1, "mtime_ns": 1, "boxes": [[0, 0, 1, 1]]}, d)], {"/x/1": fut2}, None))
    assert not r["rejected"] and r["subject"] == 0 and r["boxes"][0]["score"] == 1.0


def test_malformed_aesthetic_head_makes_no_input_and_does_not_fail_the_scan(tmp_path, monkeypatch):
    """A head file without a usable `frame`: the decode job asks for no input (None) and the scan runs; the aesthetic
    step alone fails later, in Tower.aesthetic under per_item, as before E009."""
    import numpy as np
    monkeypatch.setenv("BIRDCM_CACHE_DIR", str(tmp_path))
    e = fake_engine()
    try:
        for aes, want in (({"weight": np.zeros(3)}, None), ({"frame": "x"}, None), (None, None), ({"frame": np.array(1)}, 1)):
            e.tower.aes = aes
            assert e._aes_frame() == want
        e.tower.aes = {"weight": np.zeros(3)}
        out = list(e.run(items(["ok0", "ok1"])))
        assert [err for _, _, err in out] == [None, None]
    finally:
        e.close()


def test_aesthetic_takes_only_rgb_uint8_224_as_made():
    """Tower.aesthetic uses a 224 x 224 x 3 uint8 item as the input; any other array (float, uint16, one channel) goes
    through aesthetic_input (where PIL refuses it, as before E009)."""
    import numpy as np
    import pytest
    import torch
    from birdcm import tower as tower_mod
    tw = tower_mod.Tower.__new__(tower_mod.Tower)
    tw.aes, tw.device, tw.dtype = {"frame": torch.tensor(0)}, "cpu", torch.float32
    tw.mean = tw.std = torch.ones(1, 3, 1, 1)

    class Model:
        def forward_intermediates(self, *a, **k):
            raise LookupError("model reached")
    tw.model = Model()
    with pytest.raises(LookupError):                     # made input: straight to the model
        tw.aesthetic([np.full((224, 224, 3), 128, np.uint8)])
    for bad in (np.full((224, 224, 3), 128, np.float32), np.full((224, 224, 3), 128, np.uint16), np.full((224, 224, 1), 128, np.uint8)):
        with pytest.raises(TypeError):                   # Image.fromarray refuses it, as the old code did
            tw.aesthetic([bad])


def test_a_hint_runs_the_detector_on_a_crop_and_maps_its_box_back():
    import numpy as np
    from concurrent.futures import Future
    e = fake_engine()
    seen = []
    e.detector = lambda frames: seen.extend(f.shape for f in frames) or [[(0.6, (0.25, 0.25, 0.75, 0.75))] for _ in frames]
    d = {"frame": np.zeros((1365, 2048, 3), np.uint8), "gray": None, "width": 2048, "height": 1365, "orientation": 1, "source": "fake"}
    fut = Future()
    fut.set_result({})
    hint = [0.5, 0.4, 0.53, 0.46]                                         # long side 82 px -> a 491 px square
    _, r, _ = next(e._gpu([({"id": 1, "path": "/x/1", "size": 1, "mtime_ns": 1, "hint": hint}, d)], {"/x/1": fut}, None))
    assert seen == [(491, 491, 3)]
    x0, y0, x1, y1 = r["boxes"][0]["box"]                                  # the crop's middle half, in whole-frame terms
    assert abs((x0 + x1) / 2 - 0.515) < 0.002 and abs((y0 + y1) / 2 - 0.43) < 0.002 and abs((x1 - x0) * 2048 - 245.5) < 1
    assert r["rescue"] == {"hint": hint, "found": True} and not r["rejected"]
