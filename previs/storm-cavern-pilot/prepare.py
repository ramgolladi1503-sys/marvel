"""Pin the source and original cavern study for private review."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
file='spatial/storm-cavern/storm-cavern.glb'
source=json.loads((ROOT/'data/R15_scene_contracts.json').read_text())['w2-s4']['source']
assert source['id']=='w2-s4'
sha=hashlib.sha256((ROOT/file).read_bytes()).hexdigest()
study={'sourceEvent':source['id'],'source':source,'file':file,'sha256':sha,
       'scope':'Interpretive storm shelter cavern only. Characters and sheltering action are unmodeled.',
       'approval':'NONE','rights':'Underlying franchise rights unverified','locator':[0,.25,-3.6],'next':'w2-s5'}
(HERE/'study.json').write_text(json.dumps(study,indent=2,ensure_ascii=False)+'\n')
