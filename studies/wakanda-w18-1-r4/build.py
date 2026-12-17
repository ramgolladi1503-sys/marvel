"""Refine the held Wakanda valley study with a varied, exportable grove."""
import bpy, bmesh, math, random
from pathlib import Path
from mathutils import Vector, noise
import numpy as np

out=Path(__file__).resolve().parent
root=out.parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'studies/wakanda-w18-1-r3/wakanda.blend'))
scene=bpy.context.scene
rng=random.Random(1801)
terrain=next(o for o in scene.objects if o.name.startswith('01 |'))
rng=random.Random(180104)
def material(name,color):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=.88
    return m
palette=[material('Meadow blade '+str(i),c) for i,c in enumerate([
    (.085,.17,.038),(.15,.23,.055),(.24,.29,.085),(.28,.24,.09)])]
# Blades are sampled against the actual land surface. Exclude water, steep
# slopes and the city footprint so the detail cannot float over those areas.
verts=[];faces=[];indices=[];tufts=0
for _ in range(28000):
    x=rng.uniform(-53,53);y=rng.uniform(-39,57)
    if ((x+1)/12)**2+((y-14)/19)**2<1 or (0<x<30 and 0<y<31):continue
    hit,p,n,face=terrain.ray_cast(Vector((x,y,80)),Vector((0,0,-1)))
    if not hit or n.z<.83 or p.z>4:continue
    poly=terrain.data.polygons[face]
    if terrain.data.materials[poly.material_index].name!='Valley meadow color field':continue
    z=p.z-.012
    height=rng.uniform(.14,.38)
    tone=rng.choices(range(4),weights=[3,5,3,1])[0]
    for j in range(5):
        ang=rng.random()*math.tau
        dx,dy=math.cos(ang),math.sin(ang)
        bx=x+dx*.035;by=y+dy*.035
        width=rng.uniform(.014,.028);lean=rng.uniform(.05,.14)
        h=height*rng.uniform(.65,1.12)
        k=len(verts)
        verts.extend([(bx-dy*width,by+dx*width,z),
                      (bx+dy*width,by-dx*width,z),
                      (bx+dx*lean*.35+dy*width*.55,by+dy*lean*.35-dx*width*.55,z+h*.58),
                      (bx+dx*lean*.35-dy*width*.55,by+dy*lean*.35+dx*width*.55,z+h*.58),
                      (bx+dx*lean,by+dy*lean,z+h)])
        faces.extend([(k,k+1,k+2,k+3),(k+3,k+2,k+4)])
        indices.extend([tone,tone])
    tufts+=1
mesh=bpy.data.meshes.new('Rooted meadow blades')
mesh.from_pydata(verts,[],faces);mesh.update()
obj=bpy.data.objects.new('Rooted meadow blades',mesh);bpy.context.collection.objects.link(obj)
for m in palette:mesh.materials.append(m)
for f,mi in zip(mesh.polygons,indices):f.material_index=mi
scene['meadow_tuft_count']=tufts

scene['review_status']='HOLD — interpretive valley study'
camera=scene.camera
camera.constraints.clear()
camera.animation_data_clear()
camera.data.animation_data_clear()
target=Vector((0,12,0))
camera.location=target+Vector((.65,-1,.70)).normalized()*200
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.ortho_scale=190
scene.render.resolution_x=1440;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.cycles.samples=32
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'wakanda.blend'))
scene.render.filepath=str(out/'preview.png')
bpy.ops.render.render(write_still=True)
print('MEADOW TUFTS',tufts)
