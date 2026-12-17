"""E007: where the time goes after R01-R03 (explore-loop birdcm-pc-models). Measures only; birdcm/ is not touched.

Run from engine/ like bench/models_bench.py (explore-loop profile "怎么运行"), each subcommand its own process:
  $PY bench/profile_stages.py det   --out X.json [--n-photos 64 --repeat 5]
      Detector: the first n bird photos of set A spread evenly (as models_bench speed), batch 8, fp16. Per round, in
      turn: the plain call over every batch; the same call split into prepare / vision / text / class / objectness /
      box / glue (hooks that synchronise; everything between hooks inside the model = glue) / to_cpu / dedupe; the
      plain call at batch 1, 2, 4, 8, 16 (order rotated each round); an fp32 detector at batch 8. Segments checked
      identical to the plain call's output.
  $PY bench/profile_stages.py tower --out X.json [--n-photos 64 --crops 128 --repeat 5]
      Tower on the real crops of those photos (detector boxes, crop_rect + pad_crop, at most 5 a photo, repeated to
      --crops) WITH each photo's location prior (Engine._place on the list's lat / lon / date, as set A runs). Per
      round: plain call batch 32; a step-by-step copy of Tower.__call__ timed per step (output checked equal); the
      per-item loop with the small results moved to the CPU once (T5's upper bound); the plain call and the pure
      forward (model on a ready tensor) at batch 1 ... 64; aesthetic plain + split at batch 8 and 32, its curve 1 ... 32.
  $PY bench/profile_stages.py pipe  --out X.json [--limit N]
      models_bench acc --set A --no-cache --kinds bird,mammal (= evaluate.run, 4 decode processes), with class-level
      wrappers that only read perf_counter: every _gpu call (photos, its wall time), every Detector / Tower /
      aesthetic call (size, time), and the Engine's own stats (_add). Rows land in X.acc.json (compare with the base).
  $PY bench/profile_stages.py switch --what infer|compile-tower|compile-det --out X.json [--repeat 5]
      torch.inference_mode around the plain calls, or torch.compile of the tower / detector forward: time against the
      plain call, alternating, and whether the outputs are bit-identical.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

BENCH = Path(__file__).resolve().parent
sys.path.insert(0, str(BENCH))
from models_bench import SETS  # noqa: E402


def sync() -> None:
    if torch.backends.mps.is_available():
        torch.mps.synchronize()


def busy() -> str:
    out = subprocess.run(["pgrep", "-fl", "models_bench|prior_replay|birdcm"], capture_output=True, text=True).stdout
    return " | ".join(ln[:140] for ln in out.splitlines()
                      if "shell-snapshots" not in ln and not ln.startswith(f"{os.getpid()} "))   # not this run's own shell


def log(*a) -> None:
    print(*a, flush=True)


class Marks:
    """Accumulating split timer: mark(name) synchronises and books the time since the previous mark under name."""

    def __init__(self) -> None:
        self.t, self.acc = None, {}

    def start(self) -> None:
        sync()
        self.t = time.perf_counter()

    def mark(self, name: str) -> None:
        sync()
        now = time.perf_counter()
        self.acc[name] = self.acc.get(name, 0.0) + (now - self.t)
        self.t = now


def timed(fn, xs: list, bs: int) -> tuple[float, list]:
    """One pass over xs at batch bs, synchronised: (seconds, outputs)."""
    sync()
    t = time.perf_counter()
    out = [y for i in range(0, len(xs), bs) for y in fn(xs[i:i + bs])]
    sync()
    return time.perf_counter() - t, out


def stats(v: list[float]) -> dict:
    return {"median": round(float(np.median(v)), 3), "min": round(min(v), 3), "max": round(max(v), 3), "n": len(v),
            "all": [round(x, 3) for x in v]}


def setup(n_photos: int):
    """Engine (1 decode worker), the first n bird photos of A spread evenly as decoded frames, and their CSV rows."""
    from birdcm import decode
    from birdcm.pipeline import Engine
    from perf import _job
    gt, photos = SETS["A"]
    with open(gt, newline="") as f:
        birds = [r for r in csv.DictReader(f) if r["kind"] == "bird"]
    rows = [birds[i] for i in np.linspace(0, len(birds) - 1, n_photos).astype(int)]
    frames = [decode.decode(_job(str(photos / r["path"].removeprefix("photos/")), "embedded", Path("/nonexistent"))
                            | {"thumb": None, "preview": None})["frame"] for r in rows]
    e = Engine(workers=1)
    log(f"INFO device {e.device} torch {torch.__version__} photos {len(frames)} loadavg {os.getloadavg()}")
    log(f"INFO pgrep:\n{busy()}")
    return e, frames, rows


# ---- detector -------------------------------------------------------------------------------------------------------

def det_split(det, frames: list, m: Marks) -> list:
    """Detector.__call__ (detect.py) step by step; hooks on the model's parts book their time, the rest is glue."""
    from birdcm.detect import FLOOR, SAME, SECOND, SECOND_TOP
    from birdcm.geometry import dedupe
    b = len(frames)
    with torch.no_grad():
        m.start()
        px = det.prepare(frames)
        m.mark("prepare")
        out = det.model(input_ids=det.ids.expand(b, -1), attention_mask=det.mask.expand(b, -1), pixel_values=px)
        m.mark("glue")
        scores = torch.sigmoid(out.logits.float()[..., 0]).cpu().numpy()
        boxes = out.pred_boxes.float().cpu().numpy()
        m.mark("to_cpu")
    result = []
    for f, sc, bx in zip(frames, scores, boxes):
        h, w = f.shape[:2]
        s = max(h, w)
        keep = np.flatnonzero(sc >= FLOOR)
        if not len(keep):
            keep = [i for i in np.argsort(-sc)[:SECOND_TOP] if sc[i] >= SECOND]
        found = []
        for i in keep:
            cx, cy, bw, bh = (float(v) for v in bx[i] * s)
            x0, y0 = max(0.0, cx - bw / 2) / w, max(0.0, cy - bh / 2) / h
            x1, y1 = min(float(w), cx + bw / 2) / w, min(float(h), cy + bh / 2) / h
            if x1 > x0 and y1 > y0:
                found.append((float(sc[i]), (x0, y0, x1, y1)))
        result.append(dedupe(found, SAME))
    m.mark("dedupe")
    return result


