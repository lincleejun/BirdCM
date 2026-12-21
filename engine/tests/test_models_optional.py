"""A fresh clone with only the released files: the optional ones are reported, not required."""
import hashlib

from birdcm import models


def test_optional_unreleased_files_do_not_block(tmp_path, monkeypatch):
    req = tmp_path / "req.bin"
    req.write_bytes(b"required")
    sha = hashlib.sha256(b"required").hexdigest()
    man = tmp_path / "models.toml"
    man.write_text(f'''
[[file]]
name = "req.bin"
role = "tower"
url = "https://example.invalid/req.bin"
sha256 = "{sha}"
bytes = 8

[[file]]
name = "clear.safetensors"
role = "clear"
optional = true
released = false
url = "https://example.invalid/clear"
sha256 = "{'0' * 64}"
bytes = 1
''')
    monkeypatch.setattr(models, "MANIFEST", man)
    monkeypatch.setenv("BIRDCM_MODEL_DIR", str(tmp_path))
    monkeypatch.setenv("BIRDCM_CACHE_DIR", str(tmp_path / "cache"))
    st = models.status()
    assert st["ready"] and st["missing"] == []
    assert st["optional_missing"][0]["name"] == "clear.safetensors" and not st["optional_missing"][0]["released"]
    assert set(models.paths()) == {"tower"}
    logs = []
    assert models.fetch(logs.append) == 0 and any("还没有发布" in x for x in logs)


def test_no_rarity_table_reads_as_unavailable():
    from birdcm.pipeline import rarity_for
    sp = {"level": "species", "label": {"sci": "A b"}}
    assert rarity_for(None, sp, {})["label"] == "不可用"          # not 数据不足: that is a real gap in GBIF's records


def test_two_files_for_one_role_the_first_here_is_used(tmp_path, monkeypatch):
    """The unfiltered global rarity table (not released) and the open one (released) fill one role: the first that is
    here is used everywhere, the other is superseded (not missing, not fetched, not in the fingerprint)."""
    import hashlib
    from birdcm import admin
    data = {"full.sqlite": b"full", "open.sqlite": b"open"}
    (tmp_path / "m").mkdir()
    man = tmp_path / "models.toml"
    man.write_text("".join(f'[[file]]\nname = "{n}"\nrole = "rarity-global"\noptional = true\nreleased = {r}\n'
                           f'url = "https://example.invalid/{n}"\nsha256 = "{hashlib.sha256(d).hexdigest()}"\nbytes = {len(d)}\n'
                           for (n, d), r in zip(data.items(), ("false", "true"))))
    monkeypatch.setattr(models, "MANIFEST", man)
    monkeypatch.setenv("BIRDCM_MODEL_DIR", str(tmp_path / "m"))
    monkeypatch.setenv("BIRDCM_CACHE_DIR", str(tmp_path / "cache"))
    (tmp_path / "m" / "open.sqlite").write_bytes(b"open")              # a stranger: only the released one
    only_open = models.digest()
    assert models.paths()["rarity-global"].name == "open.sqlite" and models.status()["optional_missing"] == []
    st = {f["name"]: f["state"] for f in admin.models_status(remote=False)["files"]}
    assert st == {"full.sqlite": "superseded", "open.sqlite": "present"}
    (tmp_path / "m" / "full.sqlite").write_bytes(b"full")              # the owner: the unfiltered one comes first
    from birdcm import rarity
    assert models.paths()["rarity-global"].name == "full.sqlite" == rarity.table_path().name
    both = models.digest()
    (tmp_path / "m" / "open.sqlite").unlink()
    assert models.digest() == both != only_open                         # the unused second file does not count
    logs = []
    assert models.fetch(logs.append) == 0 and not any("download" in x for x in logs)
