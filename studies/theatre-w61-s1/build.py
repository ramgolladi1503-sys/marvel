import bpy,math
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def material(name,c,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.42
 n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=48
 b=m.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.16;b.inputs['Distance'].default_value=.025
 m.node_tree.links.new(n.outputs['Fac'],b.inputs['Height']);m.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal'])
 return m
wood=material('Walnut',(.14,.045,.018))
vel=material('Wine velvet',(.24,.016,.037))
gold=material('Antique brass',(.58,.31,.075),.72)
stone=material('Warm limestone',(.32,.19,.09))
dark=material('Dark enamel',(.02,.03,.04),.55)
def box(n,loc,dim,m,angle=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=n;o.dimensions=dim;o.rotation_euler.z=angle
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(m)
 b=o.modifiers.new('Rounded edges','BEVEL');b.width=.025;b.segments=2
 o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
bpy.ops.mesh.primitive_cylinder_add(vertices=160,radius=5.3,depth=.55,location=(0,0,-.3))
bpy.context.object.data.materials.append(dark)
bpy.ops.mesh.primitive_torus_add(major_radius=5.27,minor_radius=.035,major_segments=160,minor_segments=12,location=(0,0,-.04))
bpy.context.object.data.materials.append(gold)
box('Stage deck',(0,2.2,.12),(5.7,2.3,.24),wood)
for i in range(13):
 box('Stage board',(-2.65+i*.44,2.2,.26),(.425,2.25,.04),wood)
box('Stage back wall',(0,3.45,1.8),(5.9,.18,3.6),stone)
# Pleated fabric surface with continuous folds.
def curtain(cx,width,z0,z1,y):
 verts=[];faces=[];N=80
 for i in range(N+1):
  x=cx-width/2+width*i/N
  d=.10*math.cos(i/N*math.pi*20)
  verts.extend([(x,y+d,z0+.04*math.cos(i/N*math.pi*20)),(x,y+d,z1)])
 for i in range(N):faces.append((2*i,2*i+2,2*i+3,2*i+1))
 mesh=bpy.data.meshes.new('Pleated fabric');mesh.from_pydata(verts,[],faces);mesh.update()
 o=bpy.data.objects.new('Velvet curtain',mesh);bpy.context.collection.objects.link(o);o.data.materials.append(vel)
 for p in mesh.polygons:p.use_smooth=True
curtain(-2.2,1.2,.32,3.5,3.1);curtain(2.2,1.2,.32,3.5,3.1)
curtain(0,5.6,3.15,3.58,3.06)
for x in [-2.9,2.9]:
 box('Proscenium pier',(x,3.1,1.8),(.23,.42,3.6),wood)
 for z in [.2,3.4]:box('Capital',(x,3.1,z),(.36,.5,.17),gold)
box('Proscenium cornice',(0,3.1,3.65),(6.1,.44,.22),gold)
# Curved seating faces the stage. Each row rises toward the rear.
for row in range(4):
 radius=2.2+row*.62
 for col in range(9):
  angle=(col-4)*.16
  x=radius*math.sin(angle);y=1.15-radius*math.cos(angle);z=.09+row*.12
  rot=angle
  box('Seat pedestal',(x,y,z+.11),(.14,.18,.22),dark,rot)
  box('Velvet cushion',(x,y,z+.25),(.37,.34,.12),vel,rot)
  dx=math.sin(rot)*.16;dy=-math.cos(rot)*.16
  box('Seat back',(x+dx,y+dy,z+.46),(.38,.10,.39),vel,rot)
  box('Back rail',(x+dx,y+dy,z+.66),(.39,.11,.035),gold,rot)
def light(loc,c,p,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=p;o.data.color=c;o.data.size=size;o.rotation_euler=(Vector((0,1,1))-o.location).to_track_quat('-Z','Y').to_euler()
light((0,-4,7),(1,.72,.4),1000,5);light((-5,0,4),(.08,.65,1),700,4)
bpy.ops.object.camera_add(location=(9,-13,10))
cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.3))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=15
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=24;s.render.threads_mode='FIXED';s.render.threads=4
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.007,1)
s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100
s['source_event']='w61-s1';s['status']='PROVISIONAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'theatre.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
