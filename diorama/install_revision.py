"""Install reviewed local cutaway revisions, preserving previous full renders."""
from pathlib import Path
import argparse,json,subprocess,shutil,hashlib
R=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--staging',default='/tmp/lore-cutaway-r2')
p.add_argument('--only',nargs='+',required=True)
p.add_argument('--blender',default='/Applications/Blender.app/Contents/MacOS/Blender')
a=p.parse_args()
for folder in a.only:
 if not folder.replace('-','').isalnum():raise ValueError('Invalid folder')
 src=Path(a.staging)/folder;out=R/'assets/dioramas'/folder
 for name in ['diorama.blend','preview.png']:
  if not (src/name).is_file():raise FileNotFoundError(src/name)
 # Bake and export before replacing any reviewed files.
 expr="import bpy; bpy.context.scene.render.filepath='//diorama-8k.png'; bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)"
 subprocess.run([a.blender,'-b',str(src/'diorama.blend'),'-t','2','--python-exit-code','1','--python-expr',expr],check=True,stdout=subprocess.DEVNULL)
 subprocess.run([a.blender,'-b',str(src/'diorama.blend'),'-t','2','--python-exit-code','1','--python',str(R/'diorama/export_webgl.py'),'--',str(src/'diorama.glb')],check=True,stdout=subprocess.DEVNULL)
 for name in ['diorama.blend','preview.png','diorama.glb','diorama.json']:
  shutil.copy2(src/name,out/name)
 old=out/'diorama-8k.png'
 if old.exists():old.rename(out/'diorama-8k-r1.png')
 for n in range(1,4):
  f=out/f'shot-{n}.png'
  if f.exists():f.unlink()
 status=json.loads((out/'render-status.json').read_text())
 status.update(cutawayRevision='R2',fullSize=None,webglExport=True,approval='PENDING')
 if folder=='storm-shelter':status['interiorCutaway']=False
 (out/'render-status.json').write_text(json.dumps(status,indent=2))
 print('Installed',folder,flush=True)
