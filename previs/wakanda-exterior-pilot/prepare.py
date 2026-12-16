"""Pin the private exterior study and its exact source contract."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
file='spatial/wakanda-exterior/wakanda-exterior.glb'
source=json.loads((ROOT/'data/R15_scene_contracts.json').read_text())['w18-1']['source']
assert source['id']=='w18-1'
sha=hashlib.sha256((ROOT/file).read_bytes()).hexdigest()
assert sha=='881ad579befc55aab2ea0dc7f7ec91aa45ef18120fad930ee547fe4a18443739'
study={'sourceEvent':source['id'],'source':source,'file':file,'sha256':sha,
       'scope':'Interpretive exterior context only. Coronation and actors are unmodeled.',
       'approval':'NONE','rights':'Underlying franchise rights unverified',
       'locator':[13,10,-15], 'next':'w18-2'}
(HERE/'study.json').write_text(json.dumps(study,indent=2,ensure_ascii=False)+'\n')
