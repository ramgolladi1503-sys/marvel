"""Preserve the intact and severed architectural states as separate GLBs."""
import bpy, json, hashlib, sys
from pathlib import Path
out=Path(__file__).resolve().parent
root=out.parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'studies/asgard-w4-9-r2/asgard.blend'))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'asgard.blend'))
sys.path.insert(0,str(root/'spatial/asgard-crossing'))
from export_baked import export_states
export_states(out)
(out/'asgard-intact.glb').replace(out/'webgl.glb')
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
states={'eventId':'w4-9','status':'HOLD','states':[
    {'id':'intact','file':'webgl.glb','sha256':digest(out/'webgl.glb')},
    {'id':'severed','file':'asgard-severed.glb','sha256':digest(out/'asgard-severed.glb')}]}
(out/'states.json').write_text(json.dumps(states,indent=2)+'\n')
