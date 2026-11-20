"""The desktop engine's three models measured per stage: time on this Mac's GPU, accuracy photo by photo, segment caches.

Run from engine/ with the main checkout's uv environment and this worktree's code (explore-loop profile "怎么运行"):
  WT=/Volumes/Media/worktree/BirdCM-pc-base
  PY="env TMPDIR=/Volumes/Media/worktree/cache/tmp HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$WT/engine \\
      BIRDCM_CACHE_DIR=/Volumes/Media/worktree/cache/pc/scratch/cache BIRDCM_DATA_DIR=/Volumes/Media/worktree/cache/pc/scratch/data \\
      BIRDCM_MODEL_DIR=$HOME/Library/Caches/BirdCM/models \\
      uv run -q --project /Users/outman/workspace/personal/bird/BirdCM/engine --frozen python"
  cd $WT/engine
  $PY bench/models_bench.py speed [--n-photos 96] [--models detector,tower,aesthetic,load] [--repeat 3] [--frame 2048]
      One process: the first n bird photos of set A spread evenly, decoded once into memory (decode.decode, as the
      pipeline). --frame N: SYNTHETIC frames for timing only: each decoded frame smaller than N is enlarged to long edge
      N with decode._fit's filter and rounding (BILINEAR; _fit itself only shrinks). A's photos are ~500 px long edge,
      the product's frames 2048, so CPU-side work (PIL, crops) is under-counted without it; these are not native 2048
      photos (no extra detail), so use them for time only. PERF load = Engine(...) construction (imports of transformers / open_clip inside it, as bench/perf.py
      e2e's model_load_s). Then per stage one warm-up batch and --repeat timed passes over everything (synchronised):
      detector batch 8 (the engine's precision), tower batch 32 on the real crops of these photos (crop_rect + pad_crop
      of the detector's boxes, at most 5 a photo, no location prior, trimmed to a multiple of 32), aesthetic batch 32
      on what the pipeline passes it (the whole frames; or, when decode.aesthetic_input exists, the 224 inputs the
      decode workers make, prepared outside the timing). Prints `PERF detector batch8 <ms> ms` (per photo), `PERF tower batch32 <ms> ms` (per crop),
      `PERF aesthetic batch32 <ms> ms` (per photo), `PERF load <s> s`: medians of the passes (explore-loop
      tools/measure.py reads them); INFO lines: pass range, peak RSS / MPS (bench/perf.py Peak; includes the frames
      held in memory), device, precision, torch version, load average.
  $PY bench/models_bench.py acc --set A|B|G --out X.json [--limit N] [--kinds bird,mammal] [--no-cache]
      evaluate.run (= `birdcm eval`, its own Engine with 4 decode processes, location prior on, place = point) on
      A: bioclip-bird eval/groundtruth.csv, photos bioscan/data/inat; B: eval/inat2026.csv, photos bioclip-bird/eval
      (its paths start photos2026/, evaluate.run strips only "photos/"); G: eval/inat-global.csv, photos bioclip-bird/eval
      (held out: final report only). X.json = meta, summary (strict and canonical), evaluate's report, and every
      photo's row with "ok" flags for compare and "sig" (top-1, level, label, rejected, boxes).
  $PY bench/models_bench.py acc-det --out X.json [--limit N] [--no-cache]
      CUB-200-2011 test split (5,794): the engine's Detector on the photo as it is (the pipeline does not upscale a
      frame), its first box (strongest after its own 0.3 / 0.1 rule and dedupe) against the true box.
  $PY bench/models_bench.py acc-heads --out X.json [--n 1000] [--flight 600]
      CUB test, n photos spread evenly, framed the ENGINE's way (geometry.crop_rect + pad_crop on the true box, points
      via geometry.to_input): engine Tower -> beak / eye within 5 % of the 224 frame, scored as heads-repo/parts.py
      score() (eye: the surer predicted eye against the nearer visible true eye). Flight: data/flight photos of the
      species flight.py holds out (crc32 % 5 == 0), at most --flight spread evenly; the shipped head saw them in
      training, so this is a regression guard, not held-out accuracy. No cache (it needs block-15 tokens).
  $PY bench/models_bench.py compare A.json B.json   # same command and set: per metric a, b, gained, lost, sign-test p
  $PY bench/models_bench.py --selftest              # pure logic, no models

Caches (CACHE below; never needed for correctness, --no-cache installs nothing and is exactly evaluate.run):
  detector.sqlite  per frame: the Detector's output (boxes after its rule and dedupe). Key: detector weights sha256,
                   dtype, device, torch + transformers versions, source of detect.py + geometry.py, frame shape + bytes.
  tower.sqlite     per crop: the vision tower's output vector (before normalisation), as computed. Key: tower weights
                   sha256, dtype, device, torch + open_clip versions, source of tower.py + detect.py (unpack), the
                   224 input (tower.square of the crop) bytes. Everything after the vector (names product, location
                   prior, clear-bird gate, naming level) is computed every time. With the cache on, the heads read
                   zeros instead of block-15 tokens and the aesthetic pass is off, cold or warm alike: no acc row reads
                   eyes / beak / flight / aesthetic (acc-heads does, and runs uncached).
  acc / acc-det take --cache DIR for another folder (a fresh one = a cold run). Hits and misses per segment are in
  the output's meta.cache. A partial hit runs the misses as a smaller batch (MPS may differ in the last digits).
  Not in the keys: the zh name table (display only, in no row) and anything outside the files named above.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import pickle
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ENGINE = Path(__file__).resolve().parents[1]
BB = Path("/Users/outman/workspace/personal/bioclip-bird")
SETS = {"A": (BB / "eval/groundtruth.csv", Path("/Users/outman/workspace/personal/bioscan/data/inat")),
        "B": (BB / "eval/inat2026.csv", BB / "eval"), "G": (BB / "eval/inat-global.csv", BB / "eval")}
CUB = BB / "data/cub/CUB_200_2011"
CACHE = Path("/Volumes/Media/worktree/cache/pc/eval/cache")


# ---- caches ---------------------------------------------------------------------------------------------------------

def ckey(*parts) -> str:
    return hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()


def source(*mods) -> str:
    return ckey(*(hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest() for m in mods))


class Store:
    """key -> bytes in one SQLite file; counts hits and misses; one transaction per batch (a USB disk)."""

    def __init__(self, name: str, root: Path = CACHE) -> None:
        root.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(root / f"{name}.sqlite", timeout=120)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=OFF")
        self.db.execute("CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v BLOB)")
        self.hit = self.miss = 0

    def get(self, k: str) -> bytes | None:
        row = self.db.execute("SELECT v FROM kv WHERE k = ?", (k,)).fetchone()
        self.hit += row is not None
        self.miss += row is None
        return row[0] if row else None

    def put_many(self, kv: list[tuple[str, bytes]]) -> None:
        with self.db:
            self.db.executemany("INSERT OR REPLACE INTO kv VALUES (?, ?)", kv)


def cached(store: Store, keys: list[str], compute) -> list:
    """Values for keys: hits from the store, misses from compute(miss indices) (stored). Every value comes back through
    pickle, so a cold run returns the same objects a warm one would, and a caller mutating them cannot touch the store."""
    vals = [store.get(k) for k in keys]
    miss = [i for i, v in enumerate(vals) if v is None]
    if miss:
        new = [pickle.dumps(v) for v in compute(miss)]
        store.put_many([(keys[i], v) for i, v in zip(miss, new)])
        for i, v in zip(miss, new):
            vals[i] = v
    return [pickle.loads(v) for v in vals]


def install(root: Path = CACHE) -> dict[str, Store]:
    """Swap the Detector's call and the Tower's forward for cached ones (class level: evaluate.run builds its own Engine)."""
    import open_clip
    import torch
    import transformers
    from birdcm import detect, geometry, models, tower
    sha = {e["role"]: e["sha256"] for e in models.manifest()["file"]}      # models.locate checked the files against these
    stores = {"detector": Store("detector", root), "tower": Store("tower", root)}
    det_src, tower_src = source(detect, geometry), source(tower, detect)
    det_call = detect.Detector.__call__

    def detector(self, frames):
        base = ckey("detector", sha["detector:owlv2-int8"], self.dtype, self.device, torch.__version__, transformers.__version__, det_src)
        keys = [ckey(base, f.shape, hashlib.sha256(np.ascontiguousarray(f).tobytes()).hexdigest()) for f in frames]
        return cached(stores["detector"], keys, lambda miss: det_call(self, [frames[i] for i in miss]))

    class Forward:                                     # stands in for Tower.model: the vector from the store or the model
        def __init__(self, tw, real) -> None:
            self.tw, self.real = tw, real

        def __call__(self, x):
            tw, keys = self.tw, self.tw._keys
            assert len(keys) == len(x)

            def run(miss):
                f = self.real(x[torch.tensor(miss, device=x.device)]).cpu().numpy()
                return list(f)
            f = torch.from_numpy(np.stack(cached(stores["tower"], keys, run))).to(tw.device)
            tw.got["t"] = torch.zeros(len(x), 257, 1280, dtype=tw.dtype, device=tw.device)    # class + 256 tokens, zeros
            return f

    t_init, t_call = tower.Tower.__init__, tower.Tower.__call__

    def tower_init(self, *a, **k):
        t_init(self, *a, **k)
        self.model, self.aes = Forward(self, self.model), None
        self._base = ckey("tower", sha["tower"], self.dtype, self.device, torch.__version__, open_clip.__version__, tower_src)

    def tower_call(self, items):
        crops = [it[0] if isinstance(it, tuple) else it for it in items]
        self._keys = [ckey(self._base, hashlib.sha256(np.asarray(tower.square(c)).tobytes()).hexdigest()) for c in crops]
        return t_call(self, items)

    detect.Detector.__call__, tower.Tower.__init__, tower.Tower.__call__ = detector, tower_init, tower_call
    return stores


# ---- meta, rows, compare --------------------------------------------------------------------------------------------

def meta_common(**extra) -> dict:
    import torch
    from birdcm import models
    from birdcm.pipeline import pick_device
    have = models.paths()
    files = {e["role"]: {"name": e["name"], "sha256": e["sha256"]} for e in models.manifest()["file"] if e["role"] in have}
    git = lambda *a: subprocess.run(["git", "-C", str(ENGINE), *a], capture_output=True, text=True).stdout.strip()  # noqa: E731
    dev = pick_device()
    return {**extra, "engine_commit": git("rev-parse", "HEAD"), "engine_dirty": bool(git("status", "--porcelain", "--", "birdcm")),
            "device": dev, "precision": {"detector": "float32" if dev == "cpu" else "float16", "tower": "float32" if dev == "cpu" else "float16"},
            "torch": torch.__version__, "models": files, "loadavg": os.getloadavg()}


def save(out: str, meta: dict, rows: list[dict], summary: dict, **more) -> None:
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps({"meta": meta, "summary": summary, **more, "rows": rows}, ensure_ascii=False, indent=0))
    print(json.dumps({"meta": {k: v for k, v in meta.items() if k != "models"}, "summary": summary}, ensure_ascii=False, indent=1), flush=True)


def flags(r: dict, canonical: dict) -> dict:
    """One acc row's yes / no per metric. A rejected photo names nothing (evaluate.score), though its row has a top5."""
    if r["kind"] != "bird":
        return {"mammal_kept": r["rejected"] is False}
    t = canonical.get(r["truth"], r["truth"])
    kept = r["rejected"] is False
    top5, level = (r["top5"], r["level"]) if kept else ([], None)
    conf = level == "species"
    return {"top1": top5[:1] == [r["truth"]], "top5": r["truth"] in top5, "top1_canon": top5[:1] == [t], "top5_canon": t in top5,
            "confirmed": conf, "confirmed_right": conf and r["label"] == r["truth"], "confirmed_right_canon": conf and r["label"] == t,
            "found": r["boxes"] > 0, "kept": kept, "gate_rejected": r["boxes"] > 0 and r["rejected"] is True}


