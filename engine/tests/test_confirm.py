"""The range rule (confirm.py) and Lightroom variant pairing."""
import numpy as np
import pytest

from birdcm import confirm, models


def look(names, ps, level="species", genus_p=0.99):
    top5 = [{"sci": s, "en": s, "zh": None, "p": p} for s, p in zip(names, ps)]
    gen = names[0].split(" ")[0]
    return {"top5": top5, "level": level, "label": top5[0] if level == "species" else None,
            "genus": {"sci": gen + " sp.", "en": None, "zh": None, "p": genus_p},
            "visual": top5[0], "_ids": list(range(len(names)))}


def test_expected_somewhere_but_not_over_most_of_the_place_is_flagged():
    lk = confirm.decide(look(["Tyrannus melancholicus", "Tyrannus couchii"], [0.99, 0.01]), np.array([0.15, 0.002]), np.array([0.016, 0.0]))
    assert lk["level"] == "species" and lk["check"] == "rare" and "override" not in lk


def test_expected_over_the_place_is_plain():
    lk = confirm.decide(look(["A b", "A c"], [0.99, 0.01]), np.array([0.5, 0.5]), np.array([0.2, 0.2]))
    assert lk["level"] == "species" and "check" not in lk


def test_not_expected_anywhere_is_not_confirmed_and_says_why_without_reordering():
    lk = confirm.decide(look(["Haliaeetus albicilla", "Haliaeetus leucocephalus"], [0.998, 0.002]),
                        np.array([0.0, 0.6]), np.array([0.0, 0.4]))
    assert lk["level"] == "genus" and lk["label"]["sci"] == "Haliaeetus sp."
    assert [c["sci"] for c in lk["top5"]] == ["Haliaeetus albicilla", "Haliaeetus leucocephalus"]   # order kept
    assert lk["override"]["visual"]["sci"] == "Haliaeetus albicilla" and lk["override"]["local"]["sci"] == "Haliaeetus leucocephalus"


def test_unmapped_species_is_prior_unknown_not_absent():
    """Codex C2: a species the geo model does not list (NaN) is not vetoed as "not here"."""
    lk = confirm.decide(look(["Anas laysanensis", "Anas platyrhynchos"], [0.97, 0.02]), np.array([np.nan, 0.6]), np.array([np.nan, 0.5]))
    assert lk["level"] == "species" and lk["prior"] == {"unknown": True} and "override" not in lk and "check" not in lk


try:
    _P = models.paths()
except FileNotFoundError:
    _P = None


@pytest.mark.skipif(_P is None or "geo" not in (_P or {}), reason="geo model not installed")
def test_california_november_real_prior():
    """Regression: the impossible names seen on a California batch stay unconfirmed; a Tropical Kingbird (a scarce
    but regular autumn visitor on the coast) stays a species with the flag, even with the region's centroid in the
    Sierra Nevada."""
    from birdcm import geo
    sci = [str(s) for s in np.load(_P["names"])["scientific"]]
    g = geo.Geo(str(_P["geo"]), sci)
    wide, typical = g.spread(37.2, -119.5, "2026-11-14T10:00:00", "region", "美国 · 加利福尼亚州")
    for bad in ("Xenopsaris albinucha", "Pelecanus philippensis", "Gelochelidon macrotarsa", "Agelasticus thilius",
                "Toxostoma cinereum"):
        i = sci.index(bad)
        lk = look([bad, "Zz zz"], [0.97, 0.01])
        lk["_ids"] = [i, 0]
        assert confirm.decide(lk, wide, typical)["level"] != "species", bad
    i = sci.index("Tyrannus melancholicus")
    lk = look(["Tyrannus melancholicus", "Tyrannus couchii"], [1.0, 0.0])
    lk["_ids"] = [i, sci.index("Tyrannus couchii")]
    out = confirm.decide(lk, wide, typical)
    assert out["level"] == "species" and out["check"] == "rare"
    # a point on the coast (the Bay Area): the geo model expects it there in November, so confirmed without the flag
    wide, typical = g.spread(37.32, -122.02, "2026-11-14T10:00:00", "device")
    lk = look(["Tyrannus melancholicus", "Tyrannus couchii"], [1.0, 0.0])
    lk["_ids"] = [i, sci.index("Tyrannus couchii")]
    out = confirm.decide(lk, wide, typical)
    assert out["level"] == "species" and "check" not in out