def det_hooks(det, m_ref: list):
    mod = det.model
    parts = {"vision": mod.owlv2.vision_model, "text": mod.owlv2.text_model, "class": mod.class_head,
             "box": mod.box_head, "objectness": mod.objectness_head}
    hs = []
    for name, sub in parts.items():
        hs.append(sub.register_forward_pre_hook(lambda _m, _i: m_ref[0] and m_ref[0].mark("glue")))
        hs.append(sub.register_forward_hook(lambda _m, _i, _o, n=name: m_ref[0] and m_ref[0].mark(n)))
    return hs


def cmd_det(a) -> dict:
    from birdcm import models
    from birdcm.detect import Detector
    e, frames, _ = setup(a.n_photos)
    det = e.detector
    log(f"INFO OWLv2 attention: {det.model.config._attn_implementation} / vision {det.model.config.vision_config._attn_implementation}")
    det32 = Detector(str(models.paths()["detector:owlv2-int8"]), e.device, half=False)
    m_ref: list = [None]
    det_hooks(det, m_ref)
    sizes = [1, 2, 4, 8, 16]
    for bs in sizes:                                   # warm-up per batch shape
        det(frames[:bs])
    det32(frames[:8])
    ref = [y for i in range(0, len(frames), 8) for y in det(frames[i:i + 8])]
    n = len(frames)
    R = {"plain8": [], "split_sum8": [], "fp32_8": [], **{f"b{bs}": [] for bs in sizes}}
    seg: dict[str, list] = {}
    for r in range(a.repeat):
        log(f"INFO round {r} pgrep: {busy()!r}")
        t, _ = timed(det, frames, 8)
        R["plain8"].append(1000 * t / n)
        m = Marks()
        m_ref[0] = m
        got = [y for i in range(0, n, 8) for y in det_split(det, frames[i:i + 8], m)]
        m_ref[0] = None
        assert got == ref, "split detector output differs from the plain call"
        for k, v in m.acc.items():
            seg.setdefault(k, []).append(1000 * v / n)
        R["split_sum8"].append(1000 * sum(m.acc.values()) / n)
        for bs in sizes[r % len(sizes):] + sizes[:r % len(sizes)]:
            t, _ = timed(det, frames, bs)
            R[f"b{bs}"].append(1000 * t / n)
        t, _ = timed(det32, frames, 8)
        R["fp32_8"].append(1000 * t / n)
        log(f"INFO round {r} plain8 {R['plain8'][-1]:.2f} split {R['split_sum8'][-1]:.2f} ms/photo")
    out = {"unit": "ms per photo", "photos": n, "passes": {k: stats(v) for k, v in R.items()},
           "segments_b8": {k: stats(v) for k, v in seg.items()}}
    tot = out["passes"]["split_sum8"]["median"]
    out["segment_share"] = {k: round(v["median"] / tot, 4) for k, v in out["segments_b8"].items()}
    return out


