"""Validate exported geometry, source pin, render dimensions and camera keys."""
import hashlib,json,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'spatial'))
from audit_assets import inspect_glb
cfg=json.loads((HERE/'config.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(ROOT/cfg['sourceAsset'])==cfg['sourceSha256']
out=HERE/'output'
info=inspect_glb((out/'new-york-2012.glb').read_bytes())
assert info['triangles']>1000
rail=json.loads((out/'camera-rail.json').read_text())
assert rail['sourceEvent']==cfg['sourceEvent']
assert [r['frame'] for r in rail['frames']]==[1,48,96]
files={}
for p in sorted(out.rglob('*')):
    if p.is_file() and not p.name.startswith('._'):
        files[str(p.relative_to(out))]=sha(p)
for frame in (1,48,96):
    p=out/('frame-%03d.png'%frame)
    with p.open('rb') as f:header=f.read(24)
    assert header[:8]==b'\x89PNG\r\n\x1a\n' and list(struct.unpack('>II',header[16:24]))==cfg['resolution']
report={'sourceEvent':cfg['sourceEvent'],'geometry':info,'files':files,'visualApproval':'NONE',
        'limitations':['Interpretive skyline only','Portal and people not modeled','Rights and visual review pending']}
(HERE/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print('Validated',info['triangles'],'triangles and',len(files),'files')
