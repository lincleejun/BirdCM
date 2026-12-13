"""The develop hand-off: hidden without a configured script; with one, it runs `<script> <folder> --reuse-scan <id>`
(plus --no-recursive for a flat scan), one batch at a time, and its output comes back as the log."""
import time

from test_copy import H, setup


def test_develop_runs_the_configured_script(tmp_path, monkeypatch):
    c, sid, src, _dest = setup(tmp_path, monkeypatch)
    monkeypatch.setenv("BIRDCM_PIPELINE", str(tmp_path / "none"))
    assert c.get("/api/develop").json() == {"available": False}
    assert c.post(f"/api/scans/{sid}/develop", headers=H).status_code == 404

    script = tmp_path / "pipeline"
    script.write_text('#!/bin/sh\necho "args: $*"\nsleep 1\necho done\n')
    script.chmod(0o755)
    monkeypatch.setenv("BIRDCM_PIPELINE", str(script))
    monkeypatch.setenv("BIRDCM_DATA_DIR", str(tmp_path / "data"))
    assert c.get("/api/develop").json() == {"available": True}
    assert c.post(f"/api/scans/{sid}/develop", headers=H).json() == {"started": True}
    assert c.post(f"/api/scans/{sid}/develop", headers=H).status_code == 409   # one batch at a time
    for _ in range(50):
        s = c.get(f"/api/scans/{sid}/develop").json()
        if not s["running"]:
            break
        time.sleep(.1)
    assert s["exit"] == 0
    assert s["log"] == [f"args: {src} --reuse-scan {sid}", "done"]

    assert c.post(f"/api/scans/{sid}/develop", headers=H, json={"dest": "relative/dir"}).status_code == 400
    assert c.post(f"/api/scans/{sid}/develop", headers=H, json={"dest": "/Volumes/Media/bird-processed", "crop": "4:5"}).json() == {"started": True}
    for _ in range(50):
        s = c.get(f"/api/scans/{sid}/develop").json()
        if not s["running"]:
            break
        time.sleep(.1)
    assert s["log"][0] == f"args: {src} --reuse-scan {sid} --output /Volumes/Media/bird-processed --crop 4:5"


def test_develop_can_be_cancelled(tmp_path, monkeypatch):
    c, sid, _src, _dest = setup(tmp_path, monkeypatch)
    script = tmp_path / "pipeline"
    script.write_text('#!/bin/sh\necho start\nsleep 30\necho never\n')
    script.chmod(0o755)
    monkeypatch.setenv("BIRDCM_PIPELINE", str(script))
    monkeypatch.setenv("BIRDCM_DATA_DIR", str(tmp_path / "data"))
    assert c.post(f"/api/scans/{sid}/develop/stop", headers=H).json() == {"stopped": False}   # nothing running
    assert c.post(f"/api/scans/{sid}/develop", headers=H).json() == {"started": True}
    time.sleep(.3)
    assert c.post(f"/api/scans/{sid}/develop/stop", headers=H).json() == {"stopped": True}
    s = c.get(f"/api/scans/{sid}/develop").json()
    assert not s["running"] and s["exit"] != 0 and "never" not in s["log"]
    assert c.post(f"/api/scans/{sid}/develop", headers=H).json() == {"started": True}   # free for the next batch
