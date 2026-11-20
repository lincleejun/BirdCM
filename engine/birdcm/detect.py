"""Find birds: OWLv2 base/16 ensemble, weights from the int8 file, one fixed prompt "a bird".

No Hugging Face download at run time: the model's config.json (revision cfd3195ba4ea9592eec887ded089f4c08eff231d)
is defaults plus the values below, the prompt is pre-tokenised, and the image preprocessing (pad to a square of
the long side with grey 0.5, resize to 960, CLIP mean/std) runs here on the device. Checked against
Owlv2Processor in tests/test_models_smoke.py.
"""
from __future__ import annotations

import os

import numpy as np
import torch
from safetensors.torch import load_file

from birdcm.geometry import dedupe

SIDE = 960
MEAN, STD = (0.48145466, 0.4578275, 0.40821073), (0.26862954, 0.26130258, 0.27577711)
PROMPT_IDS = [49406, 320, 3329, 49407] + [0] * 12          # CLIP tokens of "a bird", padded to 16
FLOOR, SECOND, SECOND_TOP, SAME = 0.3, 0.1, 3, 0.5          # gardener's bird vocabulary floor and its second pass
GRID = SIDE // 16                                           # 60 x 60 patches
# Experiment E010 (off unless BIRDCM_DET_CROP=1): drop the patch rows / columns that are only the grey padding. The
# image sits top / left of the padded square, so a landscape keeps its first r rows, a portrait its first c columns,
# r = ceil(60 * short / long) rounded up to a tier; position encodings and box_bias are the 60 x 60 tables' own rows
# for the kept patches (no interpolation), so boxes stay in padded-square coordinates. Changes the output (the grey
# tokens took part in attention): read into the fingerprint.
CROP = os.environ.get("BIRDCM_DET_CROP") == "1"
TIERS = (40, 45, 50, 55, 60)


