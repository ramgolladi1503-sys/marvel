import bpy,math,random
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

# Layered opera-house details, kept separately editable.
rng=random.Random(6101)
plaster=material('Carved plaster',(.47,.29,.15))
ruby=material('Oxblood velvet',(.18,.008,.025))
bronze=material('Patinated bronze',(.17,.085,.035),.7)
def curve(n,coords,rad,ma):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=rad;cu.bevel_resolution=3
 sp=cu.splines.new('POLY');sp.points.add(len(coords)-1)
 for p,c in zip(sp.points,coords):p.co=(*c,1)
 ob=bpy.data.objects.new(n,cu);bpy.context.collection.objects.link(ob);ob.data.materials.append(ma)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 bpy.ops.object.convert(target='MESH')
def bead(n,loc,scale,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=loc)
 ob=bpy.context.object;ob.name=n;ob.scale=scale;ob.data.materials.append(ma)
 for p in ob.data.polygons:p.use_smooth=True
# Fluted pilasters and carved rosettes frame the stage.
for x in [-2.86,2.86]:
 for j in range(7):
  xx=x+(j-3)*.025
  curve('Pilaster flute',[(xx,2.855,.45),(xx,2.855,3.20)],.012,gold)
 for z in [.45,3.22]:
  bead('Carved capital',(x,2.83,z),(.20,.08,.10),plaster)
for j in range(31):
 x=-2.75+j*5.5/30
 bead('Cornice bead',(x,2.85,3.56),(.044,.035,.044),gold)
# A sculpted oval cartouche above the proscenium.
curve('Cartouche frame',[(.40*math.cos(t*math.tau/64),2.83,3.68+.16*math.sin(t*math.tau/64)) for t in range(65)],.026,gold)
bead('Cartouche inset',(0,2.86,3.68),(.32,.04,.12),ruby)
# Continuous gilded side balconies and railings curve toward the auditorium.
for side in [-1,1]:
 for level in [1.15,2.05]:
  path=[]
  for i in range(31):
   t=i/30
   x=side*(3.65-.58*t*t);y=-1.8+4.6*t
   path.append((x,y,level))
  curve('Balcony lower moulding',path,.08,wood)
  curve('Balcony gilt lip',[(x,y,z+.10) for x,y,z in path],.026,gold)
  curve('Balcony handrail',[(x,y,z+.55) for x,y,z in path],.036,gold)
  for i,(x,y,z) in enumerate(path):
   if i%2:continue
   curve('Baluster',[(x,y,z+.09),(x,y,z+.52)],.024,bronze)
   bead('Baluster collar',(x,y,z+.33),(.045,.045,.08),gold)
# Curved seat-end armrests and aisle lighting.
for row in range(4):
 radius=2.2+row*.62
 for col in range(9):
  a=(col-4)*.16;x=radius*math.sin(a);y=1.15-radius*math.cos(a);z=.09+row*.12
  for side in [-1,1]:
   xx=x+side*.19*math.cos(a);yy=y+side*.19*math.sin(a)
   curve('Seat arm',[(xx,yy-.11,z+.25),(xx,yy-.09,z+.42),(xx,yy+.11,z+.44)],.024,bronze)
   bead('Arm cap',(xx,yy+.10,z+.44),(.045,.065,.025),wood)
# Carved stage apron with inset trim and small warm footlights.
for i in range(23):
 x=-2.65+i*5.3/22
 bead('Footlight housing',(x,1.08,.34),(.065,.055,.045),gold)
for x in [-2.20,2.20]:
 curve('Curtain tie cord',[(x+.50*math.cos(t*math.pi/20),3.00-.08*math.sin(t*math.pi/20),1.48-.22*math.sin(t*math.pi/20)) for t in range(21)],.035,gold)
# A darker backing and recessed panels give the stage depth.
for i in range(5):
 x=(i-2)*.78
 box('Rear stage inset',(x,3.33,1.75),(.70,.06,2.45),wood)
 for z in [.59,2.91]:box('Inset trim',(x,3.28,z),(.67,.05,.035),gold)


# Solid balcony fronts support the rails and define the cutaway section.
def loft(name, sections, ma):
 verts=[v for ring in sections for v in ring];n=len(sections[0]);faces=[]
 for i in range(len(sections)-1):
  for j in range(n):faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
 faces.extend([tuple(range(n-1,-1,-1)),tuple((len(sections)-1)*n+j for j in range(n))])
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);ob.data.materials.append(ma)
 return ob
for side in [-1,1]:
 for level in [1.15,2.05]:
  sections=[]
  for i in range(31):
   t=i/30;x=side*(3.65-.58*t*t);y=-1.8+4.6*t
   sections.append([(x-.07,y,level-.48),(x+.07,y,level-.48),(x+.07,y,level),(x-.07,y,level)])
  loft('Carved balcony fascia',sections,wood)
  for i in range(1,15):
   t=i/15;x=side*(3.65-.58*t*t);y=-1.8+4.6*t
   bead('Gilt relief',(x-side*.075,y,level-.23),(.036,.09,.12),gold)
 # Lower supporting wall follows the same cutaway.
 sections=[]
 for i in range(31):
  t=i/30;x=side*(3.65-.58*t*t);y=-1.8+4.6*t
  sections.append([(x-.09,y,0),(x+.09,y,0),(x+.09,y,.72),(x-.09,y,.72)])
 loft('Auditorium side wall',sections,stone)
# Carpeted stepped seating terraces, with fine continuous nosings.
for row in range(4):
 r=2.2+row*.62;z=.075+row*.12
 sections=[]
 for i in range(45):
  a=-.78+1.56*i/44
  sections.append([(rr*math.sin(a),1.15-rr*math.cos(a),zz)
                   for rr,zz in [(r-.29,.015),(r+.29,.015),(r+.29,z),(r-.29,z)]])
 loft('Carpeted seating terrace',sections,vel)
 curve('Terrace nosing',[( (r+.28)*math.sin(a),1.15-(r+.28)*math.cos(a),z+.008)
                         for a in [-.78+1.56*i/44 for i in range(45)]],.012,bronze)
# Subtle, high-frequency surface grain on polished and woven materials.
for m in [wood,vel,ruby,stone,plaster,bronze]:
 nodes=m.node_tree.nodes;links=m.node_tree.links;p=nodes.get('Principled BSDF')
 tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=180 if m in [vel,ruby] else 48
 tex.inputs['Detail'].default_value=3
 ramp=nodes.new('ShaderNodeValToRGB');base=tuple(m.diffuse_color[:3])
 ramp.color_ramp.elements[0].color=(*[v*.65 for v in base],1)
 ramp.color_ramp.elements[1].color=(*[min(1,v*1.25) for v in base],1)
 links.new(tex.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs['Color'],p.inputs['Base Color'])
 p.inputs['Roughness'].default_value=.68 if m in [vel,ruby] else .40

def light(loc,c,p,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=p;o.data.color=c;o.data.size=size;o.rotation_euler=(Vector((0,1,1))-o.location).to_track_quat('-Z','Y').to_euler()
light((0,-4,7),(1,.72,.4),1500,5);light((-5,0,4),(.08,.65,1),950,4);light((0,3,5),(1,.34,.12),450,2)
bpy.ops.object.camera_add(location=(9,-13,10))
cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.3))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=15
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=32;s.render.threads_mode='FIXED';s.render.threads=4
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.007,1)
s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100
s['source_event']='w61-s1';s['status']='PROVISIONAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'theatre.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
