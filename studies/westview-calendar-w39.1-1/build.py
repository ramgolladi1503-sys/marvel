import bpy, math, random
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,c,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.45
 n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=55
 b=m.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.13;b.inputs['Distance'].default_value=.012
 m.node_tree.links.new(n.outputs['Fac'],b.inputs['Height']);m.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal']);return m
wal=mat('Walnut veneer',(.16,.065,.023));cream=mat('Ivory plaster',(.68,.53,.34));teal=mat('Sea glass upholstery',(.08,.30,.29));gold=mat('Brass fittings',(.59,.32,.09),.7);paper=mat('Ivory paper',(.84,.73,.52));red=mat('Vermilion ink',(.56,.025,.035));dark=mat('Ink charcoal',(.022,.029,.032))
def box(name,loc,dim,m,bevel=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('Soft edges','BEVEL');b.width=bevel;b.segments=3;o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def line(name,pts,r,m):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2
 sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
# Cutaway room and floorboards
box('Cutaway base',(0,0,-.18),(8.4,6.4,.35),dark,.1)
for i in range(24):
 box('Walnut floorboard',(-4.0+i*.347,0,.015),(.34,6.25,.065),wal,.006)
box('Rear plaster wall',(0,3,1.85),(8.3,.18,3.7),cream)
box('Left plaster wall',(-4.1,0,1.85),(.18,6,3.7),cream)
for z in [.18,1.05,3.58]:
 box('Rear moulding',(0,2.86,z),(8.1,.12,.10),wal)
 box('Side moulding',(-3.97,0,z),(.12,6,.10),wal)
for x in [i*.4-3.8 for i in range(20)]:
 box('Wainscot stile',(x,2.88,.58),(.035,.07,.80),wal,.008)
# Window with mullions and curtains
box('Window frame',(-2.05,2.83,2.34),(2.15,.18,1.8),wal)
box('Window glass',(-2.05,2.71,2.34),(1.9,.04,1.55),teal)
for x in [-2.95,-2.05,-1.15]:
 box('Window muntin',(x,2.66,2.34),(.055,.09,1.58),paper)
box('Window crossbar',(-2.05,2.66,2.3),(1.87,.09,.055),paper)
box('Window sill',(-2.05,2.59,1.50),(2.26,.5,.10),wal)
for side in [-1,1]:
 for i in range(9):
  x=-2.05+side*(.90+i*.047)
  box('Pleated curtain',(x,2.51+.035*math.cos(i*2),2.35),(.075,.08,1.86),paper,.025)
# Calendar paper with a readable geometric grid and heart.
box('Calendar backing',(1.22,2.83,2.40),(1.12,.12,1.48),wal)
box('Calendar page',(1.22,2.74,2.40),(1.01,.05,1.35),paper)
box('Calendar binding',(1.22,2.69,3.04),(1.04,.06,.10),gold)
for i in range(7):
 for j in range(5):
  x=.81+i*.136;z=2.64-j*.174
  box('Calendar day mark',(x,2.699,z),(.035,.012,.018),dark,.003)
for i in range(8):
 x=.75+i*.134
 line('Calendar grid',[(x,2.702,1.89),(x,2.702,2.73)],.004,wal)
for j in range(6):
 z=1.89+j*.168
 line('Calendar grid',[(.75,2.702,z),(1.69,2.702,z)],.004,wal)
pts=[]
for i in range(65):
 t=math.tau*i/64
 x=math.sin(t)**3
 z=13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
 pts.append((1.35+.13*x,2.675,2.30+.008*z))
line('Heart on calendar',pts,.018,red)
# Sideboard and period furnishings
box('Sideboard',(1.25,2.35,.64),(2.8,.76,1.08),wal)
box('Sideboard top',(1.25,2.35,1.21),(2.95,.84,.12),wal)
for x in [.32,1.25,2.18]:
 box('Cabinet inset',(x,1.951,.68),(.84,.045,.87),cream)
 box('Cabinet pull',(x,1.90,.89),(.24,.07,.055),gold)
for x in [.10,2.4]:
 for y in [2.08,2.62]:box('Tapered foot',(x,y,.14),(.12,.12,.25),wal)
box('Sofa base',(-2,-.7,.37),(2.9,1.1,.37),wal)
box('Sofa back',(-2,-.22,.89),(2.9,.28,.88),teal,.11)
for x in [-2.95,-2,-1.05]:
 box('Sofa seat cushion',(x,-.79,.65),(.91,.88,.25),teal,.10)
for x in [-3.49,-.51]:
 box('Sofa arm',(x,-.73,.69),(.18,1.15,.62),teal,.07)
box('Coffee table top',(-.8,-2,.55),(1.65,.78,.13),wal,.12)
for x in [-1.45,-.15]:
 for y in [-2.27,-1.73]:box('Table leg',(x,y,.28),(.075,.075,.5),gold)
box('Book cover',(-.9,-2,.65),(.45,.32,.05),red)
box('Book pages',(-.9,-2,.685),(.41,.30,.035),paper)
# Period textile rug with woven borders and repeating medallions.
rug=mat('Wool rug',(.29,.11,.055))
box('Wool rug',(-.6,-1.25,.071),(3.9,2.6,.035),rug,.055)
for x in [-2.48,1.28]:
 line('Woven rug border',[(x,-2.48,.095),(x,-.02,.095)],.018,cream)
for y in [-2.48,-.02]:
 line('Woven rug border',[(-2.48,y,.095),(1.28,y,.095)],.018,cream)
for ix in range(8):
 for iy in range(5):
  x=-2.22+ix*.45;y=-2.22+iy*.48
  line('Woven diamond',[(x-.12,y,.097),(x,y+.16,.097),(x+.12,y,.097),(x,y-.16,.097),(x-.12,y,.097)],.009,cream)
# Brass floor lamp with pleated shade.
def cone(name,loc,r1,r2,depth,m):
 bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=r1,radius2=r2,depth=depth,location=loc)
 o=bpy.context.object;o.name=name;o.data.materials.append(m)
