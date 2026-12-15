"""Render spatial overview studies from the source camera directions.
The overview keeps the full platform visible. Original immersive rails remain in
previs/scenes.json and require separate shot-level review.
"""
from pathlib import Path
import argparse,json,math,subprocess
R=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--only',nargs='*')
p.add_argument('--full',action='store_true')
p.add_argument('--threads',type=int,default=2)
p.add_argument('--blender',default='/Applications/Blender.app/Contents/MacOS/Blender')
a=p.parse_args()
index=json.loads((R/'docs/preproduction/DIORAMA_INDEX.json').read_text())
scenes=json.loads((R/'previs/scenes.json').read_text())
order=['asgard_arrival_v2','wakanda_valley_v2','manhattan_2012_v2']
ids=order+[k for k in sorted(index) if k not in order]
for aid in ids:
 if aid not in index or (a.only and aid not in a.only):continue
 if aid not in scenes:continue
 d=R/'assets/dioramas'/index[aid]['folder']
 rows=[]
 for n,key in enumerate(scenes[aid]['keys'],1):
  dx,dy,dz=[key['eye'][i]-key['target'][i] for i in range(3)]
  az=math.atan2(dx,dz) if math.hypot(dx,dz)>1e-6 else .66
  el=max(.40,min(1.02,math.atan2(dy,math.hypot(dx,dz))))
  # Source direction in glTF coordinates. Clamp elevation for the cutaway view.
  direction=[math.cos(el)*math.sin(az),math.sin(el),math.cos(el)*math.cos(az)]
  rows.append({'slot':n,'sourceKey':key,'directionYUp':direction,
               'preview':f'shot-{n}.png','full':f'shot-{n}-8k.png'})
 config={'sourceId':aid,'sceneId':scenes[aid]['sceneId'],
         'status':'OVERVIEW_STUDY_REVIEW_REQUIRED','shots':rows}
 (d/'shot-manifest.json').write_text(json.dumps(config,indent=2))
 todo=[x for x in rows if not (d/(x['full'] if a.full else x['preview'])).exists()]
 if not todo:continue
 cmd=[a.blender,'-b',str(d/'diorama.blend'),'-t',str(a.threads),'--python-exit-code','1','--python',str(R/'diorama/render_shots.py'),'--','--manifest',str(d/'shot-manifest.json')]
 if a.full:cmd.append('--full')
 print('Rendering',aid,'8K' if a.full else 'preview',flush=True)
 log=R/'diorama/logs'/('shots-'+index[aid]['folder']+('-8k' if a.full else '')+'.log')
 with log.open('w') as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
