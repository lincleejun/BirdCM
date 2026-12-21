"""Canon / Nikon / Fujifilm / Panasonic / Olympus RAWs: decoding and each brand's AF point.

The first tests need nothing. The rest use real sample RAWs (raw.pixls.us, CC0; sources and sha256 in each brand
folder's SOURCES.md), which are not in the repository: set BIRDCM_RAW_SAMPLES to their folder (default: raw-samples
beside the checkout). Without them those tests skip.

How the expected focus points were checked (2026-12-20): for each sample the point was drawn on the upright embedded
JPEG next to the wrong alternatives (y flipped, x flipped, the other 90-degree rotation) and the local edge variance
compared, and the pictures looked at. Ratio = edge variance there / the image's median tile.
- Canon CR3: R10 portrait 255 vs <= 3.1 at every alternative (the in-focus ear): sign of x and y and the rotation.
  R5 landscape 6.2 vs 2.0 y-flipped (x-flipped 17.8: a textured potato, not discriminating).
- Canon CR2: 77D landscape 9.5 vs 0.4 / 1.6 (in-focus flowers): same sign as CR3. The only CR2 portraits found
  (350D) use the centre point, so CR2 rotation rests on the shared mapping and the CR3 portrait.
- Nikon: Z 6 landscape 96 vs 3.7 y-flipped (y only; the point is centred in x). Z 30 portrait: 1.2 vs 0.7-1.2,
  NOT discriminated numerically; by eye the point sits on the eye-like logo the camera's animal detection picked.
- Fujifilm: X-H2 portrait 29 vs 2.9 (in-focus flower), X100VI portrait 3.3 vs <= 1.8; landscapes (X-Pro3, X-S20) are
  deep-focus scenes that do not discriminate. The FocusPixel frame (embedded JPEG size) also matches the centre
  default of many bodies (2208 1472 on 4416 x 2944, 960 640 on 1920 x 1280)."""
import os
from pathlib import Path

import pytest

from birdcm import decode, geometry

ROOT = Path(os.environ.get("BIRDCM_RAW_SAMPLES") or Path(__file__).resolve().parents[3] / "raw-samples")


def test_af_point_per_brand():
    canon = {"SourceFile": "/p/a.CR3", "Make": "Canon", "FocusMode": "One-shot AF", "AFImageWidth": 6000, "AFImageHeight": 4000,
             "AFAreaXPositions": "749 0 0", "AFAreaYPositions": "640 0 0", "AFPointsInFocus": 0}
    assert decode.af_point(canon) == (6000, 4000, 3749, 1360)                  # centre-relative, y up
    assert decode.af_point({**canon, "AFPointsInFocus": "0,1"}) == (6000, 4000, 3374.5, 1680)     # mean of points
    assert decode.af_point({**canon, "AFPointsInFocus": "(none)"}) is None
    assert decode.af_point({**canon, "FocusMode": "Manual Focus (3)"}) is None
    nikon = {"SourceFile": "/p/a.NEF", "Make": "NIKON CORPORATION", "AFImageWidth": 6048, "AFImageHeight": 4024, "AFAreaXPosition": 3024, "AFAreaYPosition": 1160}
    assert decode.af_point(nikon) == (6048, 4024, 3024, 1160)
    assert decode.af_point({**nikon, "AFAreaXPosition": 0, "AFAreaYPosition": 0}) is None     # Z 8 with no point
    assert decode.af_point({"SourceFile": "/p/a.NEF", "Make": "NIKON CORPORATION", "PrimaryAFPoint": "Center"}) is None  # DSLR viewfinder AF
    fuji = {"SourceFile": "/p/a.RAF", "Make": "FUJIFILM", "FocusMode": "Auto", "FocusPixel": "1592 1472", "ImageWidth": 4416, "ImageHeight": 2944}
    assert decode.af_point(fuji) == (4416, 2944, 1592, 1472)
    assert decode.af_point({**fuji, "FocusMode": "Manual"}) is None
    assert decode.af_point({"SourceFile": "/p/a.RW2", "Make": "Panasonic"}) is None
    for jpeg in ("/p/a.JPG", "/p/a.dng"):                                      # camera JPEG / converted DNG: not read
        assert decode.af_point({**canon, "SourceFile": jpeg}) is None and decode.af_point({**fuji, "SourceFile": jpeg}) is None
    # a brand's centre point is real; Sony's centre is exiftool's "no focus location"
    assert geometry.focus_point((6000, 4000, 3000, 2000), 1) == (0.5, 0.5)
    assert geometry.focus_point("6000 4000 3000 2000", 1) is None


