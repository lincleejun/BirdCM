"""Stars and species for Lightroom: an XMP sidecar <stem>.xmp next to each RAW, written only when the person asks,
merged into a sidecar that is already there, and undone from the record kept in our own database (store.py).

The original photo is never opened for writing. exiftool merges our fields into a copy of the sidecar in a temporary
directory outside the photo folder; the result is put in place with a temporary file in the same folder and
os.replace. Which fields and why: docs/deviations.md "XMP 边车".
"""
from __future__ import annotations

import contextlib
import hashlib
import os
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from birdcm.decode import safe_arg
from birdcm import i18n

SIDECAR_EXT = {".arw"}          # RAW only: Lightroom keeps JPEG / DNG metadata inside the file (that it reads no sidecar for
                                # them is our reading of Adobe's help, not tested: docs/deviations.md 80)
RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
KEYWORD_TAGS = ("{http://purl.org/dc/elements/1.1/}subject", "{http://ns.adobe.com/lightroom/1.0/}hierarchicalSubject")

SKIP_FORMAT = "xmp.skip_format"           # i18n keys: the counts are keyed by t(reason)
SKIP_PENDING = "xmp.skip_pending"
SKIP_MISSING = "xmp.skip_missing"
SKIP_ODD = "xmp.skip_odd"
SKIP_BAD = "xmp.skip_bad"
SKIP_EMPTY = "xmp.skip_empty"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def keywords(p: dict) -> list[str]:
    """The species as the result page names it (the person's correction first): Chinese, English, Latin; a genus as
    "<Genus> sp." and the Latin genus; nothing when uncertain."""
    from birdcm.ebird import _effective
    sp = _effective(p)
    if not sp:
        return []
    lab = sp["label"]
    if sp["level"] == "genus":
        g = lab["sci"].removesuffix(" sp.")
        return [f"{g} sp.", g]                       # the usual "genus, species unknown" form, the same in every language
    return list(dict.fromkeys(x for x in (lab.get("zh"), lab.get("en"), lab["sci"]) if x))


def sidecar(photo: Path, listing: dict[Path, dict[str, str]]) -> Path:
    """<stem>.xmp in the photo's own folder; an existing one is matched whatever its case (IMG.XMP). listing: the
    folder's .xmp names by lower case, read once per folder."""
    if photo.parent not in listing:
        listing[photo.parent] = {}
        with contextlib.suppress(OSError):
            listing[photo.parent] = {e.name.lower(): e.name for e in os.scandir(photo.parent) if e.name.lower().endswith(".xmp")}
    return photo.parent / listing[photo.parent].get((photo.stem + ".xmp").lower(), photo.stem + ".xmp")


def existing_keywords(data: bytes) -> set[str]:
    root = ET.fromstring(data)
    return {li.text or "" for tag in KEYWORD_TAGS for el in root.iter(tag) for li in el.iter(RDF + "li")}


def plan(photos: list[dict]) -> tuple[list[dict], dict[str, int]]:
    """-> ([{photo, path, side, before (bytes | None), stars, keywords}], {skip reason: count}). Reads only."""
    todo, skipped, listing = [], {}, {}
    for p in photos:
        path = Path(p["path"])
        why = None
        if path.suffix.lower() not in SIDECAR_EXT:
            why = SKIP_FORMAT
        elif p.get("state") != "done":
            why = SKIP_PENDING
        elif not path.is_file():
            why = SKIP_MISSING
        if why is None:
            side = sidecar(path, listing)
            kws, stars = keywords(p), p.get("stars")
            if stars is not None and not p.get("star_auto") and (p.get("camera_stars") or 0) > stars:
                stars = p["camera_stars"]                     # the camera's 4★ / 5★ is not written down to our 1★-3★
            before = None
            # same folder, same stem: never anything else (a name from the database must not point elsewhere)
            if side.parent != path.parent or side.name.lower() != (path.stem + ".xmp").lower() or not safe_arg(str(side)):
                why = SKIP_ODD
            elif side.is_symlink() or (side.exists() and not side.is_file()):
                why = SKIP_ODD
            elif side.exists():
                before = side.read_bytes()
                try:
                    existing_keywords(before)
                except ET.ParseError:
                    why = SKIP_BAD
            if why is None and stars is None and not kws:
                why = SKIP_EMPTY
        if why:
            why = i18n.t(why)
            skipped[why] = skipped.get(why, 0) + 1
        else:
            todo.append({"photo": p["id"], "path": path, "side": side, "before": before, "stars": stars, "keywords": kws})
    return todo, skipped


