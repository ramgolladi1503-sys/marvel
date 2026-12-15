"""Render genuine scene geometry from the recorded overview camera directions."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
manifest=Path(args[args.index('--manifest')+1])
rows=json.loads(manifest.read_text())['shots']
s=bpy.context.scene
if s.render.engine!='CYCLES':raise RuntimeError('Expected Cycles scene')
cam=s.camera
for row in rows:
 # glTF Y-up to Blender Z-up.
 x,y,z=row['directionYUp']
 target=Vector((0,0,.45))
 cam.location=target+Vector((x,-z,y))*14
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 full='--full' in args
 dest=manifest.parent/row['full' if full else 'preview']
 if dest.exists():continue
 s.render.resolution_percentage=100 if full else 16
 s.render.filepath=str(dest)
 bpy.ops.render.render(write_still=True)
