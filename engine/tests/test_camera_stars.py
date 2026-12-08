"""Stars set in the camera are 必保: at least one star whatever was computed, no other photo moves, the person's own
stars still win; read once per scan row (also for results reused from before), kept by collect and by the XMP rating."""
import json

from birdcm import copy, stars, xmp
from birdcm.i18n import text
from birdcm.queue import Scheduler
from birdcm.store import Store
from test_stars import res


def test_rate_keeps_camera_starred():
    rows = [{"id": i, "result": res(10.0 * i, i, 0.4 + i / 100)} for i in range(8)]
    rows.append({"id": 8, "result": {**res(90.0, 1, 0.4), "rejected": True, "reject_reason": "没有找到鸟"}})
    rows.append({"id": 9, "result": None})                             # failed to decode
    base = stars.rate(rows, None)
    low = min(range(8), key=lambda i: base[i]["stars"])
    assert base[low]["stars"] < 1 and base[8]["stars"] == -1 and base[9]["stars"] is None
    for i, n in ((low, 3), (8, 5), (9, 1)):
        rows[i]["camera_stars"] = n
    out = stars.rate(rows, None)
    assert [out[i]["stars"] for i in (low, 8, 9)] == [1, 1, 1]
    assert "相机里标了 3 星" in text(out[low]["star_reason"]) and "相机里标了 1 星" in text(out[9]["star_reason"])
    assert all(out[i]["stars"] == base[i]["stars"] for i in range(8) if i != low)   # no budget taken, nobody moved
    out = stars.rate(rows, None, fixed={low: -1})                       # the person's own stars still win
    assert out[low]["stars"] == -1 and out[low]["star_auto"]["stars"] == 1


def test_collect_and_xmp_keep_camera_starred(tmp_path):
    p = lambda i, s, cam=0, sp="Aa bb": {"id": i, "path": f"/p/{i}.ARW", "size": 1, "stars": s, "camera_stars": cam,  # noqa: E731
                                         "result": {"species": {"level": "species", "label": {"sci": sp, "en": sp}}} if sp else None}
    picked, _ = copy.collect([p(1, 3), p(2, 1, cam=2), p(3, 0, cam=1, sp=None), p(4, 0)], min_stars=2, min_photos=5)
    assert [x["id"] for x in picked] == [2, 3]                          # a thin bird and no species: still copied
    picked, _ = copy.collect([{**p(2, -1, cam=2), "star_auto": {"stars": 1}}], min_stars=2, min_photos=5)
    assert picked == []                                                 # rejected by hand later: the person's word wins
    assert copy.folder_name(p(3, 0, cam=1, sp=None)) == copy.CAMERA_FOLDER
    (tmp_path / "a.ARW").write_bytes(b"x")
    ph = {"id": 1, "path": str(tmp_path / "a.ARW"), "state": "done", "stars": 1, "camera_stars": 5, "result": None}
    assert xmp.plan([ph])[0][0]["stars"] == 5                          # Lightroom keeps the camera's 5, not our 1
    assert xmp.plan([{**ph, "star_auto": {"stars": 1}, "stars": -1}])[0][0]["stars"] == -1   # the person's word wins


def test_finalize_reads_camera_stars_once(tmp_path):
    store = Store(tmp_path / "t.db")
    sid = store.create_scan(str(tmp_path), False, None, {}, "fp", [(f"/p/{i}.ARW", 1, 1) for i in range(3)])
    ids = [q["id"] for q in store.queued(sid)]
    store.commit(ids[0], {**res(1.0, 1, 0.5), "exif": {"camera": "A", "rating": 4}}, None)   # read with the shooting info
    store.commit(ids[1], res(2.0, 1, 0.5), None)                       # a result from before ratings were read
    store.commit(ids[2], None, "decode failed")

    class Exif:
        calls = 0

        def run(self, args):
            Exif.calls += 1
            return json.dumps([{"SourceFile": a, "Rating": 2 if a.endswith("1.ARW") else 0} for a in args if a.startswith("/p/")]).encode()
    s = Scheduler(store, lambda: None, exif=Exif())
    s.read_camera_stars(sid)
    s.read_camera_stars(sid)                                            # nothing left unread: exiftool not asked again
    assert [r["camera_stars"] for r in store.rows_for_rating(sid)] == [4, 2, 0] and Exif.calls == 1
