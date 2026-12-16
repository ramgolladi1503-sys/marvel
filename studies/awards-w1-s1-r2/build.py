"""Editable interpretive casino ballroom for w1-s1. Blender 5.3."""
import bpy, bmesh, math, hashlib, random
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
assert hashlib.sha256((ROOT/'models/set_venue.glb').read_bytes()).hexdigest()=='7ede1158d72d238ad4a35b2ed5a31c721dbf269828db0cce31cb9f3ba43ea749'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def material(name,col,metal=0,rough=.5,emission=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if emission:p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=emission
 return m
brass=material('Brushed brass',(.57,.32,.075),.72,.29)
gold=material('Polished award gold',(.82,.53,.16),.82,.23)
walnut=material('Dark walnut',(.095,.035,.016),.13,.46)
marble=material('Warm ivory stone',(.46,.32,.19),.14,.52)
teal=material('Petrol velvet',(.012,.12,.14),.04,.78)
wine=material('Wine velvet',(.21,.018,.038),.01,.85)
black=material('Black lacquer',(.018,.024,.028),.38,.27)
light=material('Amber practical light',(.95,.48,.11),.25,.3,3)
# Original tiled PBR maps are packed in the editable master and GLB.
for m,name in [(walnut,'walnut'),(marble,'ivory'),(teal,'velvet'),(wine,'drape')]:
 p=m.node_tree.nodes.get('Principled BSDF')
 for kind in ['color','normal']:
  image=bpy.data.images.load(str(OUT/'textures'/(name+'-'+kind+'.png')),check_existing=True)
  node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=image
  if kind=='color':m.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color'])
  else:
   image.colorspace_settings.name='Non-Color';normal=m.node_tree.nodes.new('ShaderNodeNormalMap')
   normal.inputs['Strength'].default_value=.22
   m.node_tree.links.new(node.outputs['Color'],normal.inputs['Color']);m.node_tree.links.new(normal.outputs['Normal'],p.inputs['Normal'])
class Batch:
 def __init__(self):self.v=[];self.f=[];self.mi=[];self.m=[]
 def face(self,pts,m):
  if m not in self.m:self.m.append(m)
  i=len(self.v);self.v.extend(tuple(p) for p in pts);self.f.append(tuple(range(i,i+len(pts))));self.mi.append(self.m.index(m))
 def box(self,x,y,z,w,d,h,m,b=.06):
  b=min(b,w/4,d/4,h/3)
  def ring(zz,s):
   X=w/2-s;Y=d/2-s;c=min(b,X/2,Y/2)
   return [(x+a,y+q,zz) for a,q in [(-X+c,-Y),(X-c,-Y),(X,-Y+c),(X,Y-c),(X-c,Y),(-X+c,Y),(-X,Y-c),(-X,-Y+c)]]
  r=[ring(z-h/2,b),ring(z-h/2+b,0),ring(z+h/2-b,0),ring(z+h/2,b)]
  self.face(r[0][::-1],m);self.face(r[-1],m)
  for a,c in zip(r,r[1:]):
   for i in range(8):j=(i+1)%8;self.face([a[i],a[j],c[j],c[i]],m)
 def tube(self,pts,r,m,n=8):
  rings=[]
  for i,p in enumerate(pts):
   t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
   u=t.cross(Vector((0,0,1)))
   if u.length<.001:u=t.cross(Vector((0,1,0)))
   u.normalize();v=t.cross(u).normalized()
   rings.append([Vector(p)+r*(u*cos(tau*k/n)+v*sin(tau*k/n)) for k in range(n)])
  for a,c in zip(rings,rings[1:]):
   for i in range(n):j=(i+1)%n;self.face([a[i],a[j],c[j],c[i]],m)
 def radial(self,x,y,z,profile,m,n=48):
  rings=[[(x+r*cos(tau*k/n),y+r*sin(tau*k/n),z+h) for k in range(n)] for h,r in profile]
  for a,c in zip(rings,rings[1:]):
   for i in range(n):j=(i+1)%n;self.face([a[i],a[j],c[j],c[i]],m)
  self.face(rings[0][::-1],m);self.face(rings[-1],m)
 def finish(self,name,smooth=False):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
  ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
  for m in self.m:me.materials.append(m)
  for p,i in zip(me.polygons,self.mi):p.material_index=i
  if smooth:
   bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bm.to_mesh(me);bm.free();me.update()
   for p in me.polygons:p.use_smooth=True
  uv=me.uv_layers.new(name='UVMap')
  for poly in me.polygons:
   axis=max(range(3),key=lambda i:abs(poly.normal[i]))
   for li in poly.loop_indices:
    co=me.vertices[me.loops[li].vertex_index].co
    uv.data[li].uv=((co.y if axis==0 else co.x)*.7,(co.y if axis==2 else co.z)*.7)
  return ob
# Circular floating cutaway. The oval-free plan preserves the full seating footprint.
cyan=material('Cyan perimeter light',(.035,.73,.88),.45,.24,3.0)
amber=material('Gold perimeter light',(.95,.43,.055),.55,.25,3.0)
b=Batch()
b.radial(0,0,-2.05,[(0,13.8),(.20,14.7),(.64,15.8),(1.12,16.25),(1.48,16.45),(1.65,16.45)],black,192)
b.radial(0,0,-.48,[(0,16.44),(.12,16.53),(.23,16.53)],brass,192)
b.radial(0,0,-.25,[(0,16.48),(.13,16.45),(.18,16.35)],walnut,192)
b.radial(0,0,-.075,[(0,16.35),(.16,16.33)],walnut,192)
# Recessed mineral layers beneath the deck.
for z,r in [(-1.75,14.65),(-1.38,15.35),(-.99,16.03)]:
 b.tube([(r*cos(tau*i/192),r*sin(tau*i/192),z) for i in range(193)],.045,brass,6)
for side,m in [(0,cyan),(1,amber)]:
 b.tube([(16.52*cos(2.25+side*pi+pi*i/96),16.52*sin(2.25+side*pi+pi*i/96),-.23) for i in range(97)],.105,m,8)
# Fine circular inlay on the continuous deck.
b.tube([(15.65*cos(tau*i/192),15.65*sin(tau*i/192),.088) for i in range(193)],.026,brass,6)
# Geometric carpet inlay along the central aisle.
b.box(0,-3,.10,2.1,17,.06,wine,.02)
for x in [-1.02,1.02]:b.box(x,-3,.14,.035,17,.015,brass,.005)
for y in [v*.6-11 for v in range(26)]:
 for x in [-.60,.60]:
  b.tube([(x-.10,y,.15),(x,y+.16,.15),(x+.10,y,.15),(x,y-.16,.15),(x-.10,y,.15)],.012,brass,5)
b.finish('01 | Cutaway base and carpet')
# Tiered stage and architectural trim.
b=Batch()
for z,w,d,m in [(.21,17,6,walnut),(.34,16.7,5.8,brass),(.47,16.4,5.6,walnut),(.60,16.1,5.4,brass),(.72,15.8,5.2,marble)]:
 b.box(0,8,z,w,d,.19,m,.07)
for i in range(3):
 b.box(0,4.6+i*.31,.17+i*.16,5.4-i*.35,.75,.18,walnut,.04)
 b.box(0,4.28+i*.31,.25+i*.16,5.3-i*.35,.035,.04,brass,.008)
# Rear wall, fluted pilasters and deco fan relief.
b.box(0,11,.3+4.3,20.5,.38,8.6,walnut)
for x in [-9.5,-7.5,7.5,9.5]:
 b.box(x,10.67,4.5,.72,.48,8.5,marble)
 for j in range(5):
  b.box(x+(j-2)*.12,10.38,4.5,.035,.045,7.6,brass,.01)
 b.box(x,10.5,1.1,.98,.65,.25,brass)
 b.box(x,10.5,8.25,1.02,.65,.35,brass)
for x in [-10.1,10.1]:
 b.box(x,6,2.9,.25,10,5.8,walnut)
 for y in [2,4,6,8,10]:
  b.box(x*.986,y,3.0,.32,.18,5.5,brass)
# Stepped proscenium frame, interior curtain face.
for x in [-6.75,6.75]:
 for j in range(3):
  b.box(x+(1 if x>0 else -1)*j*.17,10.33-j*.1,4.55,.14,.32,7.6,brass)
for j in range(4):
 b.box(0,10.28-j*.05,8.18+j*.17,14.1+j*.38,.35,.13,brass)
# Pleated velvet curtain across the rear wall.
for k in range(200):
 x=-6.5+k*13/200;x1=x+13/200
 def cy(x):return 10.15+.13*cos(x*15)+.045*cos(x*30)
 b.face([(x,cy(x),.85),(x1,cy(x1),.85),(x1,cy(x1),8.1),(x,cy(x),8.1)],wine)
for x in [-6.15,6.15]:
 for z in [2.2,2.35]:
  b.tube([(x-.38,9.95,z),(x+.38,9.95,z)],.055,gold)
b.finish('02 | Stage, fluted architecture and velvet drape')
# Casino ballroom ornament. Repeated sunburst reliefs and stepped fan panels.
b=Batch()
for center in [-8.5,8.5]:
 for z in [2.3,6.8]:
  b.box(center,10.42,z,1.45,.10,1.4,black,.04)
  for j in range(9):
   a=pi*(j+1)/10
   b.tube([(center,10.31,z-.52),(center+.60*cos(a),10.31,z-.52+1.0*sin(a))],.025,brass,6)
for side in [-1,1]:
 x=side*9.91
 for y in [2.8,4.8,6.8,8.8]:
  # Raised lozenges and fine horizontal fillets on side panels.
  for z in [1.5,3.5,5.45]:
   b.tube([(x,y-.42,z),(x,y,z+.38),(x,y+.42,z),(x,y,z-.38),(x,y-.42,z)],.025,brass,6)
  b.tube([(x,y-.8,4.8),(x,y+.8,4.8)],.035,brass,6)
 # Hanging tiered lamps at the room edges, clear of the camera path.
 x=side*7.8;y=1.5
 b.tube([(side*9.98,y,5.8),(side*9.3,y,6.3),(x,y,6.4)],.045,brass)
 b.radial(x,y,5.8,[(0,.36),(.10,.49),(.18,.64),(.30,.65),(.45,.36),(.6,.21)],brass)
 b.radial(x,y,5.52,[(0,.12),(.15,.37),(.27,.42)],light)
 for j in range(16):
  a=tau*j/16
  b.tube([(x+.56*cos(a),y+.56*sin(a),5.96),(x+.48*cos(a),y+.48*sin(a),5.58)],.026,gold,6)
b.finish('06 | Deco relief and suspended practicals')
# Seating is assembled in banks with a clear central aisle.
for bank in [-1,1]:
 b=Batch()
 for row in range(9):
  y=-10.4+row*1.55;z=.15+row*.018
  for seat in range(6):
   x=bank*(1.72+seat*1.25)
   yy=y+.019*x*x
   b.box(x,yy,z+.36,.12,.35,.62,black)
   b.box(x,yy,z+.64,.96,.82,.19,teal,.07)
   b.box(x,yy-.36,z+1.04,.96,.22,.76,teal,.075)
   b.box(x,yy-.47,z+1.43,.95,.055,.055,brass,.012)
   for dx in [-.51,.51]:
    b.box(x+dx,yy,z+.93,.085,.8,.09,walnut,.025)
    b.tube([(x+dx,yy+.24,z+.39),(x+dx,yy+.24,z+.88)],.03,brass,5)
 b.finish('03 | Seating bank '+('west' if bank<0 else 'east'))
# Award is an original abstract sculptural object, without logos or text.
b=Batch()
b.box(0,7.8,.94,1.8,1.45,.28,black)
b.box(0,7.8,1.07,1.65,1.32,.09,brass)
b.box(0,7.8,1.58,1.15,.94,.94,walnut,.09)
b.box(0,7.8,2.06,1.42,1.15,.16,marble)
b.radial(0,7.8,2.14,[(0,.30),(.09,.31),(.14,.22),(.35,.16),(.65,.12),(.72,.23)],gold)
# Two twisting open arcs frame the central polished drop.
for side in [-1,1]:
 pts=[]
 for i in range(41):
  t=i/40
  pts.append((side*.45*sin(pi*t)**.8,7.8+.06*sin(t*pi*2),2.79+t*1.14))
 b.tube(pts,.052,gold,8)
b.radial(0,7.8,2.85,[(0,.06),(.22,.18),(.42,.20),(.63,.13),(.78,.025)],gold,32)
b.finish('04 | Award and plinth',True)
# Wall sconces and stage floor lighting.
b=Batch()
for x in [-9.45,-7.45,7.45,9.45]:
 b.box(x,10.06,5,.26,.20,1.1,light)
 b.box(x,9.99,4.42,.38,.34,.12,brass)
for x in [i*1.05-7 for i in range(14)]:
 b.radial(x,5.45,.82,[(0,.105),(.04,.105),(.05,.07)],light,16)
b.finish('05 | Practical fixtures')
# Original stylized adult stand-in, static gesture toward the award.
skin=material('Warm skin',(.32,.16,.09),0,.58)
suit=material('Midnight formal wool',(.025,.043,.065),.05,.74)
shirt=material('Ivory shirt',(.72,.66,.52),.02,.62)
hair=material('Dark hair',(.035,.023,.016),.02,.7)
def oval(name,loc,scale,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc)
 o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(mat)
 for p in o.data.polygons:p.use_smooth=True
 return o
def limb(name,a,b,r,mat):
 a,b=Vector(a),Vector(b);v=b-a
 o=oval(name,(a+b)/2,(r,r,v.length/2+r*.45),mat)
 o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
x=2.0;y=7.5;z=.83
for dx in [-.27,.27]:
 oval('Formal shoe',(x+dx,y-.12,z+.14),(.18,.34,.14),black)
 limb('Trouser',(x+dx,y,z+.28),(x+dx*.8,y,z+1.65),.19,suit)
oval('Jacket',(x,y,z+2.08),(.53,.30,.72),suit)
oval('Shirt collar',(x,y-.01,z+2.62),(.27,.24,.13),shirt)
oval('Head',(x,y-.02,z+2.99),(.30,.29,.39),skin)
oval('Hair',(x,y+.025,z+3.20),(.31,.29,.22),hair)
for a,b,c in [((x-.42,y,z+2.45),(x-.72,y-.12,z+2.05),(x-1.05,y-.37,z+2.21)),((x+.42,y,z+2.45),(x+.55,y,z+1.85),(x+.49,y-.12,z+1.43))]:
 limb('Sleeve',a,b,.18,suit);limb('Cuff',b,c,.15,suit);oval('Hand',c,(.13,.13,.18),skin)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1100;scene.render.resolution_y=700;scene.render.resolution_percentage=100
world=bpy.data.worlds.new('Ballroom ambience');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.16,.20,.26,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.45
# The camera sees a solid dark studio background while surfaces retain ambient fill.
nodes=world.node_tree.nodes;links=world.node_tree.links
darkbg=nodes.new('ShaderNodeBackground');darkbg.inputs['Color'].default_value=(.00152,.00243,.0056,1);darkbg.inputs['Strength'].default_value=1
lp=nodes.new('ShaderNodeLightPath');mix=nodes.new('ShaderNodeMixShader')
links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);links.new(nodes.get('Background').outputs[0],mix.inputs[1]);links.new(darkbg.outputs[0],mix.inputs[2])
links.new(mix.outputs[0],nodes.get('World Output').inputs['Surface'])
def area(name,loc,col,power,size,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=col;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Cyan cutaway rim',(-18,-5,8),(.08,.65,1),2500,9,(0,0,0))
area('Gold cutaway rim',(16,5,9),(1,.56,.16),3000,9,(0,0,0))
area('Warm stage key',(0,5,9),(1,.65,.34),2800,6,(0,8,1))
area('Cool aisle fill',(-6,-6,8),(.36,.70,1),1900,8,(0,3,1))
area('Curtain wash',(6,6,7),(1,.43,.19),1400,5,(0,10,4))
camdata=bpy.data.cameras.new('Ballroom camera');camdata.type='ORTHO';camdata.ortho_scale=40
cam=bpy.data.objects.new('Ballroom camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
focus=bpy.data.objects.new('Focus | stage award',None);scene.collection.objects.link(focus)
con=cam.constraints.new('TRACK_TO');con.target=focus;con.track_axis='TRACK_NEGATIVE_Z';con.up_axis='UP_Y'
rail=[(1,(28,-34,24),(0,0,1.5)),(86,(28,-34,24),(0,0,1.5)),(132,(6,-13,6.5),(0,7.8,3))]
for f,pos,look in rail:
 cam.location=pos;cam.keyframe_insert(data_path='location',frame=f)
 focus.location=look;focus.keyframe_insert(data_path='location',frame=f)
scene.frame_start=1;scene.frame_end=132;scene.render.fps=24;scene.frame_set(1)
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'awards.blend'))
objs=[o for o in scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=objs[0]
bpy.ops.object.join();ob=bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'webgl.glb'),export_format='GLB',use_selection=True,export_cameras=False,export_lights=False,export_animations=False)
bpy.ops.wm.open_mainfile(filepath=str(OUT/'awards.blend'))
scene=bpy.context.scene
for f in [86]:
 scene.frame_set(f);scene.render.filepath=str(OUT/'preview.png');bpy.ops.render.render(write_still=True)
