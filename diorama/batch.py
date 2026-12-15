"""Resumable local Cycles diorama production. No network or paid services."""
from pathlib import Path
import argparse,json,hashlib,subprocess,struct,sys,time
R=Path(__file__).resolve().parents[1]
P=argparse.ArgumentParser()
P.add_argument('--legacy',action='store_true',help='Include all 86 inherited GLBs')
P.add_argument('--full',action='store_true',help='Render 7680 x 4320 PNGs after previews')
P.add_argument('--webgl',action='store_true',help='Export transform-baked GLBs for the browser viewer')
P.add_argument('--only',nargs='*',help='Restrict to source IDs')
P.add_argument('--blender',default='/Applications/Blender.app/Contents/MacOS/Blender')
P.add_argument('--threads',type=int,default=6)
P.add_argument('--device',choices=['CPU','METAL'],default='CPU',help='Cycles render device')
a=P.parse_args()
interiors={'awards-hall','bar-observation','breathing-apartment','cave','cave-armor','diner-encounter','expo-kitchen','factory-observation','framed-reactor','press-room','radio-bedroom','storm-shelter','workshop','workshop-replacement','workshop-sculpt','westview-dinner','restored-school'}
sources=[]
for p in sorted((R/'assets/preproduction').glob('*/manifest.json')):
 m=json.loads(p.read_text());sources.append((p.parent.name,m['id'],p,p.parent.name in interiors))
if a.legacy:
 dest=R/'diorama/sources';dest.mkdir(exist_ok=True)
 for m in json.loads((R/'data/R7_asset_manifest.json').read_text())['assets']:
  p=dest/(m['id']+'.json');p.write_text(json.dumps(m,indent=2))
  sources.append(('legacy-'+m['id'],m['id'],p,False))
if a.only:sources=[x for x in sources if x[1] in a.only or x[0] in a.only]
logs=R/'diorama/logs';logs.mkdir(exist_ok=True)
def dimensions(p):
 with p.open('rb') as f:
  h=f.read(24)
 if h[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('Not a PNG')
 return struct.unpack('>II',h[16:24])
for folder,aid,manifest,inside in sources:
 out=R/'assets/dioramas'/folder;out.mkdir(parents=True,exist_ok=True)
 blend=out/'diorama.blend';preview=out/'preview.png';full=out/'diorama-8k.png'
 cmd=[a.blender,'-b','-t',str(a.threads),'-noaudio','--factory-startup','--python-exit-code','1','--python',str(R/'diorama/render.py'),'--','--manifest',str(manifest),'--output',str(out),'--render','--preview']
 if inside:cmd.append('--interior')
 if not (blend.exists() and preview.exists()):
  print('Preview',folder,flush=True)
  with (logs/(folder+'.log')).open('w') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True)
 if a.full and not full.exists():
  print('8K',folder,flush=True)
  expr="import bpy; s=bpy.context.scene; "
  if a.device=='METAL':
   expr+="p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.refresh_devices(); assert any(d.type=='METAL' for d in p.devices), 'Metal device unavailable'; "
   expr+="[setattr(d,'use',d.type=='METAL') for d in p.devices]; s.cycles.device='GPU'; s.cycles.denoising_use_gpu=True; "
  expr+="s.render.filepath="+repr(str(full))+"; bpy.ops.render.render(write_still=True)"
  with (logs/(folder+'-8k.log')).open('w') as log:
   subprocess.run([a.blender,'-b',str(blend),'-t',str(a.threads),'--python-exit-code','1','--python-expr',expr],stdout=log,stderr=subprocess.STDOUT,check=True)
 if full.exists() and dimensions(full)!=(7680,4320):raise RuntimeError('Incorrect full resolution: '+folder)
 if a.webgl and not (out/'diorama.glb').exists():
  print('WebGL',folder,flush=True)
  with (logs/(folder+'-export.log')).open('w') as log:
   subprocess.run([a.blender,'-b',str(blend),'-t',str(a.threads),'--python-exit-code','1','--python',str(R/'diorama/export_webgl.py'),'--',str(out/'diorama.glb')],stdout=log,stderr=subprocess.STDOUT,check=True)
 record={'sourceId':aid,'sourceManifest':str(manifest.relative_to(R)),'engine':'CYCLES','octane':'NOT_RENDERED','interiorCutaway':inside,'previewSize':dimensions(preview),'fullSize':dimensions(full) if full.exists() else None,'webglExport':(out/'diorama.glb').exists(),'approval':'PENDING'}
 (out/'render-status.json').write_text(json.dumps(record,indent=2))