def sign_p(gained: int, lost: int) -> float:
    """Two-sided exact sign test."""
    n, k = gained + lost, min(gained, lost)
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def compare(a: dict, b: dict) -> dict:
    for k in ("command", "set"):
        assert a["meta"].get(k) == b["meta"].get(k), f"different {k}: {a['meta'].get(k)} / {b['meta'].get(k)}"
    assert [r["id"] for r in a["rows"]] == [r["id"] for r in b["rows"]], "different photos"
    out = {}
    for m in sorted({m for r in a["rows"] for m in r["ok"]}):
        pairs = [(x["ok"][m], y["ok"][m]) for x, y in zip(a["rows"], b["rows"]) if m in x["ok"] and m in y["ok"]]
        g, lo = sum(not p and q for p, q in pairs), sum(p and not q for p, q in pairs)
        out[m] = {"n": len(pairs), "a": sum(p for p, _ in pairs), "b": sum(q for _, q in pairs), "gained": g, "lost": lo,
                  "p": round(sign_p(g, lo), 4)}
    out["rows_different"] = sum(x.get("sig") != y.get("sig") for x, y in zip(a["rows"], b["rows"]))
    return out


# ---- acc ------------------------------------------------------------------------------------------------------------

def acc(a) -> None:
    from birdcm import evaluate
    t0 = time.perf_counter()
    stores = {} if a.no_cache else install(Path(a.cache))
    gt, photos = SETS[a.set]
    rep = evaluate.run(str(gt), str(photos), kinds=tuple(a.kinds.split(",")), limit=a.limit, out=a.out)
    assert rep["missing_files"] == 0, f"{rep['missing_files']} photos missing"
    rows = json.loads(Path(a.out).read_text())["rows"]
    for r in rows:
        r["id"], r["ok"] = r["path"], flags(r, evaluate.CANONICAL)
        r["sig"] = [r["top5"][:1], r["level"], r["label"], r["rejected"], r["boxes"]]
    n = lambda m: sum(r["ok"].get(m, False) for r in rows)                  # noqa: E731
    c = rep["canonical"]
    assert (n("top1"), n("top1_canon"), n("top5"), n("top5_canon"), n("confirmed"), n("confirmed_right"), n("confirmed_right_canon"),
            n("found"), n("gate_rejected"), n("mammal_kept")) == (
        rep["top1"], c["top1"], rep["top5"], c["top5"], rep.get("level_species", 0), rep.get("species_right", 0), c.get("species_right") or 0,
        rep["bird_found"], rep["rejected_by_gate"], rep.get("mammal_kept_as_bird", 0)), "row flags disagree with evaluate's report"
    summary = {"photos": len(rows), "birds": rep["bird_photos"], "top1": rep["top1"], "top1_canon": c["top1"], "top5": rep["top5"],
               "top5_canon": c["top5"], "top1_canon_pct": c["top1_pct"], "confirmed_species": rep.get("level_species", 0),
               "confirmed_right": rep.get("species_right", 0), "confirmed_right_canon": c["species_right"],
               "precision_confirmed_canon_pct": c["precision_confirmed_species_pct"], "bird_found": rep["bird_found"],
               "gate_rejected_birds": rep["rejected_by_gate"], "failed": rep["failed"], "mammals": rep.get("mammal_photos", 0),
               "mammals_kept_as_bird": rep.get("mammal_kept_as_bird", 0), "errors": sum(bool(r["error"]) for r in rows)}
    meta = meta_common(command="acc", set=a.set, kinds=a.kinds, limit=a.limit, photos=len(rows), seconds=round(time.perf_counter() - t0, 1),
                       engine_fingerprint=rep["fingerprint"], cache={k: {"hit": s.hit, "miss": s.miss} for k, s in stores.items()} or "off")
    save(a.out, meta, rows, summary, report=rep)
    if summary["errors"]:                                  # the engine turns any exception into a failed photo
        e = next(r for r in rows if r["error"])
        sys.exit(f"{summary['errors']} photos failed, e.g. {e['path']}: {e['error']}")


