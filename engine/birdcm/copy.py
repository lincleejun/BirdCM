"""Originals copied into <dest>/<species>/ (the export dialog's 按鸟种复制原片), only when the person asks.

Copies, never moves, never replaces: a file already at the target is left as it is, whether it is the same photo
(counted as already there) or another one with the same name (reported). So running the same export again is safe,
and is also how an interrupted copy is finished. Each photo brings its .xmp sidecar and its Lightroom variants
(-Enhanced-NR.dng ...). The species folder is the English name; a folder already in dest that differs only in case,
hyphens or spaces (Red-Tailed-Hawk for Red-tailed Hawk) is used instead of making a second one.
"""
from __future__ import annotations

import contextlib
import hashlib
import os
import re
import shutil
import tempfile
from pathlib import Path

from birdcm import i18n
from birdcm.ebird import _effective
from birdcm.xmp import sidecar

SKIP_NO_SPECIES = "copy.skip_no_species"   # i18n keys: the counts are keyed by t(reason)
SKIP_MISSING = "copy.skip_missing"
SKIP_NAME = "copy.skip_name"
SKIP_CONFLICT = "copy.skip_conflict"
SKIP_DUP = "copy.skip_dup"
CAMERA_FOLDER = "Camera starred"           # photos starred in the camera that have no species
NAMED = 20                                 # conflicting file names listed in the answer (the rest only counted)


def norm(name: str) -> str:
    return re.sub(r"[\s\-_]+", " ", name).strip().casefold()


def folder_name(p: dict) -> str | None:
    """The species folder: the English name (the person's correction first), else the Latin one; a genus is
    "<Genus> sp". None when there is no species, "" when the name cannot be one folder name."""
    sp = _effective(p)
    if not sp:
        return CAMERA_FOLDER if p.get("camera_stars") and not p.get("star_auto") else None     # 必保 without a species still gets a folder
    lab = sp["label"]
    name = (lab["sci"] if sp["level"] == "genus" else lab.get("en") or lab["sci"]).strip().rstrip(".")
    return "" if not name or name.startswith(".") or any(c in name for c in "/\\:\0\r\n") else name


def same(a: Path, b: Path) -> bool:
    """Is b the same photo as a. Same size and time (copy2 keeps the time; FAT keeps it to 2 s) is taken as the same
    without reading 40 MB twice from a USB disk; same size with another time is decided by the bytes."""
    sa, sb = a.stat(), b.stat()
    if sa.st_size != sb.st_size:
        return False
    if os.path.samestat(sa, sb) or abs(sa.st_mtime - sb.st_mtime) <= 2:
        return True
    def digest(p):
        with open(p, "rb") as f:
            return hashlib.file_digest(f, "sha256").digest()
    return digest(a) == digest(b)


def plan(photos: list[dict], dest: Path) -> dict:
    """-> {todo: [{src, dst, size}], folders: [new folder names], there, skipped: {reason: count}, conflicts: [names]}.
    Reads only."""
    dirs = sorted(e.name for e in os.scandir(dest) if e.is_dir())
    have = {}                                                     # dest's folders by normalised name
    for d in dirs:
        have.setdefault(norm(d), d)
    listing: dict[Path, dict[str, str]] = {}                      # target folder -> {lower name: name}
    claimed: dict[tuple[Path, str], Path] = {}                    # this batch: target -> its source
    side_listing: dict = {}
    todo, folders, skipped, conflicts, there = [], [], {}, [], 0

    def skip(why: str, n: int = 1) -> None:
        skipped[i18n.t(why)] = skipped.get(i18n.t(why), 0) + n

    def state(src: Path, folder: Path) -> str:
        """new | there | conflict | dup, for src going to folder/src.name (names compared without case)."""
        if folder not in listing:
            listing[folder] = {e.name.lower(): e.name for e in os.scandir(folder)} if folder.is_dir() else {}
        key = (folder, src.name.lower())
        if key in claimed:
            return "there" if claimed[key] == src else "dup"
        old = listing[folder].get(src.name.lower())
        if old is None:
            return "new"
        old = folder / old
        return "there" if old.is_file() and not old.is_symlink() and same(src, old) else "conflict"

    for p in photos:
        src = Path(p["path"])
        name = folder_name(p)
        if name is None:
            skip(SKIP_NO_SPECIES)
            continue
        if name == "":
            skip(SKIP_NAME)
            continue
        if not src.is_file():
            skip(SKIP_MISSING)
            continue
        fname = name if name in dirs else have.get(norm(name))    # the exact name first, else one that differs in spelling
        folder = dest / (fname or name)
        first = state(src, folder)
        if first in ("conflict", "dup"):      # another photo has this name there: its sidecar must not get ours
            skip(SKIP_CONFLICT if first == "conflict" else SKIP_DUP)
            conflicts.append(f"{folder.name}/{src.name}")
            continue
        side = sidecar(src, side_listing)
        extra = [x for x in (side, *map(Path, p.get("variants") or [])) if x.is_file() and not x.is_symlink()]
        for f, st in [(src, first), *((x, state(x, folder)) for x in extra)]:
            if st == "new":
                claimed[(folder, f.name.lower())] = f
                todo.append({"src": f, "dst": folder / f.name, "size": f.stat().st_size})
                if not fname and folder.name not in folders:
                    folders.append(folder.name)
            elif st == "there":
                there += 1
            else:                              # e.g. a sidecar Lightroom has changed in dest since: theirs stays
                skip(SKIP_CONFLICT if st == "conflict" else SKIP_DUP)
                conflicts.append(f"{folder.name}/{f.name}")
    return {"todo": todo, "folders": folders, "there": there, "skipped": skipped, "conflicts": conflicts}


