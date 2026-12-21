"""Detection rescue: a no-box frame between frames holding a bird at one place is looked at again on a crop there."""
import numpy as np

from birdcm.pipeline import rescue_crop, rescue_hints
from birdcm.queue import Scheduler
from birdcm.store import Store

BOX = [0.50, 0.40, 0.53, 0.46]


def res(t, box=None, cam="A", **k):
    r = {"rejected": box is None, "boxes": [{"box": box, "score": 0.6}] if box else [], "subject": 0 if box else None,
         "exif": {"camera": cam, "taken_at": f"2026-12-19T14:44:{t:06.3f}"}}
    r.update(k)
    return r


def hints(*rs):
    return rescue_hints([{"id": i, "result": r} for i, r in enumerate(rs)])


def test_a_miss_between_two_finds_at_one_place_is_hinted():
    moved = [0.70, 0.40, 0.73, 0.46]
    assert hints(res(0, BOX), res(1), res(2, BOX)) == {1: BOX}
    assert hints(res(0, BOX), res(1, BOX), res(5)) == {2: BOX}                  # both before it is fine
    assert hints(res(0, BOX), res(1), res(2, moved)) == {}                      # the bird is not at one place
    assert hints(res(0, BOX), res(1)) == {}                                     # one frame is not a sequence
    assert hints(res(0, BOX), res(1, BOX), res(59.9, cam="B")) == {}            # another camera
    assert hints(res(0, BOX), res(1, BOX), res(2, rescue={"found": False})) == {}       # once per photo
    assert hints(res(0, BOX), res(1, BOX), {**res(2), "boxes": [{"box": BOX, "score": 0.2}]}) == {}  # a box was found (gate said no)
    far = [res(0, BOX), res(1, BOX)] + [{**res(0), "exif": {"camera": "A", "taken_at": "2026-12-19T14:45:40"}}]
    assert hints(*far) == {}                                                    # 39 s away


def test_the_crop_holds_the_hint_and_maps_back():
    frame = np.zeros((1365, 2048, 3), np.uint8)
    crop, (x, y, w, h) = rescue_crop(frame, BOX)
    assert crop.shape[0] == crop.shape[1] == round(6 * 0.06 * 1365)              # 6 x the long side (82 px)
    assert x <= BOX[0] and y <= BOX[1] and x + w >= BOX[2] and y + h >= BOX[3]
    crop, (x, y, w, h) = rescue_crop(frame, [0.0, 0.0, 0.002, 0.002])          # a corner, tiny: at least 320 px, inside
    assert crop.shape[:2] == (320, 320) and (x, y) == (0, 0)


class Engine:
    def __init__(self):
        self.hinted = []

    def fingerprint(self, region):
        return "fp"

    def run(self, items, region=None, should_stop=lambda: False, on_submit=None, between=None):
        for it in items:
            on_submit and on_submit(it)
            t = int(it["path"][-1])
            if it.get("hint"):
                self.hinted.append(it["path"])
                yield it, {**res(t, it["hint"]), "rescue": {"hint": it["hint"], "found": True}}, None
            else:
                yield it, res(t, BOX if t != 1 else None), None


def test_the_scan_looks_again_before_it_is_rated(tmp_path):
    store = Store(tmp_path / "t.db")
    sid = store.create_scan("/p", False, None, {"keep": 25}, "fp", [(f"/p/x{i}", 100 + i, 1000 + i) for i in range(3)])
    eng = Engine()
    Scheduler(store, lambda: eng).run_until_idle()
    assert eng.hinted == ["/p/x1"]
    rows = {r["path"]: r for r in store.rows_for_rating(sid)}
    assert rows["/p/x1"]["result"]["rescue"]["found"] and rows["/p/x1"]["stars"] is not None
    assert store.scan(sid)["state"] == "completed"
