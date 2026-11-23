"""Originals copied by species (copy.py), in tmp_path only: RAW + sidecar + variant land in the species folder, an
existing folder that differs in case / hyphens is reused, nothing at the destination is ever replaced, a second run
copies nothing. The photos are a few bytes: the copy never decodes one."""
import hashlib
import os
from pathlib import Path

from fastapi.testclient import TestClient

from birdcm import copy, names
from birdcm.app import create_app
from birdcm.i18n import t
from birdcm.store import Store
from test_corrections import H, PORT, res
from test_queue import FakeEngine

CAT = {"Buteo jamaicensis": {"en": "Red-tailed Hawk", "zh": "红尾鵟"}, "Egretta garzetta": {"en": "Little Egret", "zh": "白鹭"}}


def tree(folder: Path) -> dict:
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob("*")) if p.is_file()}


def setup(tmp_path, monkeypatch):
    """A.ARW hawk (+ A.xmp, A-Enhanced-NR.dng), B.ARW egret, sub/A.ARW another hawk of the same name, C.ARW no species."""
    monkeypatch.setattr(names, "catalogue", lambda: CAT)
    src, dest = tmp_path / "photos", tmp_path / "bird"
    (src / "sub").mkdir(parents=True)
    dest.mkdir()
    kinds = {"A.ARW": "Buteo jamaicensis", "B.ARW": "Egretta garzetta", "sub/A.ARW": "Buteo jamaicensis", "C.ARW": None}
    for k, n in enumerate(kinds):
        (src / n).write_bytes(bytes([k]) * 64 + n.encode())
    (src / "A.xmp").write_text("<x/>")
    (src / "A-Enhanced-NR.dng").write_bytes(b"dng")
    store = Store(tmp_path / "t.db")
    guarded, _api = create_app(PORT, token="tok", store=store, engine_factory=FakeEngine, start_scheduler=False)
    files = [(str(src / n), (src / n).stat().st_size, (src / n).stat().st_mtime_ns) for n in kinds]
    sid = store.create_scan(str(src), True, None, {"keep": 50}, "fp", files, {str(src / "A.ARW"): [str(src / "A-Enhanced-NR.dng")]})
    for k, p in enumerate(store.queued(sid)):
        sci = kinds[str(Path(p["path"]).relative_to(src))]
        r = res(30 * k, sci or "x")
        if sci:
            r["species"]["label"]["en"] = CAT[sci]["en"]
        else:
            r["species"] = {"level": "none", "label": None, "top5": [], "geo": False}
        store.commit(p["id"], r, None)
    store.set_state(sid, "completed")
    c = TestClient(guarded, base_url=f"http://127.0.0.1:{PORT}")
    return c, sid, src, dest


def test_copy_by_species(tmp_path, monkeypatch):
    c, sid, src, dest = setup(tmp_path, monkeypatch)
    (dest / "Red-Tailed-Hawk").mkdir()                          # the archive's own spelling: used, no second folder
    before = tree(src)
    url, body = f"/api/scans/{sid}/copy", {"dest": str(dest)}

    plan = c.post(url, json={**body, "dry": True}, headers=H).json()
    assert (plan["files"], plan["folders"], plan["there"]) == (4, 1, 0)
    assert plan["skipped"] == {t(copy.SKIP_NO_SPECIES): 1, t(copy.SKIP_DUP): 1} and plan["conflicts"] == ["Red-Tailed-Hawk/A.ARW"]
    assert tree(dest) == {}                                     # dry writes nothing

    r = c.post(url, json=body, headers=H).json()
    assert r["copied"] == 4
    want = {"Red-Tailed-Hawk/A.ARW": before["A.ARW"], "Red-Tailed-Hawk/A.xmp": before["A.xmp"],
            "Red-Tailed-Hawk/A-Enhanced-NR.dng": before["A-Enhanced-NR.dng"], "Little Egret/B.ARW": before["B.ARW"]}
    assert tree(dest) == want                                   # and no temporary file left
    assert tree(src) == before                                  # copied, not moved
    assert os.stat(dest / "Little Egret/B.ARW").st_mtime == os.stat(src / "B.ARW").st_mtime

    # Lightroom edits the copied sidecar; another photo takes B.ARW's name: a second run replaces neither
    (dest / "Red-Tailed-Hawk/A.xmp").write_text("<edited by lightroom/>")
    (dest / "Little Egret/B.ARW").write_bytes(b"another photo of that name")
    kept = tree(dest)
    r = c.post(url, json=body, headers=H).json()
    assert (r["copied"], r["there"]) == (0, 2)                  # A.ARW and its DNG; sub/A.ARW now meets the copied A.ARW
    assert r["skipped"][t(copy.SKIP_CONFLICT)] == 3 and set(r["conflicts"]) >= {"Red-Tailed-Hawk/A.xmp", "Little Egret/B.ARW"}
    assert tree(dest) == kept


