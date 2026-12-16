"""Refine the existing Asgard crossing without altering its original source."""
import bpy, math
from pathlib import Path
out=Path(__file__).resolve().parent
root=out.parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'spatial/asgard-crossing/output/asgard-crossing.blend'))
scene=bpy.context.scene
common=bpy.data.collections['COMMON_SPATIAL_GEOMETRY']
gold=bpy.data.materials.get('Antique Asgard gold') or bpy.data.materials.get('Chased gold')
print('MATERIALS',list(bpy.data.materials.keys()))
gold=next(m for m in bpy.data.materials if 'gold' in m.name.lower())
def material(name,color,metal,rough,emission=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emission
 return m
jade=material('Jade inlaid window glass',(.015,.14,.17),.45,.21,.15)
foam=material('Fjord cascade glints',(.22,.65,.73),.20,.28,.12)
class Batch:
 def __init__(self):self.v=[];self.f=[]
 def tube(self,pts,r,n=6):
  from mathutils import Vector
  start=len(self.v)
  for i,p in enumerate(pts):
   tangent=Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])
   tangent.normalize()
   u=tangent.cross(Vector((0,0,1)))
   if u.length<.01:u=tangent.cross(Vector((0,1,0)))
   u.normalize();v=tangent.cross(u).normalized()
   for j in range(n):
    a=math.tau*j/n;self.v.append(Vector(p)+r*(u*math.cos(a)+v*math.sin(a)))
  for i in range(len(pts)-1):
   for j in range(n):
    a=start+i*n+j;b=start+i*n+(j+1)%n;self.f.append((a,b,b+n,a+n))
 def emit(self,name,mat):
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f);mesh.update()
  obj=bpy.data.objects.new(name,mesh);common.objects.link(obj);mesh.materials.append(mat)
  for f in mesh.polygons:f.use_smooth=True
trim=Batch();glass=Batch();water=Batch()
# Repeated gold tracery inside the recessed front arches.
for cx,w in [(-2.65,.72),(0,1.30),(2.65,.72)]:
 y=2.78
 for j in range(-3,4):
  x=cx+w*j/4
  top=3.1+.72*(1-abs(j)/4)**.7
  glass.tube([(x,y,1.27),(x,y,top)],.034,8)
 for z in (1.65,2.22,2.8):
  for j in range(-2,3):
   x=cx+w*j/3;d=w*.11
   trim.tube([(x-d,y-.03,z),(x,y-.03,z+.19),(x+d,y-.03,z),(x,y-.03,z-.19),(x-d,y-.03,z)],.024)
# Fine crown tracery, arranged as interlocking arches on the terrace.
for side in (-1,1):
 for i in range(12):
  x=side*(.35+i*.31)
  z=4.53
  pts=[(x+.12*math.cos(t),2.77,z+.12*math.sin(t)) for t in [math.tau*k/20 for k in range(21)]]
  trim.tube(pts,.018)
 # Distinct streams following the existing fjord cascades.
 for cy in (2.1,6.3):
  for j in range(7):
   pts=[]
   for k in range(25):
    t=k/24;x=side*(6.35-.55*math.sin(t*math.pi/2))
    z=2.10*(1-t)**.85+.095
    pts.append((x+side*.026*math.sin(k*.7+j),cy+(j-3)*.09,z))
   water.tube(pts,.014,5)
  for j in range(6):
   x=side*(5.65-j*.055);y=cy+(j-2.5)*.11
   water.tube([(x+.13*math.cos(t),y+.10*math.sin(t),.10) for t in [math.tau*k/16 for k in range(17)]],.012,5)
trim.emit('Carved gold tracery',gold);glass.emit('Recessed jade mullions',jade);water.emit('Cascade ribbons and foam',foam)
scene['review_status']='HOLD — interpretive intact study; action unanimated'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'asgard.blend'))
scene.frame_set(1);scene.render.resolution_percentage=75;scene.cycles.samples=20
scene.render.filepath=str(out/'preview.png')
bpy.ops.render.render(write_still=True)
# Reuse the original export method for the intact state only.
import sys
sys.path.insert(0,str(root/'spatial/asgard-crossing'))
from export_baked import export_states
export_states(out)
(out/'asgard-intact.glb').replace(out/'webgl.glb')
(out/'asgard-severed.glb').unlink()