# ---- tower ----------------------------------------------------------------------------------------------------------

def tower_split(tw, items: list, m: Marks, t5: bool = False) -> list:
    """Tower.__call__ (tower.py) copied step by step. t5: the per-item loop reads top / vtop / gmass / max_cos moved to
    the CPU in one go (T5) instead of item by item on the device."""
    from PIL import Image  # noqa: F401
    from birdcm.tower import level_of, square
    with torch.no_grad():
        m.start()
        crops = [it[0] if isinstance(it, tuple) else it for it in items]
        priors = [it[1] if isinstance(it, tuple) else None for it in items]
        ims = [square(c) for c in crops]
        m.mark("square_pil")
        x = torch.from_numpy(np.stack([np.asarray(im, np.float32) / 255 for im in ims])).permute(0, 3, 1, 2).to(tw.device)
        x = ((x - tw.mean) / tw.std).to(tw.dtype)
        m.mark("to_tensor")
        v = tw.model
        h = v._embeds(x)
        tr = v.transformer
        if not tr.batch_first:
            h = h.transpose(0, 1).contiguous()
        for blk in tr.resblocks[:16]:
            h = blk(h)
        m.mark("blocks_0_15")
        for blk in tr.resblocks[16:]:
            h = blk(h)
        if not tr.batch_first:
            h = h.transpose(0, 1)
        pooled, _ = v._pool(h)
        f = (pooled @ v.proj if v.proj is not None else pooled).float()
        m.mark("blocks_16_31")
        f = f / f.norm(dim=-1, keepdim=True)
        cos = f @ tw.matrix.T
        p = (tw.scale * cos).softmax(-1)
        pv = p
        if any(g is not None for g in priors):
            from birdcm.geo import FLOOR
            w = torch.stack([torch.from_numpy(np.asarray(g, np.float32)) + FLOOR if g is not None else torch.ones(p.shape[1])
                             for g in priors]).to(tw.device)
            p = p * w
            p = p / p.sum(-1, keepdim=True).clamp_min(1e-30)
        m.mark("names_softmax_prior")
        max_cos = cos.max(-1).values
        clear = tw._clear(f, max_cos)
        gmass = torch.zeros(len(crops), len(tw.genera), device=tw.device).index_add_(1, tw.genus_of, p)
        tokens = tw.got["t"][:, 1:].float()
        pts, vis = tw._parts(tokens)
        fly = tw._flight(tokens)
        top = p.topk(5)
        vtop = pv.topk(2)
        m.mark("heads")
        if t5:
            ti, tv = top.indices.cpu().tolist(), top.values.cpu().tolist()
            g_arg = gmass.argmax(-1)
            g_val = gmass.gather(1, g_arg[:, None])[:, 0].cpu().tolist()
            g_arg = g_arg.cpu().tolist()
            vi_all, vv_all = vtop.indices.cpu().tolist(), vtop.values.cpu().tolist()
            mc = max_cos.cpu().tolist()
        out = []
        for b in range(len(crops)):
            if t5:
                ids, ps, g, gp = ti[b], tv[b], g_arg[b], g_val[b]
                vi, (v1, v2), mcb = vi_all[b][0], vv_all[b], mc[b]
            else:
                ids, ps = top.indices[b].tolist(), top.values[b].tolist()
                g = int(gmass[b].argmax())
                gp = float(gmass[b, g])
                vi, (v1, v2) = int(vtop.indices[b, 0]), vtop.values[b].tolist()
                mcb = float(max_cos[b])
            genus = {"sci": tw.genera[g] + " sp.", "en": None, "zh": None, "p": round(gp, 4)}
            level = level_of(ps[0], ps[1], genus["p"])
            label = tw.name(ids[0], ps[0]) if level == "species" else genus if level == "genus" else None
            out.append({"top5": [tw.name(i, s) for i, s in zip(ids, ps)], "level": level, "label": label, "genus": genus,
                        "visual": {**tw.name(vi, v1), "margin": round(v1 - v2, 4)}, "_ids": ids,
                        "max_cos": round(mcb, 4),
                        "beak": pts[b, 0].tolist(), "eyes": [pts[b, 1].tolist(), pts[b, 2].tolist()],
                        "p_beak": float(vis[b, 0]), "p_eyes": [float(vis[b, 1]), float(vis[b, 2])],
                        "p_fly": float(fly[b]), "clear": clear[b]})
        m.mark("post_loop_t5" if t5 else "post_loop")
    return out