def test_bad_destination(tmp_path, monkeypatch):
    c, sid, _src, dest = setup(tmp_path, monkeypatch)
    for bad in ("relative/path", str(dest / "missing")):
        assert c.post(f"/api/scans/{sid}/copy", json={"dest": bad, "dry": True}, headers=H).status_code == 400
    monkeypatch.setenv("BIRDCM_DATA_DIR", str(dest))
    assert c.post(f"/api/scans/{sid}/copy", json={"dest": str(dest)}, headers=H).status_code == 400


def test_same_photo_is_decided_by_bytes_when_the_time_differs(tmp_path):
    a, b, c = tmp_path / "a", tmp_path / "b", tmp_path / "c"
    a.write_bytes(b"x" * 100)
    b.write_bytes(b"x" * 100)
    c.write_bytes(b"y" * 100)
    for f in (b, c):
        os.utime(f, (1, 1))                                     # e.g. re-saved, or copied by a tool that drops the time
    assert copy.same(a, b) and not copy.same(a, c)


def test_exact_folder_name_wins(tmp_path, monkeypatch):
    c, sid, _src, dest = setup(tmp_path, monkeypatch)
    for d in ("Red-Tailed-Hawk", "Red-tailed Hawk"):
        (dest / d).mkdir()
    c.post(f"/api/scans/{sid}/copy", json={"dest": str(dest)}, headers=H)
    assert (dest / "Red-tailed Hawk/A.ARW").is_file() and not list((dest / "Red-Tailed-Hawk").iterdir())


def test_collect_across_scans(tmp_path, monkeypatch):
    """Two scans: the hawk has 2 good photos in all (one per scan), the egret 1. With "at least 2", only the hawk."""
    c, sid, _src, dest = setup(tmp_path, monkeypatch)
    store = Store(tmp_path / "t.db")
    day2 = tmp_path / "day2"
    day2.mkdir()
    (day2 / "H.ARW").write_bytes(b"hawk of day two")
    sid2 = store.create_scan(str(day2), False, None, {"keep": 50}, "fp", [(str(day2 / "H.ARW"), 15, 1)])
    r = res(1, "Buteo jamaicensis")
    r["species"]["label"]["en"] = "Red-tailed Hawk"
    store.commit(store.queued(sid2)[0]["id"], r, None)
    store.set_state(sid2, "completed")
    for s in (sid, sid2):
        for p in store.snapshot(s)["photos"]:
            good = Path(p["path"]).name in ("A.ARW", "B.ARW", "H.ARW") and "sub" not in p["path"]
            assert c.post(f"/api/scans/{s}/stars", json={"photo_ids": [p["id"]], "stars": 2 if good else 0}, headers=H).status_code == 200
    body = {"dest": str(dest), "scans": [sid, sid2], "min_stars": 2, "min_photos": 2}

    plan = c.post("/api/collect", json={**body, "dry": True}, headers=H).json()
    assert {x["name"]: (x["shot"], x["good"], x["take"]) for x in plan["species"]} == {
        "Red-tailed Hawk": (3, 2, True), "Little Egret": (1, 1, False), None: (1, 0, False)}
    assert plan["files"] == 4 and tree(dest) == {}
    r = c.post("/api/collect", json=body, headers=H).json()
    assert r["copied"] == 4
    assert sorted(tree(dest)) == [f"Red-tailed Hawk/{n}" for n in ("A-Enhanced-NR.dng", "A.ARW", "A.xmp", "H.ARW")]
    assert c.post("/api/collect", json={**body, "scans": [sid, 999]}, headers=H).status_code == 404
