"""Export the held blocking scene with skins and animation for external review."""
import bpy
from pathlib import Path
out=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(out/'restaurant.blend'))
scene=bpy.context.scene
rigs=[o for o in scene.objects if o.type=='ARMATURE']
if len(rigs)!=3 or any(not o.animation_data or not o.animation_data.action for o in rigs):
    raise ValueError('Missing blocking rigs or actions')
scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for obj in scene.objects:
    if obj.type in ('MESH','ARMATURE'):obj.select_set(True)
bpy.context.view_layer.objects.active=rigs[0]
bpy.ops.export_scene.gltf(filepath=str(out/'rigged.glb'),use_selection=True,
    export_animations=True,export_skins=True,export_apply=True,
    export_animation_mode='SCENE')
