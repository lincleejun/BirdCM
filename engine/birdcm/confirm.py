"""Whether a species can be confirmed where and when the photo was taken, from the location prior read over the
place's uncertainty (geo.Geo.spread: a chosen region's whole lattice, a point's neighbourhood, +-3 weeks).

Per look (one box), after the tower, on the posterior's first name:
- expected somewhere in the place this season (max prior >= EPS): the naming rule decides; when it does not live
  over most of the place (median prior < TAU) a confirmed species is flagged "rare" (可能的稀有记录, 请核对):
  scarce here, but possible. On the evaluation set this flag fell on 2 of 935 confirmed photos, both wrong.
- not expected anywhere in the place this season (max prior < EPS): not confirmed (genus or 不确定); the look says
  why ("override": the picture's first name, and a congener that does live here when the top five has one).
  Strong visual evidence does not rescue it: on the evaluation set a visual top-1 >= 0.80 against a prior < EPS was
  right 0 times in 31 (docs/eval.md), so there is no such exception.
- genus level, and of the genus's names in the top five exactly one can be here (prior >= OCCUR): that species, at the
  genus's p ("only_local"; docs/deviations.md 90).
Candidates keep the posterior's order; nothing is moved to the top. Burst agreement comes afterwards (stars.consensus,
then stars.neighbours across bursts).
"""
from __future__ import annotations

from birdcm.tower import level_of

EPS = 0.01          # prior below this: not expected (gardener's range EPS)
LOOK_P, LOOK_RATIO = 0.01, 2.0   # a congener in the top five at >= 1 % whose prior here is >= 2x the first name's: "请核对"
TAU = 0.05          # prior at least this: the species "lives here" (a congener to suggest; the median for the flag)
OCCUR = 0.001       # prior at least this: a congener "can be here" when the genus is sure and the place picks the species
#                     (BirdNET reads 0.0074 for the barn owl in the Bay Area in winter; foreign congeners read <= 0.0004)


def decide(look: dict, wide, typical) -> dict:
    """look: the tower's output for one box (mutated and returned). wide / typical: the place's max / median prior,
    aligned with the names; None = no place."""
    ids = look.pop("_ids", None)
    if ids is None or wide is None:
        return look
    i = ids[0]
    if wide[i] != wide[i]:                          # NaN: the geo model does not list this species (prior unknown)
        look["prior"] = {"unknown": True}
        return look
    look["prior"] = {"max": round(float(wide[i]), 4), "median": round(float(typical[i]), 4)}
    if wide[i] >= EPS:
        if look["level"] == "species" and typical[i] < TAU:
            look["check"] = "rare"
        if look["level"] == "species":                    # a look-alike congener the place expects more (Royal vs Elegant Tern)
            gen = look["top5"][0]["sci"].split(" ")[0]
            near = next((c for c, j in zip(look["top5"][1:], ids[1:]) if c["sci"].split(" ")[0] == gen and c["p"] >= LOOK_P
                         and wide[j] == wide[j] and wide[j] >= LOOK_RATIO * wide[i]), None)
            if near:
                look["closer"] = near
        return _only_local(look, ids, wide, typical)
    gen = look["top5"][0]["sci"].split(" ")[0]
    local = next((c for c, j in zip(look["top5"][1:], ids[1:]) if c["sci"].split(" ")[0] == gen and wide[j] >= TAU), None)  # NaN: no
    look["override"] = {"why": "range", "visual": look["top5"][0], "local": local}
    if look["level"] == "species":
        g = look["genus"]
        look["level"] = level_of(0.0, 0.0, g["p"])
        look["label"] = g if look["level"] == "genus" else None
    return _only_local(look, ids, wide, typical)


def _only_local(look: dict, ids, wide, typical) -> dict:
    """Genus level, and of that genus's names in the top five exactly one can be here (prior >= OCCUR), none unknown,
    at >= LOOK_P and, if it is the first name the range rule set aside, with another of the genus >= LOOK_P too
    (a lone foreign-looking name stays vetoed): the bird is that one (Tyto sp. in California -> American Barn Owl, Circus sp. -> Northern Harrier). Its p is the
    genus's (sure of the genus, the place settles the species); "only_local" says so. Two or more possible: genus stays."""
    if look["level"] != "genus":
        return look
    gen = look["genus"]["sci"].removesuffix(" sp.")
    mine = [(c, j) for c, j in zip(look["top5"], ids) if c["sci"].split(" ")[0] == gen]
    if any(wide[j] != wide[j] for _, j in mine):           # an unmapped congener: it might be the one here
        return look
    here = [(c, j) for c, j in mine if wide[j] >= OCCUR]
    if len(here) != 1:
        return look
    c, j = here[0]
    torn = sum(x["p"] >= LOOK_P for x, _ in mine) >= 2     # the picture weighs two or more of the genus's names
    if c["p"] < LOOK_P or (j == ids[0] and wide[j] < EPS and not torn):   # ~0 %, or a lone name the range rule set aside
        return look
    look.update(level="species", label={**c, "p": look["genus"]["p"]}, only_local={"from": look["top5"][0], "prior": round(float(wide[j]), 4)})
    look.pop("check", None)     # not "本地少见": on the evaluation set all 7 such flags fell on right answers (BirdNET reads
    return look                 # 0.006 for barn owls in the Bay Area); the only_local note already says the place decided