def test_lightroom_variants_pair_with_their_raw(tmp_path):
    from birdcm.decode import pair_variants
    names = ["A1.ARW", "A1-Enhanced-NR.dng", "A2.ARW", "A2-HDR.dng", "B3-Enhanced-NR.dng", "C4.dng", "C4-Enhanced.dng"]
    ps = [tmp_path / n for n in names]
    for p in ps:
        p.write_bytes(b"x")
    shots, var = pair_variants(ps)
    assert [p.name for p in shots] == ["A1.ARW", "A2.ARW", "A2-HDR.dng", "B3-Enhanced-NR.dng", "C4.dng"]
    assert var == {str(tmp_path / "A1.ARW"): [str(tmp_path / "A1-Enhanced-NR.dng")], str(tmp_path / "C4.dng"): [str(tmp_path / "C4-Enhanced.dng")]}
    ex = {str(tmp_path / "A1.ARW"): {"taken_at": "2026-11-14T10:00:00.12", "camera": "X"},
          str(tmp_path / "A1-Enhanced-NR.dng"): {"taken_at": "2026-11-14T10:00:00", "camera": "X"},
          str(tmp_path / "C4.dng"): {"taken_at": "2026-11-14T10:00:00", "camera": "X"},
          str(tmp_path / "C4-Enhanced.dng"): {"taken_at": "2026-11-14T11:00:00", "camera": "X"}}       # another shot
    shots, var = pair_variants(ps, lambda paths: ex)
    assert list(var) == [str(tmp_path / "A1.ARW")] and tmp_path / "C4-Enhanced.dng" in shots


def test_variants_are_stored_on_the_shot(tmp_path):
    from birdcm.store import Store
    st = Store(tmp_path / "t.db")
    sid = st.create_scan(str(tmp_path), False, None, {}, "fp", [("/x/A1.ARW", 1, 1), ("/x/A2.ARW", 1, 1)], {"/x/A1.ARW": ["/x/A1-Enhanced-NR.dng"]})
    ph = {p["file"]: p for p in st.snapshot(sid)["photos"]}
    assert ph["A1.ARW"]["variants"] == ["/x/A1-Enhanced-NR.dng"] and ph["A2.ARW"]["variants"] == [] and len(ph) == 2


def test_a_variant_that_is_another_shot_becomes_its_own_photo(tmp_path):
    """Codex P4: pairing is by name at once; the EXIF check runs afterwards and un-pairs a wrong one."""
    from birdcm.store import Store
    (tmp_path / "A1-Enhanced-NR.dng").write_bytes(b"x")
    st = Store(tmp_path / "t.db")
    main, var = str(tmp_path / "A1.ARW"), str(tmp_path / "A1-Enhanced-NR.dng")
    sid = st.create_scan(str(tmp_path), False, None, {}, "fp", [(main, 1, 1)], {main: [var]})
    st.set_state(sid, "completed")
    st.unpair(sid, [(main, var)])
    ph = {p["file"]: p for p in st.snapshot(sid)["photos"]}
    assert ph["A1.ARW"]["variants"] == [] and ph["A1-Enhanced-NR.dng"]["state"] == "queued" and st.state(sid) == "queued"



def test_a_congener_the_place_expects_more_is_named_for_checking():
    """Owner's terns: picture says Royal 0.86 / Elegant 0.14; at a Bay shore point Elegant's prior is 3x Royal's."""
    lk = confirm.decide(look(["Thalasseus maximus", "Thalasseus elegans"], [0.97, 0.03]), np.array([0.108, 0.358]), np.array([0.099, 0.299]))
    assert lk["level"] == "species" and lk["closer"]["sci"] == "Thalasseus elegans"
    lk = confirm.decide(look(["Thalasseus maximus", "Thalasseus elegans"], [0.97, 0.03]), np.array([0.49, 0.35]), np.array([0.3, 0.3]))
    assert "closer" not in lk


def test_genus_with_one_congener_here_names_it():
    """Scan 31 (Bay Area, December): Tyto sp. split 0.45 / 0.31 / 0.24 between Western, Eastern and American Barn Owl;
    with the split species' priors corrected only American is here (0.0074): it is named, at the genus's p."""
    lk = confirm.decide(look(["Tyto alba", "Tyto javanica", "Tyto furcata", "Tyto deroepstorffi"], [0.45, 0.31, 0.24, 0.001],
                             level="genus", genus_p=1.0), np.array([0.0, 0.0, 0.0074, 0.0]), np.array([0.0, 0.0, 0.006, 0.0]))
    assert lk["level"] == "species" and lk["label"]["sci"] == "Tyto furcata" and lk["label"]["p"] == 1.0
    assert lk["only_local"]["from"]["sci"] == "Tyto alba" and "check" not in lk
    lk = confirm.decide(look(["Circus cinereus", "Circus hudsonius", "Circus cyaneus"], [0.55, 0.43, 0.02], level="genus", genus_p=1.0),
                        np.array([0.0002, 0.99, 0.0003]), np.array([0.0, 0.98, 0.0]))
    assert lk["level"] == "species" and lk["label"]["sci"] == "Circus hudsonius" and "check" not in lk


