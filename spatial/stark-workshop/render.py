"""Render the editable pilot with Cycles CPU. Frame is passed after --."""
from pathlib import Path
import bpy, sys
out=Path(__file__).resolve().parent
frame=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 48
if not 1 <= frame <= 72: raise ValueError('Frame outside camera sequence')
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.resolution_x=800
scene.render.resolution_y=534
scene.render.resolution_percentage=100
scene.frame_set(frame)
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(out/('cycles-frame-%02d.png'%frame))
bpy.ops.render.render(write_still=True)
