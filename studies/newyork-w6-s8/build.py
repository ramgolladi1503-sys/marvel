import bpy, random, math
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
rng=random.Random(2012)
def material(name,c,metal=0,rough=.5,em=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1)
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=em
 return m
stone=material('Limestone',(.28,.21,.15))
brick=material('Terracotta',(.21,.085,.046))
steel=material('Weathered steel',(.065,.095,.12),.65)
glass=material('Blue glass',(.035,.14,.21),.55,.22)
lit=material('Warm window light',(.7,.38,.13),.15,.3,.8)
cyan=material('Cyan edge',(.015,.5,.7),.45,.3,2)
gold=material('Gold edge',(.9,.39,.055),.5,.3,2)
batches={}
def box(n,loc,dim,m,bevel=0):
 verts,faces=batches.setdefault(m.name,([],[]))
 i=len(verts);x,y,z=loc;dx,dy,dz=[v/2 for v in dim]
 verts.extend([(x+sx*dx,y+sy*dy,z+sz*dz) for sx,sy,sz in
               [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]])
 faces.extend([tuple(i+j for j in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
def flush():
 for name,(verts,faces) in batches.items():
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
  obj=bpy.data.objects.new(name+' architectural details',mesh);bpy.context.collection.objects.link(obj)
  obj.data.materials.append(bpy.data.materials[name])
  mod=obj.modifiers.new('Edge highlights','BEVEL');mod.width=.008;mod.segments=2
  obj.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=7,depth=.65,location=(0,0,-.36))
bpy.context.object.data.materials.append(stone)
for rad,z,mat in [(6.97,-.04,cyan),(6.95,-.56,gold)]:
 bpy.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=.045,major_segments=128,minor_segments=12,location=(0,0,z))
 bpy.context.object.data.materials.append(mat)
# Architectural interpretation of the 2012 Manhattan skyline.
# No event action or fictional technology is represented.
for m in [stone,brick,steel,glass]:
 n=m.node_tree.nodes;links=m.node_tree.links;p=n.get('Principled BSDF')
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=45
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.025
 links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],p.inputs['Normal'])
 base=p.inputs['Base Color'].default_value[:]
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*[v*.64 for v in base[:3]],1)
 ramp.color_ramp.elements[1].color=(*[min(1,v*1.3) for v in base[:3]],1)
 links.new(noise.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs['Color'],p.inputs['Base Color'])
box('Manhattan street base',(0,0,.02),(9,7,.12),steel,.04)
# Paving joints and curb lines
for x in range(19):
 for y in range(12):
  box('Granite paving',(-4.25+x*.47,-3.15+y*.52,.095),(.455,.505,.035),stone if rng.random()<.65 else steel)
def tower(x,y,w,d,h,style):
 body=glass if style=='glass' else brick
 box('Facade mass',(x,y,h/2+.12),(w,d,h),body,.045)
 floors=int(h/.23)
 for k in range(1,floors):
  z=.12+k*.23
  box('Continuous floor spandrel',(x,y,z),(w+.035,d+.035,.035),steel if style=='glass' else stone)
  for side in [-1,1]:
   for i in range(max(3,int(w/.2))):
    count=max(3,int(w/.2));xx=x-w/2+(i+.5)*w/count
    box('Recessed window',(xx,y+side*(d/2+.012),z+.11),(w/count*.72,.025,.135),lit if rng.random()<.26 else glass)
   for i in range(max(3,int(d/.2))):
    count=max(3,int(d/.2));yy=y-d/2+(i+.5)*d/count
    box('Return window',(x+side*(w/2+.012),yy,z+.11),(.025,d/count*.72,.135),lit if rng.random()<.23 else glass)
 box('Crown cornice',(x,y,h+.14),(w+.12,d+.12,.13),stone,.025)
 box('Roof membrane',(x,y,h+.23),(w-.07,d-.07,.07),steel)
 for dx in [-1,1]:
  for dy in [-1,1]:
   box('Corner pier',(x+dx*(w/2-.03),y+dy*(d/2-.03),h/2+.12),(.075,.075,h),stone if style!='glass' else steel)
 return h+.28
for x,y,w,d,h,style in [(-3.3,1.8,1.55,1.55,3.1,'brick'),(-1.4,2.15,1.45,1.5,4.1,'brick'),(.55,2.35,1.4,1.4,3.2,'glass'),(2.65,1.8,1.7,1.7,4.6,'glass'),(-3.3,-.65,1.5,1.5,2.3,'brick'),(3.3,-.75,1.4,1.5,2.7,'brick')]:
 top=tower(x,y,w,d,h,style)
 if x==-1.4:
  # Setback Art Deco crown and illuminated architectural spire
  for k in range(4):
   size=1.25-k*.23
   box('Art Deco setback',(x,y,top+.15+k*.27),(size,size,.3),stone,.035)
  bpy.ops.mesh.primitive_cone_add(vertices=16,radius1=.19,radius2=.015,depth=.9,location=(x,y,top+1.33))
  bpy.context.object.data.materials.append(steel)
 if x==2.65:
  box('Setback glass crown',(x,y,top+.18),(w*.72,d*.72,.36),glass,.06)
# Foreground roof and layered parapet
box('Foreground rooftop',(0,-1.65,.53),(3.8,2.3,.8),stone,.07)
box('Roof membrane',(0,-1.65,.95),(3.55,2.08,.06),steel)
for x in [-1.88,1.88]:
 box('Parapet',(x,-1.65,1.10),(.12,2.3,.32),stone,.025)
box('Parapet front',(0,-2.75,1.10),(3.8,.12,.32),stone,.025)
for x in [-1,0,1]:
 box('Vent housing',(x,-1.25,1.18),(.64,.6,.4),steel,.04)
 for k in range(7):box('Vent grille',(x-.24+k*.08,-1.25,1.395),(.024,.49,.025),stone)
flush()
def light(loc,c,p,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=p;o.data.color=c;o.data.size=size
 o.rotation_euler=(Vector((0,0,1.5))-o.location).to_track_quat('-Z','Y').to_euler()
light((1,-6,10),(1,.72,.38),4200,7);light((-7,1,6),(.08,.65,1),2800,5);light((3,5,8),(1,.43,.12),2200,4)
bpy.ops.object.camera_add(location=(11,-15,11))
cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.4))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=21
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=24
s.render.threads_mode='FIXED';s.render.threads=4
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.007,1)
s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100
s['source_event']='w6-8';s['status']='HOLD architecture only'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'newyork.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'webgl.glb'),export_format='GLB',export_apply=True)
s.render.filepath=str(out/'preview.png')
bpy.ops.render.render(write_still=True)
