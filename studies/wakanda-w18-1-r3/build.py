"""Refine the held Wakanda valley study with a varied, exportable grove."""
import bpy, bmesh, math, random
from pathlib import Path
from mathutils import Vector, noise
import numpy as np

out=Path(__file__).resolve().parent
root=out.parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'studies/wakanda-w18-1-r2/wakanda.blend'))
scene=bpy.context.scene
rng=random.Random(1801)
terrain=next(o for o in scene.objects if o.name.startswith('01 |'))
# The imported terrain has disconnected face corners. Weld seams before smoothing.
bm=bmesh.new();bm.from_mesh(terrain.data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.001)
# The inherited GLB includes hundreds of disconnected raised surface fragments.
# They render as dark repeated specks. Remove only isolated 57-vertex grass
# fragments, retaining the connected land and the separate river strips.
bm.verts.ensure_lookup_table();bm.verts.index_update()
parent=list(range(len(bm.verts)))
def find(i):
    while parent[i]!=i:
        parent[i]=parent[parent[i]];i=parent[i]
    return i
for edge in bm.edges:
    a,b=(find(v.index) for v in edge.verts);parent[a]=b
from collections import Counter
sizes=Counter(find(i) for i in range(len(parent)))
grass_index=next(i for i,m in enumerate(terrain.data.materials) if m.name=='Grass')
remove={v for f in bm.faces if f.material_index==grass_index and sizes[find(f.verts[0].index)]==57 for v in f.verts}
bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
bm.normal_update()
for face in bm.faces:face.smooth=True
bm.to_mesh(terrain.data);bm.free();terrain.data.update()
for obj in list(scene.objects):
    if obj.name.startswith(('06 |','Sphere','Torus','Cylinder')):
        bpy.data.objects.remove(obj,do_unlink=True)

def material(name,color,metal=0,rough=.8):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    return m

# A vertex-color field survives the glTF export and breaks up uniform terrain.
field=terrain.data.color_attributes.new(name='Valley vegetation',type='FLOAT_COLOR',domain='POINT')
colors=np.empty((len(terrain.data.vertices),4),dtype=np.float32)
for i,v in enumerate(terrain.data.vertices):
    p=v.co
    broad=noise.fractal(Vector((p.x*.065,p.y*.065,2.7)),1.0,2.0,3)
    fine=noise.noise(Vector((p.x*.75,p.y*.75,8.1)))
    t=max(0,min(1,.50+.32*broad+.12*fine))
    colors[i]=(.045+.13*t,.075+.19*t,.025+.055*t,1)
field.data.foreach_set('color',colors.ravel())
grass=material('Valley meadow color field',(.12,.20,.05))
nodes=grass.node_tree.nodes;links=grass.node_tree.links
attr=nodes.new('ShaderNodeVertexColor');attr.layer_name=field.name
links.new(attr.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
for i,m in enumerate(terrain.data.materials):
    if m.name=='Grass':terrain.data.materials[i]=grass

bark=material('Grove warm bark',(.13,.065,.029))
leaves=[material('Grove foliage '+str(i),c) for i,c in enumerate([
    (.075,.16,.035),(.15,.25,.05),(.23,.30,.075),(.09,.20,.07)])]
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
bm.verts.ensure_lookup_table();bm.verts.index_update()
iv=[v.co.copy() for v in bm.verts];iff=[tuple(v.index for v in f.verts) for f in bm.faces];bm.free()
verts=[];faces=[];mats=[]
def add_face(f,mat):
    faces.append(f);mats.append(mat)
def branch(a,b,r1,r2):
    a,b=Vector(a),Vector(b);axis=(b-a).normalized()
    u=axis.cross(Vector((0,1,0))).normalized();v=axis.cross(u)
    start=len(verts);n=6
    for pos,r in [(a,r1),(b,r2)]:
        for j in range(n):
            t=math.tau*j/n;verts.append(pos+r*(u*math.cos(t)+v*math.sin(t)))
    for j in range(n):
        k=(j+1)%n;add_face((start+j,start+k,start+n+k,start+n+j),0)
def crown(center,scale,mat):
    start=len(verts);center=Vector(center)
    for v in iv:
        d=rng.uniform(.88,1.12)
        verts.append(center+Vector((v.x*scale[0]*d,v.y*scale[1]*d,v.z*scale[2]*d)))
    for f in iff:add_face(tuple(start+j for j in f),mat)

# Group trees along a few valley groves. Exclude water, city and steep rock.
groves=[(-28,-12),(-32,12),(-15,27),(28,-12),(32,25),(0,-24),(-21,4)]
count=0
for gx,gy in groves:
    for _ in range(34):
        x=rng.gauss(gx,5.1);y=rng.gauss(gy,4.5)
        if ((x+1)/12)**2+((y-14)/19)**2<1 or (0<x<30 and 0<y<31):continue
        hit,loc,n,face=terrain.ray_cast(Vector((x,y,80)),Vector((0,0,-1)))
        if not hit or n.z<.78 or loc.z>4:continue
        poly=terrain.data.polygons[face]
        mat=terrain.data.materials[poly.material_index]
        if mat!=grass:continue
        z=loc.z-.04;s=rng.uniform(.75,1.45)
        base=Vector((x,y,z));fork=base+Vector((.12*s,0,1.3*s))
        branch(base,fork,.15*s,.09*s)
        phase=rng.random()*math.tau
        for j in range(4):
            t=phase+j*math.tau/4
            end=fork+Vector((math.cos(t)*.85*s,math.sin(t)*.85*s,rng.uniform(.55,1.0)*s))
            branch(fork,end,.075*s,.03*s)
            crown(end,(.85*s,.8*s,.53*s),1+rng.randrange(4))
        crown(fork+Vector((0,0,1.2*s)),(.95*s,.95*s,.65*s),1+rng.randrange(4))
        count+=1
mesh=bpy.data.meshes.new('Branched valley grove')
mesh.from_pydata(verts,[],faces);mesh.update()
obj=bpy.data.objects.new('Branched valley grove',mesh);bpy.context.collection.objects.link(obj)
for m in [bark]+leaves:mesh.materials.append(m)
for f,mi in zip(mesh.polygons,mats):f.material_index=mi;f.use_smooth=True
scene['grove_tree_count']=count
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
print('GROVE TREES',count)
