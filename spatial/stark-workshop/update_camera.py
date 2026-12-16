"""Apply the close approach to an existing editable study without re-exporting geometry."""
from pathlib import Path
import bpy
out=Path(__file__).resolve().parent
scene=bpy.context.scene
cam=scene.camera
cam.animation_data_clear()
cam.location=(1.75,-6.6,2.7)
cam.keyframe_insert(data_path='location',frame=1)
cam.location=(.05,-4.75,2.15)
cam.keyframe_insert(data_path='location',frame=72)
scene.frame_set(48)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'stark-workshop-editable.blend'))
