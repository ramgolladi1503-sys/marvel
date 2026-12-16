"""Pin the source and original campus study for private review."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
file='spatial/campus-courtyard/campus-courtyard.glb'
source=json.loads((ROOT/'data/R15_scene_contracts.json').read_text())['w2-s3']['source']
assert source['id']=='w2-s3'
sha=hashlib.sha256((ROOT/file).read_bytes()).hexdigest()
study={'sourceEvent':source['id'],'source':source,'file':file,'sha256':sha,
       'scope':'Interpretive campus courtyard only. Characters and recognition are unmodeled.',
       'approval':'NONE','rights':'Underlying franchise rights unverified','locator':[2.2,.7,-2.1],'next':'w2-s4'}
(HERE/'study.json').write_text(json.dumps(study,indent=2,ensure_ascii=False)+'\n')