def grid(h: int, w: int) -> tuple[int, int]:
    """(rows, columns) of patches kept for an h x w frame."""
    short, long_ = min(h, w), max(h, w)
    need = -(-GRID * short // long_)                        # integer ceil
    t = next(t for t in TIERS if t >= need)
    return (t, GRID) if w > h else (GRID, t) if h > w else (GRID, GRID)


def kept(r: int, c: int, device=None) -> torch.Tensor:
    """Indices (row-major, as the patch embedding flattens) of the top-left r x c patches of the 60 x 60 grid."""
    return torch.arange(GRID * GRID, device=device).view(GRID, GRID)[:r, :c].flatten()


def unpack(raw: dict, dtype: torch.dtype = torch.float32) -> dict:
    """int8 file -> state dict in `dtype` (KEY.q8 * KEY.s8 per row; other floats cast, the rest as stored). The file's
    scales are float16, so int8 x scale is exact in float32 and unpacking straight into float16 rounds once, the same
    as float32 then .half(). Consumes `raw` as it goes, so the file and the result are not both held whole."""
    out = {}
    for k in [k for k in raw if not k.endswith(".s8")]:
        v = raw.pop(k)
        if k.endswith(".q8"):
            s = raw.pop(k[:-3] + ".s8").to(dtype)
            out[k[:-3]] = v.to(dtype) * s.view(-1, *[1] * (v.ndim - 1))
        else:
            out[k] = v.to(dtype) if v.is_floating_point() else v
    return out


class Detector:
    def __init__(self, weights: str, device: str, half: bool = False) -> None:
        from transformers import Owlv2Config, Owlv2ForObjectDetection
        cfg = Owlv2Config(text_config={"model_type": "owlv2_text_model"},
                          vision_config={"image_size": SIDE, "model_type": "owlv2_vision_model", "patch_size": 16},
                          projection_dim=512, logit_scale_init_value=2.6592, initializer_factor=1.0)
        self.dtype = torch.float16 if half else torch.float32
        with torch.device("meta"):              # structure only: the weights are unpacked in their final dtype and assigned
            model = Owlv2ForObjectDetection(cfg)
        model.load_state_dict(unpack(load_file(weights), self.dtype), assign=True)
        for name, b in [(n, b) for n, b in model.named_buffers() if b.is_meta]:   # non-persistent: computed, not stored
            owner, _, leaf = name.rpartition(".")
            if leaf == "position_ids":                                            # stays int64
                value = torch.arange(b.shape[-1]).expand(b.shape)
            elif leaf == "box_bias":                                              # float32 formula, then the model dtype
                value = model.compute_box_bias(model.num_patches_height, model.num_patches_width).to(self.dtype)
            else:
                raise RuntimeError(f"OWLv2 buffer {name} is not in the weights file and has no formula here")
            model.get_submodule(owner).register_buffer(leaf, value, persistent=False)
        self.device, self.model = device, model.to(device).eval()
        self.ids = torch.tensor([PROMPT_IDS], device=device)
        self.mask = (self.ids != 0).long()
        self.mean = torch.tensor(MEAN, device=device).view(1, 3, 1, 1)
        self.std = torch.tensor(STD, device=device).view(1, 3, 1, 1)

    def prepare(self, frames: list[np.ndarray]) -> torch.Tensor:
        out = []
        for f in frames:
            h, w = f.shape[:2]
            x = torch.from_numpy(f).to(self.device).permute(2, 0, 1).float() / 255
            s = max(h, w)
            x = torch.nn.functional.pad(x, (0, s - w, 0, s - h), value=0.5)
            out.append(torch.nn.functional.interpolate(x[None], size=(SIDE, SIDE), mode="bilinear", antialias=True, align_corners=False))
        return ((torch.cat(out) - self.mean) / self.std).to(self.dtype)

    @torch.no_grad()
    def __call__(self, frames: list[np.ndarray]) -> list[list[tuple[float, tuple[float, float, float, float]]]]:
        """Per frame: [(score, normalised (x0, y0, x1, y1))], strongest first, deduplicated."""
        if not frames:
            return []
        b = len(frames)
        if CROP:
            scores, boxes = self._cropped(frames)
        else:
            out = self.model(input_ids=self.ids.expand(b, -1), attention_mask=self.mask.expand(b, -1),
                             pixel_values=self.prepare(frames))
            scores = torch.sigmoid(out.logits.float()[..., 0]).cpu().numpy()    # (b, patches)
            boxes = out.pred_boxes.float().cpu().numpy()                         # cx, cy, w, h in the padded square
        result = []
        for f, sc, bx in zip(frames, scores, boxes):
            h, w = f.shape[:2]
            s = max(h, w)
            keep = np.flatnonzero(sc >= FLOOR)
            if not len(keep):                                                   # nothing sure: the 3 best above 0.1
                keep = [i for i in np.argsort(-sc)[:SECOND_TOP] if sc[i] >= SECOND]
            found = []
            for i in keep:
                cx, cy, bw, bh = (float(v) for v in bx[i] * s)
                x0, y0 = max(0.0, cx - bw / 2) / w, max(0.0, cy - bh / 2) / h
                x1, y1 = min(float(w), cx + bw / 2) / w, min(float(h), cy + bh / 2) / h
                if x1 > x0 and y1 > y0:
                    found.append((float(sc[i]), (x0, y0, x1, y1)))
            result.append(dedupe(found, SAME))
        return result

    def _cropped(self, frames: list[np.ndarray]) -> tuple[list, list]:
        """BIRDCM_DET_CROP: per frame (sigmoid scores, boxes) over its kept patches. Frames are run in groups of one
        grid (never padded to a batch partner's), returned in input order."""
        x = self.prepare(frames)
        groups: dict[tuple[int, int], list[int]] = {}
        for i, f in enumerate(frames):
            groups.setdefault(grid(*f.shape[:2]), []).append(i)
        scores, boxes = [None] * len(frames), [None] * len(frames)
        for (r, c), idx in groups.items():
            lg, bx = self.forward_grid(x[idx, :, :16 * r, :16 * c], r, c)
            sc, bx = torch.sigmoid(lg.float()).cpu().numpy(), bx.float().cpu().numpy()
            for k, i in enumerate(idx):
                scores[i], boxes[i] = sc[k], bx[k]
        return scores, boxes

    def forward_grid(self, x: torch.Tensor, r: int, c: int) -> tuple[torch.Tensor, torch.Tensor]:
        """Owlv2ForObjectDetection's text-query forward (transformers' image_text_embedder, class_predictor,
        box_predictor) on an r x c patch grid cut from the top-left of the 60 x 60 one: (logits (n, r*c), boxes
        (n, r*c, 4)). With r = c = 60 it is the library's own computation."""
        m, n = self.model, len(x)
        v = m.owlv2.vision_model
        e = v.embeddings
        k = kept(r, c, x.device)
        tok = e.patch_embedding(x.to(e.patch_embedding.weight.dtype)).flatten(2).transpose(1, 2)
        tok = torch.cat([e.class_embedding.expand(n, 1, -1), tok], dim=1)
        tok = tok + e.position_embedding(torch.cat([k.new_zeros(1), k + 1]))[None]
        h = v.encoder(inputs_embeds=v.pre_layernorm(tok)).last_hidden_state
        h = v.post_layernorm(h)
        feats = m.layer_norm(h[:, 1:, :] * torch.broadcast_to(h[:, :1, :], h[:, 1:].shape))
        ids, mask = self.ids.expand(n, -1), self.mask.expand(n, -1)
        q = m.owlv2.text_projection(m.owlv2.text_model(input_ids=ids, attention_mask=mask).pooler_output)
        q = (q / torch.linalg.norm(q, ord=2, dim=-1, keepdim=True)).reshape(n, 1, -1)
        logits, _ = m.class_predictor(feats, q, (ids[:, None, 0] > 0))
        boxes = m.sigmoid(m.box_head(feats) + m.box_bias[k])
        return logits[..., 0], boxes
