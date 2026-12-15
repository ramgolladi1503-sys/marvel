"""Build an editable circular diorama from a source GLB and render with Cycles.
Run Blender in background. Original GLBs are never modified.
"""
import argparse,sys,math,json,hashlib
from pathlib import Path
import bpy,bmesh
from mathutils import Vector,Matrix

args=argparse.ArgumentParser()
args.add_argument('--manifest',required=True)
args.add_argument('--output',required=True)
args.add_argument('--interior',action='store_true')
args.add_argument('--preview',action='store_true')
args.add_argument('--render',action='store_true')
args.add_argument('--samples',type=int,default=8)
a=args.parse_args(sys.argv[sys.argv.index('--')+1:])
root=Path(__file__).resolve().parents[1]
meta=json.loads((root/a.manifest).read_text())
source=root/meta['file']
if hashlib.sha256(source.read_bytes()).hexdigest()!=meta['sha256']:raise RuntimeError('Source GLB hash mismatch')
out=root/a.output;out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(root/meta['file']))
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
if not objs:raise RuntimeError('No imported mesh')
bpy.context.view_layer.update()
# Bake world transforms before cutting so imported hierarchy cannot alter the stage.
for o in objs:
 o.data=o.data.copy()
 world=o.matrix_world.copy()
 o.parent=None;o.matrix_world=Matrix.Identity(4)
 o.data.transform(world);o.data.update()
for o in list(bpy.context.scene.objects):
 if o.type=='EMPTY':bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
def bounds(objects):
 pts=[o.matrix_world@Vector(c) for o in objects for c in o.bound_box]
 return Vector([min(p[i] for p in pts) for i in range(3)]),Vector([max(p[i] for p in pts) for i in range(3)])
lo,hi=bounds(objs)
print('SOURCE_BOUNDS',list(lo),list(hi),flush=True)
if a.interior:
 # The apartment is a merged mesh. Its room occupies the following
 # Blender-space bounds after glTF's Y-up conversion. Remove the actual
 # ceiling and two near walls while preserving furniture and courtyard.
 apartment=meta['id']=='bruce_apartment_v1'
 roof=lo.z+(hi.z-lo.z)*.79
 for o in objs:
  bm=bmesh.new();bm.from_mesh(o.data)
  if not bm.verts:bm.free();continue
  doomed=[]
  for f in bm.faces:
   c=f.calc_center_median()
   if apartment:
    remove=(abs(c.x)<3.56 and abs(c.y)<3.30 and c.z>3.01) or (
     c.z>.10 and c.z<3.22 and (abs(c.x-3.43)<.09 or abs(c.y+3.12)<.10))
   else:
    # Remove ceiling and camera-facing shell faces. Keep furniture intact.
    height=hi.z-lo.z
    ceiling=c.z>hi.z-height*.075
    near_wall=(c.z>lo.z+height*.07 and
               (c.x>hi.x-(hi.x-lo.x)*.065 or c.y<lo.y+(hi.y-lo.y)*.055))
    remove=ceiling or near_wall
   if remove:doomed.append(f)
  if doomed:bmesh.ops.delete(bm,geom=doomed,context='FACES')
  bm.to_mesh(o.data);bm.free();o.data.update()
 objs=[o for o in objs if len(o.data.vertices)]
lo,hi=bounds(objs)
center=(lo+hi)/2
radius=math.hypot(hi.x-lo.x,hi.y-lo.y)/2
scale=min(2.40/max(radius,1e-5),3.2/max(hi.z-lo.z,1e-5))
for o in objs:
 o.scale=(scale,)*3
 o.location=(-center.x*scale,-center.y*scale,.04-lo.z*scale)
# Retain source materials while adding a subtle, consistent physical finish.
for mat in bpy.data.materials:
 if not mat.use_nodes:continue
 for n in mat.node_tree.nodes:
  if n.type=='BSDF_PRINCIPLED':
   for key,val in [('Subsurface Weight',.045),('Subsurface Scale',.045),('Coat Weight',.16),('Coat Roughness',.30)]:
    if key in n.inputs and not n.inputs[key].is_linked:n.inputs[key].default_value=val