# ---- CUB ------------------------------------------------------------------------------------------------------------

def cub_test() -> list[dict]:
    """CUB test split: path, box (x0, y0, x1, y1 px), parts {beak, left_eye, right_eye: (x, y) or None} (parts.py samples())."""
    tab = lambda n: [line.split() for line in (CUB / n).read_text().splitlines()]          # noqa: E731
    out = {i: {"path": CUB / "images" / p, "pts": {}} for i, p in tab("images.txt")}
    for i, x, y, w, h in tab("bounding_boxes.txt"):
        out[i]["box"] = (float(x), float(y), float(x) + float(w), float(y) + float(h))
    for i, p, x, y, v in tab("parts/part_locs.txt"):
        if p in ("2", "7", "11"):                          # CUB part ids: beak, left eye, right eye
            out[i]["pts"][p] = (float(x), float(y)) if v == "1" else None
    return [out[i] for i, t in tab("train_test_split.txt") if t == "0"]


def acc_det(a) -> None:
    from PIL import Image
    from birdcm import geometry, models
    from birdcm.detect import Detector
    from birdcm.pipeline import pick_device
    t0 = time.perf_counter()
    stores = {} if a.no_cache else install(Path(a.cache))
    dev = pick_device()
    det = Detector(str(models.paths()["detector:owlv2-int8"]), dev, half=dev != "cpu")      # Engine's det_half default
    test = cub_test()[:a.limit]
    rows = []
    for i in range(0, len(test), 8):
        ims = [np.asarray(Image.open(s["path"]).convert("RGB")) for s in test[i:i + 8]]
        for s, im, found in zip(test[i:i + 8], ims, det(ims)):
            h, w = im.shape[:2]
            best = [found[0][1][0] * w, found[0][1][1] * h, found[0][1][2] * w, found[0][1][3] * h] if found else None
            r = {"id": str(s["path"].relative_to(CUB)), "boxes": len(found), "best": [round(v, 1) for v in best] if best else None,
                 "iou": round(geometry.iou(best, s["box"]), 4) if best else 0.0}
            r["ok"] = {"found": best is not None, "iou50": r["iou"] >= 0.5, "iou75": r["iou"] >= 0.75}
            r["sig"] = [r["boxes"], r["best"]]
            rows.append(r)
    n, ious = len(rows), [r["iou"] for r in rows if r["best"]]
    summary = {"photos": n, "found": round(len(ious) / n, 4), "iou_mean": round(float(np.mean(ious)), 4),
               "iou_median": round(float(np.median(ious)), 4), "iou50": round(sum(r["ok"]["iou50"] for r in rows) / n, 4),
               "iou75": round(sum(r["ok"]["iou75"] for r in rows) / n, 4), "boxes_per_photo": round(float(np.mean([r["boxes"] for r in rows])), 3)}
    meta = meta_common(command="acc-det", set="cub-test", limit=a.limit, photos=n, seconds=round(time.perf_counter() - t0, 1),
                       cache={k: {"hit": s.hit, "miss": s.miss} for k, s in stores.items() if k == "detector"} or "off")
    save(a.out, meta, rows, summary)


