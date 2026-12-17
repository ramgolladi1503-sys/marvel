"""New York 2012 branch with an interpretive spatial portal, without action."""
import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
root=out.parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'studies/newyork-w6-s8-r2/newyork.blend'))
scene=bpy.context.scene
geo=bpy.data.collections['MANHATTAN_STUDY']
m=bpy.data.materials.new('Portal luminous filaments');m.use_nodes=True
p=m.node_tree.nodes.get('Principled BSDF')
p.inputs['Base Color'].default_value=(.025,.38,.65,1)
p.inputs['Emission Color'].default_value=(.015,.42,.85,1)
p.inputs['Emission Strength'].default_value=3
p.inputs['Roughness'].default_value=.25
v=[];f=[]
def tube(points,r,n=7):
    start=len(v)
    for i,p in enumerate(points):
        p=Vector(p);t=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])).normalized()
        u=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((0,1,0)))
        u.normalize();w=t.cross(u)
        for j in range(n):
            a=math.tau*j/n;v.append(p+r*(u*math.cos(a)+w*math.sin(a)))
    for i in range(len(points)-1):
        for j in range(n):
            a=start+i*n+j;b=start+i*n+(j+1)%n;f.append((a,b,b+n,a+n))
# Interlaced luminous rings hover above the tower crown.
for strand in range(5):
    pts=[]
    for i in range(193):
        t=math.tau*i/192
        r=1.75+.10*math.sin(7*t+strand*math.tau/5)
        z=9.65+.13*math.cos(7*t+strand*math.tau/5)
        pts.append((r*math.cos(t),r*math.sin(t),z))
    tube(pts,.035 if strand else .055)
for j in range(14):
    pts=[]
    for i in range(65):
        u=i/64;t=math.tau*j/14+u*1.65
        r=.12+1.54*u
        pts.append((r*math.cos(t),r*math.sin(t),9.65+.045*math.sin(u*math.tau*2+j)))
    tube(pts,.014,5)
mesh=bpy.data.meshes.new('Spatial portal filaments');mesh.from_pydata(v,[],f);mesh.update()
obj=bpy.data.objects.new(mesh.name,mesh);geo.objects.link(obj);mesh.materials.append(m)
for face in mesh.polygons:face.use_smooth=True
cam=scene.camera
cam.animation_data_clear();cam.data.animation_data_clear()
cam.location=(20,-30,21)
cam.rotation_euler=(Vector((0,0,4.5))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=29
scene['source_event']='w6-9';scene['review_status']='HOLD'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'newyork.blend'))
sys.path.insert(0,str(out))
from export_baked import export_geometry
export_geometry(geo,out/'webgl.glb')
scene.render.resolution_x=1440;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.filepath=str(out/'preview.png')
bpy.ops.render.render(write_still=True)
pts=[o.matrix_world@Vector(c) for o in geo.objects if o.type=='MESH' for c in o.bound_box]
pts=[(v.x,v.z,-v.y) for v in pts]
bounds={'min':[min(v[i] for v in pts) for i in range(3)],'max':[max(v[i] for v in pts) for i in range(3)]}
(out/'webgl.json').write_text(json.dumps({'file':'webgl.glb','bounds':bounds,'sourceId':'w6-9'},indent=2)+'\n')
