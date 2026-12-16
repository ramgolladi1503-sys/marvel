"""Pin the source observation and geometry for the private viewer."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
file='spatial/award-venue/award-venue.glb'
source=json.loads((ROOT/'data/R15_scene_contracts.json').read_text())['w1-s1']['source']
assert source['id']=='w1-s1'
sha=hashlib.sha256((ROOT/file).read_bytes()).hexdigest()
study={'sourceEvent':source['id'],'source':source,'file':file,'sha256':sha,
       'scope':'Interpretive casino ballroom and abstract award only. Actors and exact venue are unverified.',
       'approval':'NONE','rights':'Underlying franchise rights unverified','locator':[0,2.9,-7.8],'next':'w1-s2'}
(HERE/'study.json').write_text(json.dumps(study,indent=2,ensure_ascii=False)+'\n')