def aes_split(tw, frames: list, m: Marks) -> list:
    """Tower.aesthetic step by step."""
    from PIL import Image
    from birdcm.geometry import SIZE
    from birdcm.tower import LAYER, square
    h = tw.aes
    with torch.no_grad():
        m.start()
        squash = int(h["frame"]) == 1
        ims = [Image.fromarray(f).resize((SIZE, SIZE), Image.Resampling.BICUBIC) if squash else square(Image.fromarray(f))
               for f in frames]
        m.mark("pil")
        x = torch.from_numpy(np.stack([np.asarray(im, np.float32) / 255 for im in ims])).permute(0, 3, 1, 2).to(tw.device)
        x = ((x - tw.mean) / tw.std).to(tw.dtype)
        m.mark("to_tensor")
        t = tw.model.forward_intermediates(x, indices=[LAYER], stop_early=True, normalize_intermediates=False,
                                           intermediates_only=True, output_fmt="NLC")
        m.mark("blocks_0_15")
        t = t["image_intermediates"][0].float().mean(1)
        y = ((t - h["mean"]) / h["std"]) @ h["weight"] + h["bias"]
        y = ((y - h["lo"]) / (h["hi"] - h["lo"])).clamp(0, 1)
        out = [round(float(v), 4) for v in y.reshape(-1)]
        m.mark("head_cpu")
    return out