def test_genus_with_several_congeners_here_stays_genus():
    lk = confirm.decide(look(["Zonotrichia atricapilla", "Zonotrichia leucophrys"], [0.6, 0.4], level="genus", genus_p=1.0),
                        np.array([0.6, 0.7]), np.array([0.5, 0.6]))
    assert lk["level"] == "genus" and "only_local" not in lk


def test_only_local_needs_evidence_and_keeps_the_veto():
    w = np.array([0.0, 0.5])
    # the local congener at ~0 % in the top five is not enough
    assert confirm.decide(look(["A b", "A c"], [0.99, 0.005], level="genus"), w, w)["level"] == "genus"
    # an unmapped congener might be the one here
    assert confirm.decide(look(["A b", "A c", "A d"], [0.6, 0.3, 0.1], level="genus"), np.array([0.0, 0.5, np.nan]), w)["level"] == "genus"
    # torn between congeners and the only one here is first (prior < EPS): it is named
    lk = confirm.decide(look(["Tyto furcata", "Tyto alba", "Tyto javanica"], [0.5, 0.3, 0.2], genus_p=1.0),
                        np.array([0.0074, 0.0, 0.0]), np.array([0.006, 0.0, 0.0]))
    assert lk["level"] == "species" and lk["label"]["sci"] == "Tyto furcata" and lk["override"]["visual"]["sci"] == "Tyto furcata"
    # a lone name set aside by the range rule (0.001 <= prior < EPS) is not brought back as the only one here
    lk = confirm.decide(look(["Zonotrichia capensis", "Passerella iliaca"], [0.95, 0.03], genus_p=0.95), np.array([0.0028, 0.5]), w)
    assert lk["level"] == "genus" and "only_local" not in lk


def test_no_place_changes_nothing():
    lk = look(["Tyto alba", "Tyto furcata"], [0.6, 0.4], level="genus", genus_p=1.0)
    assert confirm.decide(lk, None, None)["level"] == "genus" and "only_local" not in lk


@pytest.mark.skipif(_P is None or "geo" not in (_P or {}), reason="geo model not installed")
def test_split_species_without_their_own_prior_are_absent_where_the_rarity_table_says_so():
    """Engine._place: Western / Eastern Barn Owl (shared label, no label) are 0 in California in December, American
    keeps the shared value; with no table the priors are as before."""
    import types
    from birdcm import geo, pipeline, rarity
    rarity._table.clear()                  # an earlier test may have opened (or missed) the table under its own cache dir
    t = rarity.table()
    if t is None or not t.is_global:
        pytest.skip("global rarity table not installed")
    sci = [str(s) for s in np.load(_P["names"])["scientific"]]
    e = pipeline.Engine.__new__(pipeline.Engine)
    e.geo, e.tower, e.rarity = geo.Geo(str(_P["geo"]), sci), types.SimpleNamespace(sci=sci), t
    at = {"gps": [37.5473, -122.08952], "taken_at": "2026-12-19T09:02:09"}
    w = e._place(at, None)
    a, j, f = (sci.index(s) for s in ("Tyto alba", "Tyto javanica", "Tyto furcata"))
    assert w["wide"][a] == 0 and w["wide"][j] == 0 and w["p_geo"][j] == 0 and w["wide"][f] > 0.001
    w = e._place({**at, "taken_at": "2026-02-10T09:00:00"}, None)                  # Western has some records in February
    assert w["wide"][a] == 0 and w["wide"][f] > 0.001
    w = e._place({"gps": [23.1, 113.3], "taken_at": "2026-11-10T09:00:00"}, None)     # Guangdong: Eastern is the one there
    assert np.isnan(w["wide"][j]) and w["p_geo"][j] == geo.UNKNOWN_PRIOR
    e.rarity = None
    w = e._place(at, None)
    assert w["wide"][a] == w["wide"][f] and np.isnan(w["wide"][j]) and w["p_geo"][j] == geo.UNKNOWN_PRIOR
