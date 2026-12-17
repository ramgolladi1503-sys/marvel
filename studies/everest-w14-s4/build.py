import bpy, math
import numpy as np
from pathlib import Path
from mathutils import Vector, noise
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
def mat(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.78
 return m
rock=mat('Slate and snow',(.35,.38,.4))
n=rock.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name='Altitude'
rock.node_tree.links.new(n.outputs['Color'],rock.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
base=mat('Cutaway basalt',(.09,.12,.14));rim=mat('Warm rim',(.58,.31,.07))
N=384;R=160;v=[(0,0,0)];f=[]
def height(x,y):
 # Warped, intersecting ridgelines produce an alpine silhouette and gullies.
 w=noise.noise_vector(Vector((x*.24,y*.24,4.2)))
 xx=x+.52*w.x;yy=y+.52*w.y
 peaks=[(-.6,1.25,4.9,4.5,4.0),(-3.5,-.9,3.1,3.0,3.3),
        (2.8,1.0,3.35,3.3,3.5),(.8,-2.6,2.7,3.1,2.5)]
 h=0
 for px,py,top,rx,ry in peaks:
  d=math.sqrt(((xx-px)/rx)**2+((yy-py)/ry)**2)
  h=max(h,top*max(0,1-d)**1.12)
 rid=noise.ridged_multi_fractal(Vector((xx*.82,yy*.82,2.7)),1.05,2.15,5,1.0,2.0)
 fine=noise.fractal(Vector((x*3.2,y*3.2,9.3)),1.1,2,3)
 edge=max(0,1-(x/7)**2-(y/6)**2)
 return -.10+max(0,(h*(.69+.27*rid)+.12*rid+.06*fine)*min(1,edge*5))
v[0]=(0,0,height(0,0))
for j in range(1,R+1):
 r=j/R
 for i in range(N):
  t=math.tau*i/N;x=7*r*math.cos(t);y=6*r*math.sin(t)
  v.append((x,y,height(x,y)))
for i in range(N):f.append((0,1+i,1+(i+1)%N))
for j in range(R-1):
 for i in range(N):
  a=1+j*N+i;b=1+j*N+(i+1)%N;f.append((a,a+N,b+N,b))
m=bpy.data.meshes.new('Ridged alpine terrain');m.from_pydata(v,[],f);m.update()
o=bpy.data.objects.new(m.name,m);s.collection.objects.link(o);m.materials.append(rock)
col=m.color_attributes.new(name='Altitude',type='FLOAT_COLOR',domain='POINT')
normals=np.empty((len(m.vertices),3),dtype=np.float32)
m.vertices.foreach_get('normal',normals.ravel())
colors=np.empty((len(v),4),dtype=np.float32)
for i,(x,y,z) in enumerate(v):
 slope=max(0,min(1,(normals[i,2]-.40)/.38))
 altitude=max(0,min(1,(z-.65)/1.8))
 grain=noise.noise(Vector((x*4,y*4,z*4)))*.035
 snow=max(0,min(1,altitude*slope*1.45))
 colors[i]=(.105+.69*snow+grain,.13+.71*snow+grain,.15+.72*snow+grain,1)
col.data.foreach_set('color',colors.ravel())
for p in m.polygons:p.use_smooth=True
v=[];f=[]
for j,(r,z) in enumerate([(1,-.10),(1,-.30),(.97,-.58),(.9,-.9),(.6,-1.1)]):
 for i in range(N):
  t=math.tau*i/N;v.append((7*r*math.cos(t),6*r*math.sin(t),z))
for j in range(4):
 for i in range(N):
  a=j*N+i;b=j*N+(i+1)%N;f.append((a,b,b+N,a+N))
m=bpy.data.meshes.new('Geological cutaway');m.from_pydata(v,[],f);m.update()
o=bpy.data.objects.new(m.name,m);s.collection.objects.link(o);m.materials.append(base)
bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.004,major_segments=N,minor_segments=8,location=(0,0,-.10))
o=bpy.context.object;o.scale=(7,6,1);o.data.materials.append(rim)
def light(loc,c,p,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.color=c;o.data.energy=p;o.data.size=size;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
light((4,-5,9),(1,.78,.5),1800,5);light((-6,2,6),(.3,.7,1),1300,4)
bpy.ops.object.camera_add(location=(10,-14,10));cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=18;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True
s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'everest.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
