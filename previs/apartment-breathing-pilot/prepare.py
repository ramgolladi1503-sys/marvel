"""Pin source and original apartment study for the private viewer."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
file='spatial/apartment-breathing/apartment-breathing.glb'
source=json.loads((ROOT/'data/R15_scene_contracts.json').read_text())['w2-s2']['source']
assert source['id']=='w2-s2'
sha=hashlib.sha256((ROOT/file).read_bytes()).hexdigest()
study={'sourceEvent':source['id'],'source':source,'file':file,'sha256':sha,
       'scope':'Interpretive apartment interior only. The person and breathing action are unmodeled.',
       'approval':'NONE','rights':'Underlying franchise rights unverified','locator':[-.1,.12,-1.55],'next':'w2-s3'}
(HERE/'study.json').write_text(json.dumps(study,indent=2,ensure_ascii=False)+'\n')