def acc_heads(a) -> None:
    import zlib

    from PIL import Image
    from birdcm import geometry, models
    from birdcm.pipeline import pick_device
    from birdcm.tower import Tower
    t0 = time.perf_counter()
    p = models.paths()
    tw = Tower(str(p["tower"]), str(p["names"]), str(p["parts"]), str(p["flight"]), pick_device())
    test = cub_test()
    pick = [test[i] for i in np.linspace(0, len(test) - 1, a.n).astype(int)]
    rows = []
    for i in range(0, len(pick), 32):
        crops, truth = [], []
        for s in pick[i:i + 32]:
            im = Image.open(s["path"]).convert("RGB")
            W, H = im.size
            box = (s["box"][0] / W, s["box"][1] / H, s["box"][2] / W, s["box"][3] / H)
            rect = geometry.crop_rect(box, W, H)
            crops.append(geometry.pad_crop(im, rect))
            pts = [geometry.to_input((q[0] / W, q[1] / H), rect, W, H) if q else None for q in (s["pts"][k] for k in ("2", "7", "11"))]
            truth.append([q if q and 0 <= q[0] < 224 and 0 <= q[1] < 224 else None for q in pts])   # cut off = not visible
        for s, lk, t in zip(pick[i:i + 32], tw(crops), truth):
            d = lambda u, v: float(np.hypot(u[0] - v[0], u[1] - v[1])) / 224                  # noqa: E731
            eye = lk["eyes"][0 if lk["p_eyes"][0] >= lk["p_eyes"][1] else 1]                  # parts.score: the surer eye
            beak_err = d(lk["beak"], t[0]) if t[0] else None
            eye_err = min((d(eye, q) for q in t[1:] if q), default=None)                       # nearer visible true eye
            ok = {**({"beak5": beak_err < 0.05} if beak_err is not None else {}), **({"eye5": eye_err < 0.05} if eye_err is not None else {})}
            rows.append({"id": str(s["path"].relative_to(CUB)), "beak_err": beak_err and round(beak_err, 4),
                         "eye_err": eye_err and round(eye_err, 4), "ok": ok, "sig": [beak_err, eye_err]})
    root = BB / "data"
    files = (root / "flight/files.txt").read_text().splitlines()
    with open(root / "flight-raw/manifest.csv", newline="") as f:
        sp = {Path(r["path"]).stem: r["scientific"] for r in csv.DictReader(f)}
    held = [f for f in files if zlib.crc32(sp[Path(f).stem].encode()) % 5 == 0]
    fl = [held[i] for i in np.linspace(0, len(held) - 1, min(a.flight, len(held))).astype(int)]
    for i in range(0, len(fl), 32):
        for f, lk in zip(fl[i:i + 32], tw([Image.open(root / "flight/img" / f).convert("RGB") for f in fl[i:i + 32]])):
            rows.append({"id": "flight/" + f, "p_fly": round(lk["p_fly"], 4), "ok": {"flight": (lk["p_fly"] > 0.5) == f.startswith("fly/")},
                         "sig": [round(lk["p_fly"], 4)]})
    share = lambda m: (lambda v: round(sum(v) / len(v), 4) if v else None)([r["ok"][m] for r in rows if m in r["ok"]])  # noqa: E731
    summary = {"cub_photos": len(pick), "beak_within_5pct": share("beak5"), "beak_n": sum("beak5" in r["ok"] for r in rows),
               "eye_within_5pct": share("eye5"), "eye_n": sum("eye5" in r["ok"] for r in rows),
               "flight_photos": len(fl), "flight_correct": share("flight"), "flight_held_out_species_photos": len(held)}
    meta = meta_common(command="acc-heads", set=f"cub-test-{a.n}+flight-{a.flight}", photos=len(rows), seconds=round(time.perf_counter() - t0, 1),
                       cache="off", framing="engine geometry.crop_rect + pad_crop (not parts.py frame)")
    save(a.out, meta, rows, summary)


