import hashlib
import os

from birdcm import models


def test_startup_does_not_hash_model_files_when_unchanged(tmp_path, monkeypatch):
    """sha256 once per file version, remembered on disk: a second start (or the status right after a download) reads
    the memo; a changed file is hashed again."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "a.bin").write_bytes(b"weights a")
    man = tmp_path / "models.toml"
    man.write_text("".join(f'[[file]]\nname = "{n}"\nrole = "{n}"\nurl = "file://{src}/{n}"\nsha256 = "{hashlib.sha256(d).hexdigest()}"\n'
                           f'bytes = {len(d)}\n' for n, d in (("a.bin", b"weights a"), ("b.bin", b"weights b"))))
    (src / "b.bin").write_bytes(b"weights b")              # served from here, downloaded into the cache
    monkeypatch.setattr(models, "MANIFEST", man)
    monkeypatch.setenv("BIRDCM_CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.setenv("BIRDCM_MODEL_DIR", str(tmp_path / "local"))
    (tmp_path / "local").mkdir()
    os.replace(src / "a.bin", tmp_path / "local" / "a.bin")
    (src / "a.bin").write_bytes(b"weights a")
    hashed = []
    real = models._sha256
    monkeypatch.setattr(models, "_sha256", lambda p: hashed.append(p.name) or real(p))
    assert models.fetch(log=lambda *_: None) == 0           # a.bin found (hashed once), b.bin downloaded (hashed as written)
    assert hashed == ["a.bin"]
    for _ in range(3):                                      # three starts: status, the fingerprint's digest, the engine's paths
        assert models.status()["ready"]
        models.digest()
        models.paths()
    assert hashed == ["a.bin"]
    os.utime(tmp_path / "local" / "a.bin", ns=(1, 1))      # same bytes, new mtime: a new version, checked once more
    models.status()
    models.status()
    assert hashed == ["a.bin", "a.bin"]


def test_fetch_checks_sha256(tmp_path, monkeypatch):
    src = tmp_path / "src"
    src.mkdir()
    (src / "good.bin").write_bytes(b"good weights")
    (src / "evil.bin").write_bytes(b"tampered!!!!")          # same length, wrong bytes
    sha = hashlib.sha256(b"good weights").hexdigest()
    man = tmp_path / "models.toml"
    man.write_text(f'''
[[file]]
name = "good.bin"
role = "a"
url = "file://{src}/good.bin"
sha256 = "{sha}"
bytes = 12
[[file]]
name = "bad.bin"
role = "b"
url = "file://{src}/evil.bin"
sha256 = "{sha}"
bytes = 12
''')
    monkeypatch.setattr(models, "MANIFEST", man)
    monkeypatch.setenv("BIRDCM_CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.delenv("BIRDCM_MODEL_DIR", raising=False)
    assert models.fetch(log=lambda *_: None) == 1
    dest = tmp_path / "cache" / "models"
    assert (dest / "good.bin").read_bytes() == b"good weights"
    assert sorted(p.name for p in dest.iterdir() if not p.name.startswith(".")) == ["good.bin"]   # no bad file, no .part left
    st = models.status()
    assert not st["ready"] and st["missing"] == ["bad.bin"]


def test_det_crop_grid_and_grouping(monkeypatch):
    """E010 BIRDCM_DET_CROP: kept patch grid per frame shape and its indices; frames run in one group per grid and returned in input
    order (no model: forward_grid is replaced by one that answers with its grid); the switch is in the fingerprint."""
    import numpy as np
    import torch
    from birdcm import detect, pipeline
    assert detect.grid(333, 500) == (40, 60) and detect.grid(375, 500) == (45, 60)      # ceil(39.96), ceil(45)
    assert detect.grid(500, 281) == (60, 40) and detect.grid(500, 500) == (60, 60)
    assert detect.grid(100, 1000) == (40, 60) and detect.grid(401, 500) == (50, 60)     # floor tier; 48.12 -> 50
    assert detect.grid(500, 499) == (60, 60)                                           # ceil 59.88 -> 60
    assert detect.kept(60, 40)[38:42].tolist() == [38, 39, 60, 61] and len(detect.kept(60, 40)) == 2400   # portrait: per row
    assert detect.kept(45, 60).tolist() == list(range(2700)) and detect.kept(60, 60).tolist() == list(range(3600))
    d = object.__new__(detect.Detector)
    d.prepare = lambda frames: torch.zeros(len(frames), 3, 960, 960)
    seen = []

    def fake(x, r, c):
        seen.append((len(x), r, c))
        return torch.full((len(x), r * c), float(r * 100 + c)), torch.zeros(len(x), r * c, 4)
    d.forward_grid = fake
    shapes = [(333, 500), (500, 281), (333, 500), (500, 500), (500, 281)]
    sc, _ = d._cropped([np.zeros((h, w, 3), np.uint8) for h, w in shapes])
    assert sorted(seen) == [(1, 60, 60), (2, 40, 60), (2, 60, 40)]
    want = [torch.sigmoid(torch.tensor(float(detect.grid(*s)[0] * 100 + detect.grid(*s)[1]))).item() for s in shapes]
    assert [float(s[0]) for s in sc] == want and [len(s) for s in sc] == [r * c for r, c in map(lambda s: detect.grid(*s), shapes)]
    monkeypatch.setattr(detect, "CROP", False)
    off = pipeline.fingerprint(None)
    monkeypatch.setattr(detect, "CROP", True)
    assert pipeline.fingerprint(None) != off