def collect(photos: list[dict], min_stars: int, min_photos: int) -> tuple[list[dict], list[dict]]:
    """The photos of several scans thinned to the good ones of the well-covered birds: good = at least min_stars
    stars or starred in the camera (必保); a bird is taken when it has at least min_photos good photos; its photos
    starred in the camera are taken anyway. A file listed by two scans counts once (the
    later scan). -> (the photos to copy, [{name, shot, good, bytes, take}] most shot first; name None = no species)."""
    by: dict[str | None, list[dict]] = {}
    for p in {p["path"]: p for p in photos}.values():
        by.setdefault(folder_name(p) or None, []).append(p)
    picked, table = [], []
    for name, ps in sorted(by.items(), key=lambda x: -len(x[1])):
        must = lambda p: p.get("camera_stars") and not p.get("star_auto")      # noqa: E731 - 必保, unless set by hand since
        good = [p for p in ps if (p.get("stars") or 0) >= min_stars or must(p)]
        take = bool(name) and len(good) >= min_photos
        go = good if take else [p for p in good if must(p)]                  # a thin bird still brings its 必保 photos
        table.append({"name": name, "shot": len(ps), "good": len(good), "bytes": sum(p["size"] for p in go), "take": bool(go)})
        picked += go
    return picked, table


def summary(pl: dict) -> dict:
    """The dialog's numbers for a plan (the dry answer)."""
    return {"files": len(pl["todo"]), "bytes": sum(t["size"] for t in pl["todo"]), "folders": len(pl["folders"]),
            "there": pl["there"], "skipped": pl["skipped"], "conflicts": pl["conflicts"][:NAMED]}


def run(photos: list[dict], dest: Path) -> dict:
    """Copy what plan() lists. Each file goes to a hidden temporary name in its folder first and gets its name only
    when complete, and only if nothing took that name meanwhile. Raises ValueError when dest has too little room."""
    pl = plan(photos, dest)
    need = sum(t["size"] for t in pl["todo"])
    if need > shutil.disk_usage(dest).free:
        raise ValueError(i18n.t("copy.no_space", gb=f"{need / 1e9:.1f}"))
    copied, failed = 0, {}
    for t in pl["todo"]:
        tmp = None
        try:
            t["dst"].parent.mkdir(exist_ok=True)
            fd, tmp = tempfile.mkstemp(prefix=f".{t['dst'].name}.", suffix=".birdcm-tmp", dir=t["dst"].parent)
            os.close(fd)
            shutil.copy2(t["src"], tmp)
            if os.path.lexists(t["dst"]):                         # os.rename would replace it
                raise FileExistsError(17, i18n.t(SKIP_CONFLICT))
            os.rename(tmp, t["dst"])
            copied += 1
        except BaseException as e:                                # also a stop of the engine: no half file left behind
            if tmp:
                with contextlib.suppress(OSError):
                    os.unlink(tmp)
            if not isinstance(e, OSError):
                raise
            why = i18n.t("copy.cannot_write", e=e.strerror or e)
            failed[why] = failed.get(why, 0) + 1
    return {**summary(pl), "copied": copied, "skipped": {**pl["skipped"], **failed}}
