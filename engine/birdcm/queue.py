"""The one scheduler: a single thread that owns the model engine and runs one scan at a time.

run_once() does one unit of work and is what the tests drive synchronously; start() loops it on a thread.
States (store.py): queued -> running -> stopping -> paused -> finalizing -> completed, or failed.
"""
from __future__ import annotations

import json
import queue
import threading
import traceback
from collections.abc import Callable
from concurrent.futures import Future

from birdcm import i18n
from birdcm.i18n import R

from birdcm import decode, stars
from birdcm.store import Store


def failure(e: Exception) -> list:
    """An exception as a stored message (i18n.R): its type and its text, the text in the reader's language when the
    exception carries a code (e.msg, e.g. models.require); rendered by i18n.text."""
    m = getattr(e, "msg", None)                       # only ours is a code: ImportError, JSONDecodeError... have a str .msg
    return R("queue.failure", kind=type(e).__name__, e=m if isinstance(m, list) else str(e)[:500])


class Scheduler:
    def __init__(self, store: Store, engine_factory: Callable[[], object], exif: decode.ExifTool | None = None) -> None:
        self.store, self.engine_factory, self.engine, self.exif = store, engine_factory, None, exif
        self.wake = threading.Event()
        self._quit = threading.Event()
        self.thread: threading.Thread | None = None
        self.engine_error: str | None = None
        self.state = "loading"                  # the engine: loading | ready | error (load_error says why; retry())
        self.load_error: str | None = None
        self.singles: queue.SimpleQueue = queue.SimpleQueue()

    def load(self) -> object:
        """Make the engine and warm it up, on the model thread; it is published only when ready. A failure is kept (state
        "error": queued scans wait, singles fail at once) until retry(), never retried on every wake."""
        if self.engine is not None:
            return self.engine
        if self.state == "error":
            err = RuntimeError(i18n.text(self.load_error))
            err.msg = self.load_error
            raise err
        try:
            eng = self.engine_factory()
        except Exception as e:
            self.load_error, self.state = failure(e), "error"     # a code: rendered per request (app.py)
            raise
        if hasattr(eng, "warm"):
            try:
                eng.warm()
            except Exception:  # noqa: BLE001 - a failed warm-up only costs the first photo its speed
                traceback.print_exc()
        self.engine, self.state = eng, "ready"
        return eng

    def retry(self) -> None:
        """Load again after an error (models downloaded meanwhile, say)."""
        if self.state == "error":
            from birdcm import names
            names.catalogue.cache_clear()       # it remembered "no name list"
            self.load_error, self.state = None, "loading"
            self.wake.set()

    def submit(self, fn: Callable[[object], object]) -> Future:
        """Run fn(engine) on the model thread: at once when idle, else at the next batch boundary of the running scan."""
        f: Future = Future()
        self.singles.put((fn, f))
        self.wake.set()
        return f

    def drain(self) -> None:
        while True:
            try:
                fn, f = self.singles.get_nowait()
            except queue.Empty:
                return
            if not f.set_running_or_notify_cancel():
                continue
            try:
                f.set_result(fn(self.load()))
            except Exception as e:  # noqa: BLE001 - the caller gets it
                f.set_exception(e)

    def start(self) -> None:
        self.store.recover()
        self.thread = threading.Thread(target=self._loop, name="birdcm-scheduler", daemon=True)
        self.thread.start()

    def close(self) -> None:
        self._quit.set()
        self.wake.set()
        if self.thread:
            self.thread.join(10)
        if self.engine and hasattr(self.engine, "close"):
            self.engine.close()

    def _loop(self) -> None:
        while not self._quit.is_set():
            try:
                if self.engine is None and self.state == "loading":
                    self.load()                                   # at start-up, not at the first photo
                self.drain()
                busy = self.run_once()
            except Exception:  # noqa: BLE001 - the one model thread must not die (singles would hang)
                traceback.print_exc()
                busy = False
            if not busy:
                self.wake.wait(1.0)
                self.wake.clear()

    def run_until_idle(self) -> None:
        while self.run_once():
            pass

    def run_once(self) -> bool:
        scan = self.store.next_scan()
        if not scan:
            return False
        sid = scan["id"]
        if scan["state"] == "finalizing" or not self.store.queued(sid):
            self.finalize(sid)
            return True
        try:
            self.load()
        except Exception:  # noqa: BLE001 - no engine: the scan stays queued until retry() (state / load_error say why)
            return False
        if not self.store.set_state(sid, "running", when=("queued", "running")):
            self.store.set_state(sid, "paused", when=("stopping",))    # a stop landed after next_scan read it
            return True
        try:
            fp = self.engine.fingerprint(scan["region"])
            if fp != scan["fp"]:                                  # models, data or settings changed since the scan began:
                self.store.reset_scan(sid, fp)                    # every result of it is recomputed, none kept under a stale fp
            items = self.store.queued(sid)
            for it, res, err in self.engine.run(items, region=scan["region"],
                                                should_stop=lambda: self._quit.is_set() or self.store.state(sid) != "running",
                                                on_submit=lambda it: self.store.mark_working(it["id"]), between=self.drain):
                self.store.commit(it["id"], res, err, fp)
        except Exception as e:  # noqa: BLE001 - a fatal engine error pauses this scan as failed, never marks photos bad
            traceback.print_exc()
            self.engine_error = failure(e)
            self.store.requeue_working(sid)
            self.store.set_state(sid, "failed", error=self.engine_error)
            return False                                          # don't spin on a broken engine
        self.store.requeue_working(sid)                            # decodes dropped by a stop go back to the queue
        if self._quit.is_set():
            return False
        state = self.store.state(sid)
        if state == "stopping":
            self.store.set_state(sid, "paused", when=("stopping",))
        elif state == "running" and not self.store.unfinished(sid):
            self.rescue(sid, fp, scan["region"])
            if self._quit.is_set():
                return False                                   # the next start finalizes it (state still running)
            if self.store.state(sid) == "running":
                self.finalize(sid)
            elif self.store.state(sid) == "stopping":
                self.store.set_state(sid, "paused", when=("stopping",))
        return True

    def rescue(self, sid: int, fp: str, region) -> None:
        """A second look (pipeline.rescue_hints) at the photos where nothing was found though the frames around them hold
        a bird at one place: the detector again on a crop there, the clear-bird gate unchanged. Each photo once (its
        result says "rescue"); a failure keeps the first result. ponytail: a stop during it skips the rest at resume
        (finalize follows), fine while it is seconds long."""
        from birdcm.pipeline import rescue_hints
        rows = self.store.rows_for_rating(sid)
        hints = rescue_hints(rows)
        if not hints:
            return
        items = [{"id": r["id"], "path": r["path"], "size": r["size"], "mtime_ns": r["mtime_ns"], "hint": hints[r["id"]]}
                 for r in rows if r["id"] in hints]
        try:
            for it, res, err in self.engine.run(items, region=region,
                                                should_stop=lambda: self._quit.is_set() or self.store.state(sid) != "running",
                                                between=self.drain):
                if res is not None:
                    self.store.commit(it["id"], res, None, fp)
        except Exception:  # noqa: BLE001 - the first results stand
            traceback.print_exc()

    def finalize(self, sid: int) -> None:
        """Group bursts and rate, deterministically from the stored rows; safe to redo after a crash. A stop that got in
        first wins: the scan is paused instead (resume finalizes it). A rating error fails this scan, not the scheduler."""
        if not self.store.set_state(sid, "finalizing", when=("queued", "running", "finalizing")):
            self.store.set_state(sid, "paused", when=("stopping",))
            return
        self.read_camera_stars(sid)
        for _ in range(5):                                         # the settings may change while we compute: redo
            scan = self.store.scan(sid)
            try:
                rating = self._rate(sid, scan["ratio"])
            except Exception as e:  # noqa: BLE001
                traceback.print_exc()
                self.store.set_state(sid, "failed", error=R("queue.rating_failed", e=failure(e)))
                return
            if self.store.write_rating(sid, rating, complete=True, ratio=scan["ratio"]):
                return

    def read_camera_stars(self, sid: int) -> None:
        """The stars set in the camera (必保: stars.rate keeps these photos), once per row: from the analysed photo's
        shooting info, else (a result reused from before this was read, a failed photo) one exiftool pass over the RAWs
        themselves, never our .xmp sidecars. Without exiftool, or when it fails, they stay unread and count as none."""
        rows = self.store.camera_unread(sid)
        got = {i: int(r) for i, _, r in rows if r is not None}
        rest = [(i, p) for i, p, r in rows if r is None and decode.safe_arg(p)]
        et = self.exif or getattr(self.engine, "exif", None)
        for k in range(0, len(rest) if et is not None else 0, 100):
            chunk = rest[k:k + 100]
            try:
                out = {r["SourceFile"]: r.get("Rating") for r in json.loads(et.run(
                    ["-j", "-fast", "-charset", "filename=utf8", "-Rating#", *[p for _, p in chunk]]) or b"[]")}
                got.update({i: max(0, min(5, int(out.get(p) or 0))) for i, p in chunk})
            except Exception:  # noqa: BLE001 - unread is "none": the scan must still finish
                traceback.print_exc()
                break
        if got:
            self.store.set_camera_stars(got)

    def _rarity(self):
        """The rarity table for burst-corrected frames (they take the majority species' rarity); None when absent."""
        if not hasattr(self, "_rarity_table"):
            from birdcm import rarity
            self._rarity_table = rarity.table()
        return self._rarity_table

    def _rate(self, sid: int, ratio: dict) -> dict[int, dict]:
        rows = self.store.rows_for_rating(sid)                    # read once (it was twice: half of a re-rate)
        return stars.rate(rows, ratio, rarity=self._rarity(), manual=self.manual(sid, rows), fixed=self.store.star_fixes_for(sid))

    def manual(self, sid: int, rows: list[dict]) -> dict[int, dict]:
        """The person's corrections of this scan as species blocks for stars.rate (rows: rows_for_rating, not rated yet)."""
        from birdcm import names
        cor = self.store.corrections_for(sid)
        if not cor:
            return {}
        own = {r["id"]: (r.get("result") or {}).get("species") for r in rows if r["id"] in cor}
        cat = names.catalogue()
        return {i: {**stars.manual_species(own.get(i), c["sci"], cat), "scope": c["scope"]} for i, c in cor.items()}

    def rerate_now(self, sid: int) -> None:
        """Stars again with the current settings (after a correction or the person's stars), stored only if the settings did not change."""
        for _ in range(5):
            scan = self.store.scan(sid)
            if not scan or scan["state"] != "completed":
                return
            rating = self._rate(sid, scan["ratio"])
            if self.store.write_rating(sid, rating, complete=False, ratio=scan["ratio"]):
                return

    def set_ratio(self, sid: int, ratio: dict) -> None:
        """New star settings. A completed scan is re-rated first and the settings are stored together with their stars
        (ValueError / any rating error: nothing changes); otherwise only stored, finalize uses them."""
        scan = self.store.scan(sid)
        if scan and scan["state"] == "completed":
            rating = self._rate(sid, ratio)
            self.store.write_rating(sid, rating, complete=False, ratio=ratio, set_ratio=True)
        else:
            self.store.set_ratio(sid, ratio)