# ---- speed ----------------------------------------------------------------------------------------------------------

def speed(a) -> None:
    import platform

    import torch
    from PIL import Image
    from birdcm import decode, geometry
    from birdcm.pipeline import MAX_BOXES, Engine
    from perf import Peak, _job
    want = set(a.models.split(","))
    peak = Peak()
    gt, photos = SETS["A"]
    with open(gt, newline="") as f:
        birds = [r["path"] for r in csv.DictReader(f) if r["kind"] == "bird"]
    files = [str(photos / birds[i].removeprefix("photos/")) for i in np.linspace(0, len(birds) - 1, a.n_photos).astype(int)]
    frames = [decode.decode(_job(p, "embedded", Path("/nonexistent")) | {"thumb": None, "preview": None})["frame"] for p in files]
    if a.frame:
        frames = [enlarge(f, a.frame) for f in frames]
    t = time.perf_counter()
    e = Engine(workers=1)
    load = time.perf_counter() - t
    sync = e._sync
    print(f"INFO device {e.device} detector {e.detector.dtype} tower {e.tower.dtype} torch {torch.__version__} "
          f"macOS {platform.mac_ver()[0]} photos {len(frames)} frame {a.frame or 'as decoded'} (long edge median "
          f"{int(np.median([max(f.shape[:2]) for f in frames]))}) loadavg {os.getloadavg()}", flush=True)

    def timed(name: str, fn, xs: list, bs: int, unit: str) -> list:
        fn(xs[:bs])                                       # warm-up at the timed batch shape
        sync()
        ts, out = [], None
        for _ in range(a.repeat):
            t = time.perf_counter()
            out = [y for i in range(0, len(xs), bs) for y in fn(xs[i:i + bs])]
            sync()
            ts.append(1000 * (time.perf_counter() - t) / len(xs))
        print(f"PERF {name} batch{bs} {float(np.median(ts)):.3f} ms", flush=True)
        print(f"INFO {name} {len(xs)} {unit}, {a.repeat} passes {min(ts):.3f}-{max(ts):.3f} ms per {unit[:-1]}", flush=True)
        return out
    if want & {"detector", "tower"}:
        boxes = timed("detector", e.detector, frames, e.det_batch, "photos") if "detector" in want else e.detector(frames)
    if "tower" in want:
        crops = []
        for f, bs in zip(frames, boxes):
            im = Image.fromarray(f)
            crops += [geometry.pad_crop(im, geometry.crop_rect(b, f.shape[1], f.shape[0])) for _, b in bs[:MAX_BOXES]]
        crops = (crops * (e.tower_batch // max(1, len(crops)) + 1))[:max(e.tower_batch, len(crops) // e.tower_batch * e.tower_batch)]
        timed("tower", e.tower, crops, e.tower_batch, "crops")
    if "aesthetic" in want:
        prep, h = getattr(decode, "aesthetic_input", None), e.tower.aes
        xs = frames
        if prep and h is not None:                        # E009 on: the decode workers make the 224 input, as here
            t = time.perf_counter()
            xs = [prep(f, int(h["frame"]) == 1) for f in frames]
            print(f"INFO aesthetic timed on 224 inputs made outside the timing (decode workers' share: "
                  f"{1000 * (time.perf_counter() - t) / len(frames):.3f} ms/photo, one pass)", flush=True)
        else:
            print("INFO aesthetic timed on whole frames (PIL resize inside the timing)", flush=True)
        timed("aesthetic", e.tower.aesthetic, xs, e.tower_batch, "photos")
    if "load" in want:
        print(f"PERF load {load:.3f} s", flush=True)
    e.close()
    m = peak.stop()
    print(f"INFO peak RSS {m['peak_rss_gb']} GB, MPS driver {m['peak_mps_gb']} GB (includes {len(frames)} frames in memory, "
          f"{sum(f.nbytes for f in frames) / 1e9:.2f} GB) loadavg {os.getloadavg()}", flush=True)


def enlarge(frame: np.ndarray, edge: int) -> np.ndarray:
    """A frame enlarged to long edge `edge` (unchanged when already that long): decode._fit's rounding and filter."""
    from PIL import Image
    h, w = frame.shape[:2]
    k = edge / max(w, h)
    return frame if k <= 1 else np.array(Image.fromarray(frame).resize((round(w * k), round(h * k)), Image.Resampling.BILINEAR))


# ---- self-test ------------------------------------------------------------------------------------------------------

def selftest() -> None:
    import tempfile
    assert round(sign_p(14, 31), 3) == 0.016 and round(sign_p(3, 17), 3) == 0.003 and sign_p(0, 0) == 1.0 and sign_p(5, 5) == 1.0
    k = ckey("w", "float16", "img")
    assert k != ckey("w2", "float16", "img") and k != ckey("w", "float32", "img") and k != ckey("w", "float16", "img2")
    with tempfile.TemporaryDirectory() as d:
        s, calls = Store("t", Path(d)), []

        def compute(miss):
            calls.append(list(miss))
            return [{"v": keys[i]} for i in miss]
        keys = ["a", "b", "a2"]
        cold = cached(s, keys, compute)
        cold[0]["v"] = "mutated"                          # a caller mutating its value must not reach the store
        keys = ["b", "c", "a"]
        warm = cached(s, keys, compute)
        assert calls == [[0, 1, 2], [1]] and warm == [{"v": "b"}, {"v": "c"}, {"v": "a"}] and (s.hit, s.miss) == (2, 4)
    row = lambda i, **ok: {"id": i, "ok": ok, "sig": [i]}                                     # noqa: E731
    A = {"meta": {"command": "acc", "set": "A"}, "rows": [row(1, top1=True), row(2, top1=False), row(3, top1=True), row(4, top1=False)]}
    B = {"meta": {"command": "acc", "set": "A"}, "rows": [row(1, top1=False), row(2, top1=True), row(3, top1=True), row(4, top1=True)]}
    assert compare(A, B) == {"top1": {"n": 4, "a": 2, "b": 3, "gained": 2, "lost": 1, "p": 1.0}, "rows_different": 0}
    rej = {"kind": "bird", "truth": "X y", "rejected": True, "top5": ["X y"], "level": "species", "label": "X y", "boxes": 2}
    f = flags(rej, {})
    assert f["gate_rejected"] and f["found"] and not any(v for m, v in f.items() if m not in ("gate_rejected", "found"))
    ok = flags({**rej, "truth": "X yy", "rejected": False}, {"X yy": "X y"})
    assert ok["confirmed_right_canon"] and ok["top1_canon"] and not ok["top1"] and not ok["confirmed_right"] and not ok["gate_rejected"]
    assert flags({"kind": "mammal", "rejected": None}, {}) == {"mammal_kept": False}                 # failed is not kept
    f = np.zeros((375, 500, 3), np.uint8)
    assert enlarge(f, 2048).shape == (1536, 2048, 3) and enlarge(f, 500) is f and enlarge(f.transpose(1, 0, 2), 2048).shape == (2048, 1536, 3)
    print("selftest ok")


def main() -> None:
    if sys.argv[1:2] == ["--selftest"]:
        return selftest()
    if sys.argv[1:2] == ["compare"]:
        a, b = (json.loads(Path(p).read_text()) for p in sys.argv[2:4])
        return print(json.dumps(compare(a, b), indent=1))
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["speed", "acc", "acc-det", "acc-heads"])
    ap.add_argument("--out")
    ap.add_argument("--set", choices=list(SETS))
    ap.add_argument("--limit", type=int)
    ap.add_argument("--kinds", default="bird,mammal")
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--cache", default=str(CACHE), help="cache folder (a fresh one = a cold run)")
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--flight", type=int, default=600)
    ap.add_argument("--n-photos", type=int, default=96)
    ap.add_argument("--models", default="detector,tower,aesthetic,load")
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--frame", type=int, help="speed: enlarge the frames to this long edge (synthetic, timing only)")
    a = ap.parse_args()
    if a.cmd == "speed":
        return speed(a)
    assert a.out, "--out"
    assert a.cmd != "acc" or a.set, "--set"
    {"acc": acc, "acc-det": acc_det, "acc-heads": acc_heads}[a.cmd](a)


if __name__ == "__main__":
    main()
