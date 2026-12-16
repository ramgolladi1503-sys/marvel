"""Pin the source and interpretive diner study for private review."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
file='spatial/roadside-diner/roadside-diner.glb'
source=json.loads((ROOT/'data/R15_scene_contracts.json').read_text())['w4-s3']['source']
assert source['id']=='w4-s3'
sha=hashlib.sha256((ROOT/file).read_bytes()).hexdigest()
study={'sourceEvent':source['id'],'source':source,'file':file,'sha256':sha,
       'scope':'Interpretive diner architecture and static ceramic fragments. Character and action are unmodeled.',
       'approval':'NONE','rights':'Underlying franchise rights unverified','locator':[0,1.53,-1.90],'next':'w4-s4'}
(HERE/'study.json').write_text(json.dumps(study,indent=2,ensure_ascii=False)+'\n')