def tower_inputs(e, frames: list, rows: list, n_crops: int) -> list:
    from PIL import Image
    from birdcm import geometry
    from birdcm.pipeline import MAX_BOXES
    boxes = [y for i in range(0, len(frames), 8) for y in e.detector(frames[i:i + 8])]
    items = []
    for f, bs, r in zip(frames, boxes, rows):
        where = e._place({"gps": [float(r["lat"]), float(r["lon"])], "taken_at": r.get("taken_at") or None}, None)
        im = Image.fromarray(f)
        items += [(geometry.pad_crop(im, geometry.crop_rect(b, f.shape[1], f.shape[0])), where["p_geo"] if where else None)
                  for _, b in bs[:MAX_BOXES]]
    log(f"INFO {len(items)} real crops from {len(frames)} photos ({len(items) / len(frames):.2f} a photo), "
        f"with prior {sum(p is not None for _, p in items)}; repeated to {n_crops}")
    return (items * (n_crops // len(items) + 1))[:n_crops]


def cmd_tower(a) -> dict:
    e, frames, rows = setup(a.n_photos)
    tw = e.tower
    items = tower_inputs(e, frames, rows, a.crops)
    n, nf = len(items), len(frames)
    from birdcm.tower import square
    with torch.no_grad():
        xs = torch.from_numpy(np.stack([np.asarray(square(c), np.float32) / 255 for c, _ in items])).permute(0, 3, 1, 2).to(tw.device)
        xs = ((xs - tw.mean) / tw.std).to(tw.dtype)

    def pure(bs):
        def f(idx):
            with torch.no_grad():
                return [tw.model(xs[idx[0]:idx[-1] + 1])]
        return lambda: timed(f, list(range(n)), bs)[0]
    sizes, asizes = [1, 2, 4, 8, 16, 32, 64], [1, 2, 4, 8, 16, 32]
    for bs in sizes:                                   # warm-up per shape
        tw(items[:bs])
        pure(bs)()
    for bs in asizes:
        tw.aesthetic(frames[:bs])
    clean = lambda o: [{k: v for k, v in d.items()} for d in o]           # noqa: E731
    ref = clean(timed(tw, items, 32)[1])
    aref = timed(tw.aesthetic, frames, 32)[1]
    R: dict[str, list] = {"plain32": [], "split_sum32": [], "t5_loop_sum32": [], "aes_plain8": [], "aes_plain32": [],
                          "aes_split_sum8": [], "aes_split_sum32": [],
                          **{f"call_b{bs}": [] for bs in sizes}, **{f"pure_b{bs}": [] for bs in sizes},
                          **{f"aes_b{bs}": [] for bs in asizes}}
    seg: dict[str, list] = {}
    aseg: dict[str, list] = {}
    for r in range(a.repeat):
        log(f"INFO round {r} pgrep: {busy()!r}")
        t, _ = timed(tw, items, 32)
        R["plain32"].append(1000 * t / n)
        m = Marks()
        got = [y for i in range(0, n, 32) for y in tower_split(tw, items[i:i + 32], m)]
        assert clean(got) == ref, "split tower output differs from the plain call"
        for k, v in m.acc.items():
            seg.setdefault(k, []).append(1000 * v / n)
        R["split_sum32"].append(1000 * sum(m.acc.values()) / n)
        m5 = Marks()
        got5 = [y for i in range(0, n, 32) for y in tower_split(tw, items[i:i + 32], m5, t5=True)]
        assert clean(got5) == ref, "T5 variant output differs"
        seg.setdefault("post_loop_t5", []).append(1000 * m5.acc["post_loop_t5"] / n)
        R["t5_loop_sum32"].append(1000 * sum(m5.acc.values()) / n)
        rot = r % len(sizes)
        for bs in sizes[rot:] + sizes[:rot]:
            R[f"call_b{bs}"].append(1000 * timed(tw, items, bs)[0] / n)
            R[f"pure_b{bs}"].append(1000 * pure(bs)() / n)
        for bs in (8, 32):
            R[f"aes_plain{bs}"].append(1000 * timed(tw.aesthetic, frames, bs)[0] / nf)
            ma = Marks()
            ag = [y for i in range(0, nf, bs) for y in aes_split(tw, frames[i:i + bs], ma)]
            assert ag == aref, "split aesthetic differs"
            for k, v in ma.acc.items():
                aseg.setdefault(f"{k}_b{bs}", []).append(1000 * v / nf)
            R[f"aes_split_sum{bs}"].append(1000 * sum(ma.acc.values()) / nf)
        arot = r % len(asizes)
        for bs in asizes[arot:] + asizes[:arot]:
            R[f"aes_b{bs}"].append(1000 * timed(tw.aesthetic, frames, bs)[0] / nf)
        log(f"INFO round {r} plain32 {R['plain32'][-1]:.2f} split {R['split_sum32'][-1]:.2f} ms/crop; "
            f"aes8 {R['aes_plain8'][-1]:.2f} ms/photo")
    out = {"unit": "tower: ms per crop; aes_*: ms per photo", "crops": n, "photos": nf,
           "passes": {k: stats(v) for k, v in R.items()}, "segments_b32": {k: stats(v) for k, v in seg.items()},
           "aesthetic_segments": {k: stats(v) for k, v in aseg.items()}}
    tot = out["passes"]["split_sum32"]["median"]
    out["segment_share"] = {k: round(v["median"] / tot, 4) for k, v in out["segments_b32"].items() if k != "post_loop_t5"}
    return out


# ---- the real pipeline ----------------------------------------------------------------------------------------------

def cmd_pipe(a) -> dict:
    import models_bench
    from birdcm import detect, pipeline, tower
    log(f"INFO pgrep: {busy()!r}")
    rec = {"gpu": [], "det": [], "tower": [], "aes": [], "engine": None}
    g0, d0, t0, a0 = pipeline.Engine._gpu, detect.Detector.__call__, tower.Tower.__call__, tower.Tower.aesthetic
    start = time.perf_counter()

    def gpu(self, batch, exif_futs, region):
        rec["engine"] = self
        t = time.perf_counter()
        n0 = (len(rec["det"]), len(rec["tower"]), len(rec["aes"]))
        out = list(g0(self, batch, exif_futs, region))
        rec["gpu"].append({"at": round(t - start, 4), "s": round(time.perf_counter() - t, 5), "photos": len(batch),
                           "det": rec["det"][n0[0]:], "tower": rec["tower"][n0[1]:], "aes": rec["aes"][n0[2]:],
                           "kinds_ids": [it["id"] for it, _ in batch]})
        yield from out

    def wrap(orig, key):
        def f(self, xs):
            t = time.perf_counter()
            y = orig(self, xs)
            rec[key].append([len(xs), round(time.perf_counter() - t, 5)])
            return y
        return f
    pipeline.Engine._gpu = gpu
    detect.Detector.__call__, tower.Tower.__call__, tower.Tower.aesthetic = wrap(d0, "det"), wrap(t0, "tower"), wrap(a0, "aes")
    ns = argparse.Namespace(no_cache=True, set="A", kinds="bird,mammal", limit=a.limit, out=str(Path(a.out).with_suffix(".acc.json")), cache=None)
    t = time.perf_counter()
    models_bench.acc(ns)
    wall = time.perf_counter() - t
    acc = json.loads(Path(ns.out).read_text())
    log(f"INFO pgrep after: {busy()!r}")
    return {"wall_acc_s": round(wall, 2), "evaluate_seconds": acc["report"]["seconds"], "stats": rec["engine"].stats,
            "gpu_calls": rec["gpu"], "summary": acc["summary"]}


# ---- cheap switches -------------------------------------------------------------------------------------------------

def cmd_switch(a) -> dict:
    e, frames, rows = setup(a.n_photos)
    tw, det = e.tower, e.detector
    items = tower_inputs(e, frames, rows, a.crops)
    out: dict = {"what": a.what}
    if a.what == "infer":
        def inf(fn):
            def g(xs):
                with torch.inference_mode():
                    return fn(xs)
            return g
        conds = {"det_plain": (det, frames, 8), "det_infer": (inf(det), frames, 8),
                 "tower_plain": (tw, items, 32), "tower_infer": (inf(tw), items, 32),
                 "aes_plain": (tw.aesthetic, frames, 8), "aes_infer": (inf(tw.aesthetic), frames, 8)}
    else:
        target = tw if a.what == "compile-tower" else det
        plain_fn = (tw, items, 32) if a.what == "compile-tower" else (det, frames, 8)
        orig = target.model
        t = time.perf_counter()
        try:
            comp = torch.compile(orig)
            target.model = comp
            if a.what == "compile-tower":                     # the block-15 hook lives on the original module
                pass
            plain_fn[0](plain_fn[1][:plain_fn[2]])
            sync()
        except Exception as ex:  # noqa: BLE001
            target.model = orig
            out["error"] = f"{type(ex).__name__}: {str(ex)[:2000]}"
            out["compile_s"] = round(time.perf_counter() - t, 1)
            log(f"INFO compile failed: {out['error'][:500]}")
            return out
        out["compile_s"] = round(time.perf_counter() - t, 1)
        log(f"INFO compiled in {out['compile_s']} s")

        def using(model):
            def g(xs):
                target.model = model
                try:
                    return plain_fn[0](xs)
                finally:
                    target.model = orig
            return g
        conds = {"plain": (using(orig), plain_fn[1], plain_fn[2]), "compiled": (using(comp), plain_fn[1], plain_fn[2])}
    names = list(conds)
    for k in names:
        fn, xs, bs = conds[k]
        fn(xs[:bs])
    outs, R = {}, {k: [] for k in names}
    for r in range(a.repeat):
        log(f"INFO round {r} pgrep: {busy()!r}")
        for k in (names if r % 2 == 0 else names[::-1]):
            fn, xs, bs = conds[k]
            t, y = timed(fn, xs, bs)
            R[k].append(1000 * t / len(xs))
            outs.setdefault(k, y)
    pairs = [(x, x.replace("plain", "infer")) for x in names if "plain" in x and x.replace("plain", "infer") in conds] \
        or [("plain", "compiled")]
    out["passes_ms_per_item"] = {k: stats(v) for k, v in R.items()}
    out["identical"] = {f"{p}={q}": outs[p] == outs[q] for p, q in pairs}
    if a.what == "compile-det":                         # how far apart: box counts, largest score / coordinate change
        p, q = outs["plain"], outs["compiled"]
        same_n = sum(len(x) == len(y) for x, y in zip(p, q))
        d = [max([abs(s - t)] + [abs(u - v) for u, v in zip(bx, by)]) for x, y in zip(p, q) if len(x) == len(y)
             for (s, bx), (t, by) in zip(x, y)]
        out["det_diff"] = {"photos": len(p), "same_box_count": same_n, "max_abs_diff": max(d) if d else None,
                           "median_abs_diff": float(np.median(d)) if d else None}
    elif a.what == "compile-tower":
        p, q = outs["plain"], outs["compiled"]
        out["tower_diff"] = {"crops": len(p), "same_top1": sum(x["top5"][0]["sci"] == y["top5"][0]["sci"] for x, y in zip(p, q)),
                             "same_level": sum(x["level"] == y["level"] for x, y in zip(p, q)),
                             "max_cos_max_diff": max(abs(x["max_cos"] - y["max_cos"]) for x, y in zip(p, q)),
                             "p_fly_max_diff": max(abs(x["p_fly"] - y["p_fly"]) for x, y in zip(p, q)),
                             "beak_max_diff_px": max(abs(u - v) for x, y in zip(p, q) for u, v in zip(x["beak"], y["beak"]))}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["det", "tower", "pipe", "switch"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-photos", type=int, default=64)
    ap.add_argument("--crops", type=int, default=128)
    ap.add_argument("--repeat", type=int, default=5)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--what", default="infer")
    a = ap.parse_args()
    res = {"det": cmd_det, "tower": cmd_tower, "pipe": cmd_pipe, "switch": cmd_switch}[a.cmd](a)
    res["meta"] = {"cmd": a.cmd, "args": vars(a), "torch": torch.__version__, "loadavg_end": os.getloadavg()}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for k, v in res.items():                              # compact: median [min-max] per number
        if k == "gpu_calls":
            continue
        if isinstance(v, dict) and all(isinstance(x, dict) and "median" in x for x in v.values()) and v:
            for n, s in v.items():
                log(f"{k:20s} {n:24s} {s['median']:9.3f}  [{s['min']:.3f}-{s['max']:.3f}] n={s['n']}")
        else:
            log(f"{k}: {json.dumps(v, ensure_ascii=False)[:3000]}")


if __name__ == "__main__":
    main()
