"""Pin the source and architectural-only lab study for private review."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
file='spatial/lab-interior/lab-interior.glb'
source=json.loads((ROOT/'data/R15_scene_contracts.json').read_text())['w2-s5']['source']
assert source['id']=='w2-s5'
sha=hashlib.sha256((ROOT/file).read_bytes()).hexdigest()
study={'sourceEvent':source['id'],'source':source,'file':file,'sha256':sha,
       'scope':'Architectural interior only. Characters, samples and discovery action are unmodeled.',
       'approval':'NONE','rights':'Underlying franchise rights unverified','locator':[0,1.18,-.25],'next':'w2-s6'}
(HERE/'study.json').write_text(json.dumps(study,indent=2,ensure_ascii=False)+'\n')