# file -> expected normalised upright focus point (None: manual focus, viewfinder AF without coordinates, or a brand
# whose AF fields are not read)
FOCUS = {
    "canon/r5-landscape.CR3": (0.5569, 0.4085),
    "canon/r10-portrait.CR3": (0.3400, 0.3752),
    "canon/r6m2-landscape-multipoint.CR3": (0.7346, 0.7223),
    "canon/200dii-bird.CR3": (0.5, 0.5),
    "canon/5div-landscape.CR2": (0.5, 0.5),
    "canon/7d-landscape.CR2": (0.5, 0.6137),
    "canon/350d-portrait.CR2": (0.5, 0.5),
    "canon/77d-landscape.CR2": (0.3826, 0.3441),
    "canon/g15-bird.CR2": (0.5, 0.5),
    "nikon/z6-landscape.NEF": (0.5, 0.2883),
    "nikon/z9-landscape.NEF": (0.5941, 0.4471),
    "nikon/z30-portrait.NEF": (0.4690, 0.3218),
    "nikon/d5000-bird.NEF": None,
    "nikon/df-portrait-manual.NEF": None,
    "fujifilm/xpro3-landscape.RAF": (0.5349, 0.4474),
    "fujifilm/xs20-landscape.RAF": (0.2853, 0.4154),
    "fujifilm/xh2-portrait.RAF": (0.5, 0.3605),
    "fujifilm/x100vi-portrait.RAF": (0.2904, 0.4307),
    "panasonic/s1rm2-portrait-manual.RW2": None,
    "olympus/xz10-portrait.ORF": None,
}
HAVE = [k for k in FOCUS if (ROOT / k).is_file()]
need = pytest.mark.skipif(not HAVE, reason=f"RAW samples not found in {ROOT} (BIRDCM_RAW_SAMPLES)")


@need
def test_listed_and_decoded():
    assert {str(p.relative_to(ROOT)) for d in {ROOT / k.split("/")[0] for k in HAVE} for p in decode.list_photos(d)} >= set(HAVE)
    for k in HAVE:
        im, w, h, o, src = decode.load_upright(ROOT / k)
        assert ("portrait" in k) == (h > w) and o in (1, 6, 8), k
        assert abs(im.width / im.height - w / h) < 0.01 and max(im.size) >= 1024, k
        assert src in ("embedded", "half"), k


@need
def test_focus_points_land_where_checked():
    et = decode.ExifTool()
    try:
        ex = et.read([str(ROOT / k) for k in HAVE])
    finally:
        et.close()
    for k in HAVE:
        e = ex[str(ROOT / k)]
        got = geometry.focus_point(e["focus_raw"], e["orientation"])
        want = FOCUS[k]
        assert (got is None) == (want is None) and (got is None or got == pytest.approx(want, abs=0.002)), (k, got)


BIRDS = {"canon/200dii-bird.CR3": "Halcyon smyrnensis", "canon/g15-bird.CR2": "Larus marinus",
         "nikon/d5000-bird.NEF": "Trichoglossus haematodus"}


@pytest.mark.skipif(not all((ROOT / k).is_file() for k in BIRDS), reason="bird RAW samples not here")
def test_birds_get_detection_species_and_sharpness():
    from birdcm import models
    try:
        models.paths()
    except FileNotFoundError:
        pytest.skip("model files not installed (birdcm models fetch)")
    from birdcm.pipeline import Engine
    e = Engine(workers=1)
    try:
        for k, sci in BIRDS.items():
            r = e.identify(str(ROOT / k))
            assert r["boxes"] and r["subject"] is not None, k
            assert r["species"]["label"]["sci"] == sci, (k, r["species"])
            assert r["sharpness"] is not None, k
    finally:
        e.close()