cone('Lamp foot',(-3.32,.55,.12),.36,.29,.15,gold)
cone('Lamp stem',(-3.32,.55,1.16),.042,.042,2.03,gold)
cone('Pleated lampshade',(-3.32,.55,2.17),.45,.27,.52,paper)
for i in range(32):
 t=math.tau*i/32
 line('Shade pleat',[(-3.32+.45*math.cos(t),.55+.45*math.sin(t),1.91),(-3.32+.27*math.cos(t),.55+.27*math.sin(t),2.43)],.009,cream)
# Upholstery piping and buttons.
for x in [-2.95,-2,-1.05]:
 line('Cushion piping',[(x-.40,-1.19,.70),(x+.40,-1.19,.70),(x+.43,-.41,.70),(x-.43,-.41,.70),(x-.40,-1.19,.70)],.016,cream)
 for dx in [-.22,.22]:
  cone('Tuft button',(x+dx,-.38,.99),.043,.043,.035,gold)
# Small framed abstract prints on the side wall.
for y,z in [(0.2,2.38),(1.4,2.38)]:
 box('Picture frame',(-3.96,y,z),(.10,.86,1.15),wal)
 box('Picture mat',(-3.89,y,z),(.045,.72,1.00),paper)
 box('Print inset',(-3.86,y,z),(.025,.53,.78),teal)
def light(loc,col,p,size,target):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=p;o.data.color=col;o.data.size=size;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light((1,-3,6),(1,.77,.50),1600,5,(0,1,1));light((-4,0,5),(.37,.73,1),800,3,(0,1,2))
bpy.ops.object.camera_add(location=(9,-13,9));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.5))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=13
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=4
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.003,.004,.008,1)
s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100;s['source_event']='w39.1-1';s['status']='HOLD'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/'westview.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
