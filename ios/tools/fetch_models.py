"""Build-only fetch/compile; no networking, compilation or model copying in the app."""
import hashlib,json,os,shutil,sqlite3,subprocess,tempfile,urllib.request
from pathlib import Path
root=Path(__file__).resolve().parents[1]
source=Path(os.environ['MODEL_SOURCE']) if os.environ.get('MODEL_SOURCE') else None
rarity=Path(os.environ['RARITY_SOURCE']) if os.environ.get('RARITY_SOURCE') else None
if not rarity or not rarity.is_file():
    raise SystemExit('The open global rarity table is required: set RARITY_SOURCE or pass argument 2 (rarity-global-open.sqlite, bioclip-bird release v0.1.0).')
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
# the open table: CC0 / CC BY 4.0 GBIF records only (bioclip-bird release/DATA-LICENSE.md), same as models.toml
if digest(rarity)!='fe7a87f897fbfe7b5c15e68df64efda497e0b5fd00b6a3414df1d0aba8e56737':
    raise SystemExit('RARITY_SOURCE SHA256 does not match the open global table (rarity-global-open.sqlite).')
if not rarity.with_name('DATA-LICENSE.md').is_file():
    raise SystemExit('DATA-LICENSE.md must be next to RARITY_SOURCE (it ships with the table).')
staging=root/'build/model-source'; staging.mkdir(parents=True,exist_ok=True)
out=root/'Models'; out.mkdir(exist_ok=True)
manifest=json.loads((root/'tools/model-assets.json').read_text())
for asset in manifest:
    dest=staging/asset['path'];dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.is_file() and digest(dest)==asset['sha256']:continue
    local=source/asset['path'] if source else None
    geo=os.environ.get('GEO_SOURCE')
    if geo and asset['path'].endswith('.onnx'):local=Path(geo)
    tmp=dest.with_name(dest.name+'.partial')
    if local and local.is_file():shutil.copyfile(local,tmp)
    else:
        print('Downloading',asset['url'],flush=True)
        urllib.request.urlretrieve(asset['url'],tmp)
    if digest(tmp)!=asset['sha256']:tmp.unlink();raise SystemExit('SHA256 mismatch: '+asset['path'])
    tmp.replace(dest)
for name in ['BioCLIP','Detector','Heads']:
    compiled=out/(name+'.mlmodelc')
    stamp=out/(name+'.source-sha')
    identity=''.join(a['sha256'] for a in manifest if a['path'].startswith(name+'.'))
    if not compiled.exists() or not stamp.exists() or stamp.read_text()!=identity:
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(['xcrun','coremlcompiler','compile',str(staging/(name+'.mlpackage')),td],check=True)
            if compiled.exists():shutil.rmtree(compiled)
            shutil.copytree(Path(td)/(name+'.mlmodelc'),compiled)
        stamp.write_text(identity)
for a in manifest:
    if '.mlpackage/' not in a['path']:shutil.copyfile(staging/a['path'],out/a['path'])
shutil.copyfile(rarity,out/'rarity-global.sqlite')
# The open table has no cn_protected table (Rarity.swift reads China's protection grade from it; the engine reads the
# same list from engine/birdcm/data/cn_protected_birds.tsv): add it from that file.
tsv=root.parent/'engine/birdcm/data/cn_protected_birds.tsv'
rows=[l.split('\t') for l in tsv.read_text().splitlines() if l and not l.startswith('#')][1:]
with sqlite3.connect(out/'rarity-global.sqlite') as db:
    db.execute('CREATE TABLE IF NOT EXISTS cn_protected(scientific TEXT PRIMARY KEY, grade INTEGER)')
    db.executemany('INSERT OR REPLACE INTO cn_protected VALUES(?,?)',[(a,int(b)) for a,b in rows])
    db.commit()
shutil.copyfile(rarity.with_name('DATA-LICENSE.md'),out/'rarity-DATA-LICENSE.md')   # the pack's notice travels with it
if os.environ.get('BIRDCM_BUNDLE_IUCN','1').lower() in ('0','no','false'):
    with sqlite3.connect(out/'rarity-global.sqlite') as db:
        db.execute("UPDATE species SET iucn=NULL")
        db.commit();db.execute('VACUUM')
# Empty values retain the compatible SQLite schema while actually removing IUCN data from the shipped file.
records=[dict(path=str(p.relative_to(out)),url='',sha256=digest(p),bytes=p.stat().st_size)
         for p in sorted(out.rglob('*')) if p.is_file() and p.name!='integrity.json']
(out/'integrity.json').write_text(json.dumps(records,indent=2)+'\n')
print('Bundled models ready:',sum(a['bytes'] for a in records),'bytes',flush=True)
