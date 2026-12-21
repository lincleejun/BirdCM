"""Model manifest (models.toml): find each file, check its sha256, download what is missing."""
from __future__ import annotations

import hashlib
import json
import os
import tomllib
from pathlib import Path

from birdcm import config
from birdcm.i18n import R, t

# ponytail: manifest found next to the source checkout; ship it as package data when there is a wheel release.
MANIFEST = Path(os.environ.get("BIRDCM_MANIFEST") or Path(__file__).resolve().parents[2] / "models.toml")


def manifest() -> dict:
    return tomllib.loads(MANIFEST.read_text())


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 22):
            h.update(chunk)
    return h.hexdigest()


def _verified(path: Path, entry: dict) -> bool:
    """sha256 once per (path, size, mtime); the result is remembered in the cache dir so a start-up check of
    0.8 GB of models does not re-hash every time."""
    st = path.stat()
    if st.st_size != entry["bytes"]:
        return False
    if _memo().get(f"{path}|{st.st_size}|{st.st_mtime_ns}") == entry["sha256"]:
        return True
    ok = _sha256(path) == entry["sha256"]
    if ok:
        remember(path, entry["sha256"])
    return ok


def _memo() -> dict:
    try:
        return json.loads((config.cache_dir() / "verified.json").read_text())
    except (OSError, ValueError):
        return {}


def remember(path: Path, sha256: str) -> None:
    """A file whose sha256 was just checked (a download hashes as it writes): the next start does not hash it again."""
    st = path.stat()
    seen = {**_memo(), f"{path}|{st.st_size}|{st.st_mtime_ns}": sha256}
    memo = config.cache_dir() / "verified.json"
    memo.parent.mkdir(parents=True, exist_ok=True)
    memo.write_text(json.dumps(seen))


def locate(entry: dict) -> Path | None:
    for d in config.model_dirs():
        p = d / entry["name"]
        if p.is_file() and _verified(p, entry):
            return p
    return None


# How to get the model files, for both ways of running (Codex note: "uv run" means nothing to the packaged app's users)
FETCH_HINT = "models.fetch_hint"           # i18n key

# What the app does without an optional file (models.toml optional = true).
OPTIONAL_EFFECT = {"clear": "models.effect_clear", "aesthetic": "models.effect_aesthetic",     # i18n keys: effect(role)
                   "rarity": "models.effect_rarity", "rarity-global": "models.effect_rarity_global"}


def effect(role: str) -> str:
    return t(OPTIONAL_EFFECT[role]) if role in OPTIONAL_EFFECT else ""


def replaced(e: dict, have: set[str]) -> bool:
    """An entry that is not here but whose role another installed file fills (two tables for one role, e.g. the open
    global rarity table and the unfiltered one), or the US / CA / CN table once a global one is here: nothing to fetch,
    nothing missing."""
    r = e.get("role")
    return bool(r) and (r in have or (r == "rarity" and "rarity-global" in have))


def status() -> dict:
    """{"ready": bool (every required file is here), "files": [{name, role, path|None, optional, released}],
    "missing": [required names], "optional_missing": [{name, role, released, effect}], "fetch": command}"""
    files = [{"name": e["name"], "role": e["role"], "path": str(p) if (p := locate(e)) else None,
              "optional": bool(e.get("optional")), "released": e.get("released", True)} for e in manifest()["file"]]
    missing = [f["name"] for f in files if not f["path"] and not f["optional"]]
    have = {f["role"] for f in files if f["path"]}
    opt = [{"name": f["name"], "role": f["role"], "released": f["released"], "effect": effect(f["role"])}
           for f in files if not f["path"] and f["optional"] and not replaced(f, have)]
    return {"ready": not missing, "files": files, "missing": missing, "optional_missing": opt, "fetch": "birdcm models fetch",
            "fetch_hint": t(FETCH_HINT)}


def paths() -> dict[str, Path]:
    """role -> verified path for every file that is here; raises with the fetch command when a REQUIRED one is missing
    (an optional one is simply absent from the result)."""
    out, missing = {}, []
    for e in manifest()["file"]:
        p = locate(e)
        if p is None:
            if not e.get("optional"):
                missing.append(e["name"])
        else:
            out.setdefault(e["role"], p)               # two files for one role: the first in models.toml (rarity.table_path)
    if missing:
        e = FileNotFoundError(t("models.missing", names=", ".join(missing), hint=t(FETCH_HINT)))
        e.msg = R("models.missing", names=", ".join(missing), hint=R(FETCH_HINT))     # stored by the queue: i18n.text
        raise e
    return out


def digest() -> str:
    """The models' part of the result fingerprint: which file (sha256) fills which role; an optional file that is not
    here counts as absent, so results made with and without it never mix. An entry marked neutral_when_absent (added
    to the manifest later) leaves the digest as it was while it is absent: adding it must not make every scan stale."""
    roles, filled = [], set()
    for e in manifest()["file"]:
        here = locate(e)
        if e["role"] in filled or (e.get("neutral_when_absent") and not here):
            continue                                   # a role's second file (the first one here is used) or neutral
        if here:
            filled.add(e["role"])
        roles.append((e["role"], e["sha256"] if not e.get("optional") or here else "absent"))
    roles = sorted(set(roles) - {(r, "absent") for r in filled})
    return hashlib.sha256(json.dumps(roles).encode()).hexdigest()[:16]


def fetch(log=print) -> int:
    """`birdcm models fetch`: the app's download (admin.models_fetch: resumable .part, sha256, one fetch at a time under
    its lock), reported as lines. Returns the number of failures."""
    from birdcm import admin
    started = set()

    def emit(o: dict) -> None:
        n, st = o.get("file"), o.get("state")
        if o.get("finished"):
            if o.get("error"):
                log(f"FAILED   {o['error']}")
        elif st == "present":
            log(f"ok       {n}")
        elif st == "not_released":
            e = next((e for e in manifest()["file"] if e["name"] == n), {"role": ""})
            log(f"skip {n}: {t('models.skip_unreleased', effect=effect(e['role']))}")
        elif st == "superseded":
            log(f"skip     {n}")
        elif st == "failed":
            log(f"FAILED   {n}: {o.get('error')}")
        elif n and n not in started:
            started.add(n)
            log(f"download {n} ({o['total'] / 1e6:.0f} MB, {o['done'] / 1e6:.0f} MB already here)")
    return admin.models_fetch(emit)
