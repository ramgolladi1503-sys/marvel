"""Pin the exported GLB and source context for the private viewer."""
import hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
file='spatial/new-york-2012/output/new-york-2012.glb'
source=json.loads((ROOT/'data/R15_scene_contracts.json').read_text())['w6-8']['source']
if source['id']!='w6-8':
    raise ValueError('Unexpected source')
study={'sourceEvent':source['id'],'source':source,'file':file,
       'sha256':hashlib.sha256((ROOT/file).read_bytes()).hexdigest(),
       'scope':'Interpretive skyline and tower locator only. Portal and people unmodeled.',
       'approval':'NONE','rights':'Underlying franchise rights unverified'}
(HERE/'study.json').write_text(json.dumps(study,indent=2)+'\n')