def linear(v):
 v=v/255
 return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
def rgba(rgb):return (*[linear(v) for v in rgb],1)
def material(name,rgb,metal,rough,emission=0):
 m=bpy.data.materials.new(name);m.diffuse_color=rgba(rgb);m.use_nodes=True
 n=m.node_tree.nodes.get('Principled BSDF')
 n.inputs['Base Color'].default_value=rgba(rgb)
 n.inputs['Metallic'].default_value=metal;n.inputs['Roughness'].default_value=rough
 if emission:
  n.inputs['Emission Color'].default_value=rgba(rgb)
  n.inputs['Emission Strength'].default_value=emission
 return m
base=material('Obsidian ceramic',(24,32,47),.65,.27)
gold=material('Machined gold',(211,153,63),.78,.25)
cyan=material('Cyan light strip',(42,217,255),.3,.22,1.8)
glo=material('Gold light strip',(255,179,64),.35,.25,1.5)
def finish(o,m,bevel=0):
 o.data.materials.append(m)
 if bevel:
  mod=o.modifiers.new('Machined edges','BEVEL');mod.width=bevel;mod.segments=3
  mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def disk(name,r,depth,z,mat):
 bpy.ops.mesh.primitive_cylinder_add(vertices=192,radius=r,depth=depth,location=(0,0,z))
 o=bpy.context.object;o.name=name;finish(o,mat,.025)
 for p in o.data.polygons:p.use_smooth=True
def ring(name,r,minor,z,mat):
 bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=minor,major_segments=192,minor_segments=12,location=(0,0,z))
 o=bpy.context.object;o.name=name;finish(o,mat)
 for p in o.data.polygons:p.use_smooth=True
disk('Floating lower chassis',2.76,.28,-.32,base)
disk('Gold separator',2.79,.045,-.19,gold)
disk('Upper cutaway deck',2.72,.18,-.075,base)
ring('Cyan lower rim',2.73,.028,-.39,cyan)
ring('Gold upper rim',2.70,.025,.015,glo)
ring('Inner cyan rim',2.49,.014,.025,cyan)
# Individually modeled rim index markers.
for i in range(64):
 t=math.tau*i/64
 bpy.ops.mesh.primitive_cube_add(size=1,location=(2.60*math.cos(t),2.60*math.sin(t),.024))
 o=bpy.context.object;o.name='Rim index';o.scale=(.095 if i%4==0 else .045,.014,.009)
 o.rotation_euler.z=t;finish(o,gold)
def area(name,loc,color,power,size,target):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name
 o.data.energy=power;o.data.color=color;o.data.shape='DISK';o.data.size=size
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Cyan studio rim',(-4,2,5),(.13,.73,1),850,4,(0,0,1))
area('Gold studio rim',(4,3,4),(1,.56,.19),900,3,(0,0,1))
area('Soft key',(1,-4,6),(.78,.87,1),650,5,(0,0,1))
scene=bpy.context.scene
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=rgba((5,8,17));bg.inputs['Strength'].default_value=1
bpy.ops.object.camera_add(location=(7,-9,7.3))
cam=bpy.context.object;cam.name='Diorama orthographic camera'
cam.rotation_euler=(Vector((0,0,.45))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=8.6;scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=a.samples;scene.cycles.use_denoising=True
scene.render.resolution_x=7680;scene.render.resolution_y=4320;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='Standard'
scene.render.film_transparent=False
scene.render.filepath='//diorama-8k.png'
scene['source_asset']=meta['id'];scene['source_sha256']=meta['sha256']
scene['style']='Circular cutaway, cyan and gold studio lighting'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'diorama.blend'))
if a.render:
 if a.preview:
  scene.render.resolution_percentage=16;scene.cycles.samples=8
  scene.render.filepath=str(out/'preview.png')
 bpy.ops.render.render(write_still=True)