def args(t: dict, prev: dict | None, work: Path) -> list[str]:
    """exiftool arguments that set our fields on the work copy. prev: what our last write to this sidecar added
    (its keywords, whether it set the reject flag), taken back first so a re-export after a correction leaves no
    stale species."""
    a = ["-overwrite_original", "-charset", "filename=utf8"]
    if t["stars"] is not None:
        a.append(f"-XMP-xmp:Rating={t['stars']}")               # -1 = rejected (XMP Part 1, 8.4)
    if t["stars"] == -1:
        a += ["-XMP-xmpDM:Pick=-1", "-XMP-xmpDM:Good=false"]    # Lightroom Classic 13.2+: the Reject flag
    elif prev and prev.get("pick"):
        a += ["-XMP-xmpDM:Pick=", "-XMP-xmpDM:Good="]           # we flagged it last time; no longer 淘汰
    for k in (prev or {}).get("keywords", []):
        if k not in t["keywords"]:
            a += [f"-XMP-dc:Subject-={k}", f"-XMP-lr:HierarchicalSubject-={k}"]
    for k in t["keywords"]:                                      # -= then += : added once, never twice
        a += [f"-XMP-dc:Subject-={k}", f"-XMP-dc:Subject+={k}", f"-XMP-lr:HierarchicalSubject-={k}", f"-XMP-lr:HierarchicalSubject+={k}"]
    for x in a:
        if any(c in x for c in "\r\n\0"):
            raise ValueError(i18n.t("xmp.newline", x=repr(x)))
    return [*a, str(work)]


def place(target: Path, data: bytes) -> None:
    """Atomic: a hidden temporary file in the same folder, fsync, os.replace; removed again on any failure."""
    fd, tmp = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".birdcm-tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        with contextlib.suppress(OSError):           # mkstemp makes 0600: keep the old sidecar's mode, else rw-r--r--
            os.chmod(tmp, target.stat().st_mode & 0o7777 if target.exists() else 0o644)
        os.replace(tmp, target)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def write(store, exif, scan_id: int, photos: list[dict]) -> dict:
    """Write the sidecars for these photos; one batch in the database, recorded before any file is replaced."""
    todo, skipped = plan(photos)
    done, same, failed = [], 0, {}
    with tempfile.TemporaryDirectory(prefix="birdcm-xmp-") as tmp:
        for i, t in enumerate(todo):
            work = Path(tmp) / f"{i}.xmp"
            if t["before"] is not None:
                work.write_bytes(t["before"])
            prev = store.xmp_last(str(t["side"]))
            out = exif.run(args(t, prev, work)).decode(errors="replace")
            if not work.is_file() or not any(f"1 image files {w}" in out for w in ("updated", "created", "unchanged")):
                failed[i18n.t("xmp.exiftool_failed")] = failed.get(i18n.t("xmp.exiftool_failed"), 0) + 1
                continue
            after = work.read_bytes()
            if after == t["before"]:
                same += 1
                continue
            added = [k for k in t["keywords"] if t["before"] is None or k not in existing_keywords(t["before"])]
            if prev:                                     # still ours from last time (we added it, not the person)
                added += [k for k in prev.get("keywords", []) if k in t["keywords"] and k not in added]
            done.append({**t, "after": after, "ours": {"keywords": added, "pick": t["stars"] == -1}})
    batch = store.xmp_record(scan_id, [{"path": str(t["side"]), "before": t["before"], "after_sha": sha(t["after"]),
                                         "ours": t["ours"]} for t in done]) if done else None
    created = modified = 0
    for t in done:
        try:
            place(t["side"], t["after"])
        except OSError as e:
            store.xmp_forget(batch, str(t["side"]))
            why = i18n.t("xmp.cannot_write", e=e.strerror or e)
            failed[why] = failed.get(why, 0) + 1
            continue
        if t["before"] is None:
            created += 1
        else:
            modified += 1
    if batch and not created + modified:
        store.xmp_drop(batch)
        batch = None
    return {"batch": batch, "created": created, "modified": modified, "unchanged": same, "skipped": {**skipped, **failed}}


def undo(store, scan_id: int) -> dict:
    """Take back this scan's last batch: a sidecar we created is deleted, one we changed gets its old bytes back. A
    sidecar changed after our write (Lightroom, the person) is left as it is and reported."""
    b = store.xmp_batch(scan_id)
    if not b:
        return {"batch": None, "deleted": 0, "restored": 0, "kept": []}
    deleted = restored = 0
    kept = []
    for f in b["files"]:
        side = Path(f["path"])
        now = side.read_bytes() if side.is_file() and not side.is_symlink() else None
        if now is not None and sha(now) == f["after_sha"]:
            if f["before"] is None:
                side.unlink()
                deleted += 1
            else:
                place(side, f["before"])
                restored += 1
        elif now != f["before"]:
            kept.append({"file": side.name, "reason": i18n.t("xmp.kept_changed") if now is not None
                         else i18n.t("xmp.kept_deleted")})
    store.xmp_drop(b["id"])
    return {"batch": b["id"], "deleted": deleted, "restored": restored, "kept": kept}
