"""Build an interpretive, geometric Asgard crossing from the w4-9 contract.
Run with Blender in background. The original GLB is retained in a hidden
reference collection in the blend. Exports contain only the new spatial study.
"""
import bpy, json, math, random, hashlib, sys
from pathlib import Path
from mathutils import Vector, noise
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CFG = json.loads((HERE / 'config.json').read_text())
SRC = ROOT / CFG['sourceAsset']
with SRC.open('rb') as f:
    if hashlib.file_digest(f, 'sha256').hexdigest() != CFG['sourceSha256']:
        raise RuntimeError('Original Asgard GLB hash differs from the pinned source')
rng = random.Random(CFG['seed'])
out = HERE / 'output'
texdir = out / 'textures'
texdir.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c
reference = collection('SOURCE_REFERENCE')
bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[reference.name]
bpy.ops.import_scene.gltf(filepath=str(SRC))
for obj in list(scene.objects):
    if obj.name not in reference.objects:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        reference.objects.link(obj)
reference.hide_render = True
reference.hide_viewport = True
common = collection('COMMON_SPATIAL_GEOMETRY')
intact = collection('STATE_INTACT')
severed = collection('STATE_SEVERED')
active = common
def link_mesh(name, verts, faces, mat, smooth=False, col=None):
    if not faces: return None
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    (col or active).objects.link(obj)
    mesh.materials.append(mat)
    # World-scale box UVs preserve material detail in glTF.
    uv = mesh.uv_layers.new(name='SurfaceUV')
    for poly in mesh.polygons:
        poly.use_smooth = smooth
        n = poly.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        axes = [(1,2),(0,2),(0,1)][axis]
        for li in poly.loop_indices:
            p = mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv = (p[axes[0]]*.24, p[axes[1]]*.24)
    return obj

def linear(v):
    v /= 255
    return v/12.92 if v < .04045 else ((v+.055)/1.055)**2.4
def rgba(rgb): return tuple(linear(v) for v in rgb)+(1,)
def texture(name, colors, seed, kind):
    # Periodic Fourier fields make the generated texture seamless.
    gen = np.random.default_rng(seed)
    n = CFG['textureSize']
    y,x = np.mgrid[0:n,0:n].astype(np.float32) / n * (2*np.pi)
    field = np.zeros((n,n),dtype=np.float32)
    for freq,amp in [(1,.32),(2,.21),(4,.15),(8,.085),(16,.045),(32,.025),(64,.012)]:
        for _ in range(5):
            a,b = gen.integers(-freq,freq+1,2)
            field += amp/5**.5*np.sin(a*x+b*y+gen.uniform(0,2*np.pi))
    field = np.clip(field*.55+.5,0,1)
    if kind == 'stone':
        vein = np.maximum(0, 1-abs(np.sin(3*x+2*y+field*9))*9)*.20
        field = np.clip(field+vein,0,1)
    elif kind == 'water':
        field = np.clip(field*.72 + .14 + .09*np.sin(24*y+field*5),0,1)
    rgb = np.array(colors[0],dtype=np.float32)[None,None,:]*(1-field[:,:,None]) + np.array(colors[1],dtype=np.float32)[None,None,:]*field[:,:,None]
    pixels = np.ones((n,n,4),dtype=np.float32)
    pixels[:,:,:3] = rgb/255
    im = bpy.data.images.new(name, width=n, height=n, alpha=False)
    im.pixels.foreach_set(pixels.ravel())
    im.filepath_raw = str(texdir/(name+'.png'))
    im.file_format = 'PNG'
    im.save()
    im.pack()
    if kind in ('stone','water'):
        # Tangent-space normals derived from the same periodic height field.
        dy=(np.roll(field,-1,axis=0)-np.roll(field,1,axis=0))*5
        dx=(np.roll(field,-1,axis=1)-np.roll(field,1,axis=1))*5
        normal=np.stack((-dx,-dy,np.ones_like(dx)),axis=-1)
        normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
        px=np.ones((n,n,4),dtype=np.float32)
        px[:,:,:3]=normal*.5+.5
        nm=bpy.data.images.new(name+'-normal',width=n,height=n,alpha=False)
        nm.colorspace_settings.name='Non-Color'
        nm.pixels.foreach_set(px.ravel())
        nm.filepath_raw=str(texdir/(name+'-normal.png'));nm.file_format='PNG';nm.save();nm.pack()
        im['normal_image']=nm.name
    return im
stone_tex=texture('asgard-marble',[(110,103,91),(235,216,176)],17,'stone')
water_tex=texture('asgard-water',[(16,59,74),(73,154,162)],24,'water')
rock_tex=texture('asgard-basalt',[(38,45,48),(118,105,84)],39,'stone')
def material(name, rgb, metallic, rough, image=None, emission=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=rgba(rgb)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    p=nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=rgba(rgb)
    p.inputs['Metallic'].default_value=metallic
    p.inputs['Roughness'].default_value=rough
    if image:
        t=nodes.new('ShaderNodeTexImage'); t.image=image
        m.node_tree.links.new(t.outputs['Color'],p.inputs['Base Color'])
        if 'normal_image' in image:
            nt=nodes.new('ShaderNodeTexImage');nt.image=bpy.data.images[image['normal_image']]
            nm=nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.55
            m.node_tree.links.new(nt.outputs['Color'],nm.inputs['Color'])
            m.node_tree.links.new(nm.outputs['Normal'],p.inputs['Normal'])
    if emission:
        p.inputs['Emission Color'].default_value=rgba(rgb)
        p.inputs['Emission Strength'].default_value=emission
    return m
stone=material('Warm veined limestone',(190,168,126),.17,.38,stone_tex)
rock=material('Basalt strata',(74,65,51),.05,.72,rock_tex)
water=material('Deep fjord water',(34,103,113),.55,.23,water_tex)
gold=material('Brushed electrum',(212,157,64),.82,.26)
dark=material('Recessed blue bronze',(29,63,67),.72,.33)
light=material('Warm illuminated inlay',(255,188,82),.50,.24,emission=1.7)
cool=material('Cool rim inlay',(48,203,216),.38,.22,emission=1.3)
# Combine repeated ornament into a small number of material meshes.
class Batch:
    def __init__(self): self.v=[]; self.f=[]
    def add(self, v, f):
        k=len(self.v); self.v.extend(v); self.f.extend(tuple(k+i for i in q) for q in f)
    def emit(self,name,mat,smooth=False): return link_mesh(name,self.v,self.f,mat,smooth)
def tube(batch, points, radius, sides=8):
    pts=[Vector(p) for p in points]
    if len(pts)<2:return
    v=[]; f=[]
    for i,p in enumerate(pts):
        tangent=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        ref=Vector((0,0,1)) if abs(tangent.z)<.92 else Vector((0,1,0))
        u=tangent.cross(ref).normalized(); w=tangent.cross(u).normalized()
        r=radius[i] if isinstance(radius,list) else radius
        for j in range(sides):
            t=math.tau*j/sides
            v.append(tuple(p+r*(math.cos(t)*u+math.sin(t)*w)))
    for i in range(len(pts)-1):
        for j in range(sides):
            a=i*sides+j; b=i*sides+(j+1)%sides
            f.append((a,b,b+sides,a+sides))
    f.extend([tuple(range(sides-1,-1,-1)),tuple((len(pts)-1)*sides+j for j in range(sides))])
    batch.add(v,f)
def box(batch, c, size):
    x,y,z=c; a,b,d=[q/2 for q in size]
    v=[(x+u*a,y+w*b,z+t*d) for t in (-1,1) for w in (-1,1) for u in (-1,1)]
    batch.add(v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
def ellipse_ring(batch,rx,ry,z,cy=0,r=.03,n=144):
    tube(batch,[(rx*math.cos(math.tau*i/n),cy+ry*math.sin(math.tau*i/n),z) for i in range(n+1)],r)
metal=Batch(); glow=Batch(); blue=Batch(); masonry=Batch(); bronze=Batch()
# Floating geological section, with irregular layered underside.
N=192
v=[]; f=[]
for j,(scale,z) in enumerate([(1,.0),(1,-.24),(.98,-.50),(.91,-.86),(.78,-1.32),(.45,-1.72),(.04,-1.82)]):
    for i in range(N):
        t=math.tau*i/N
        jitter=0 if j<2 else (.035*math.sin(19*t+j)+.025*math.cos(31*t-j))
        v.append((9.3*(scale+jitter)*math.cos(t),12.3*(scale+jitter)*math.sin(t),z+(0 if j<2 else .09*math.sin(17*t+j))))
for j in range(6):
    for i in range(N):
        a=j*N+i; b=j*N+(i+1)%N
        f.extend([(a,b,b+N),(a,b+N,a+N)])
f.append(tuple(range(N-1,-1,-1)))
link_mesh('Layered floating bedrock',v,f,rock)
ellipse_ring(metal,9.30,12.3,.03,r=.085)
ellipse_ring(blue,9.29,12.29,-.22,r=.05)
ellipse_ring(glow,9.25,12.25,.07,r=.032)
# Water surface with real small-scale waves.
v=[(0,0,.04)];f=[]
rings=72; seg=192
for j in range(1,rings+1):
    r=j/rings
    for i in range(seg):
        t=math.tau*i/seg; x=9.17*r*math.cos(t);y=12.17*r*math.sin(t)
        z=.035+.032*noise.fractal(Vector((x*.85,y*.85,2.3)),1.0,2.0,3)
        v.append((x,y,z))
for i in range(seg):f.append((0,1+i,1+(i+1)%seg))
for j in range(rings-1):
    for i in range(seg):
        a=1+j*seg+i;b=1+j*seg+(i+1)%seg
        f.append((a,b,b+seg,a+seg))
link_mesh('Fjord wave surface',v,f,water,True)
# Rugged island beneath palace, plus overlapping cliff outcrops.
def crag(name,loc,scale,seed):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1,location=loc)
    obj=bpy.context.object; obj.name=name
    for c in list(obj.users_collection):c.objects.unlink(obj)
    active.objects.link(obj)
    for vert in obj.data.vertices:
        p=vert.co.copy()
        q=noise.fractal(p*3.2+Vector((seed*.17,2.1,1.3)),1.0,2.1,4)
        fine=noise.fractal(p*11.0+Vector((seed*.31,1.7,4.2)),1.0,2.0,3)
        vert.co=p*(1+.23*q+.045*fine)
    for face in obj.data.polygons: face.use_smooth=True
    obj.scale=scale;obj.rotation_euler.z=rng.uniform(-.2,.2)
    obj.data.materials.append(rock)
    return obj
crag('Palace island foundation',(0,5.2,-.25),(5.6,4.5,1.35),1)
# Continuous eroded fjord walls, sampled as real terrain surfaces.
for side in (-1,1):
    vv=[];ff=[];nu=42;nv=180
    for j in range(nv+1):
        y=-8.7+19.0*j/nv
        limit=9.12*math.sqrt(max(.01,1-(y/12.17)**2))
        width=min(limit-2.8,2.25+.48*math.sin(y*.73)+.32*math.cos(y*1.2))
        for i in range(nu+1):
            u=i/nu
            x=side*(limit-width+width*u)
            envelope=math.sin(math.pi*u)**.72
            end=min(1,j/13,(nv-j)/12)
            broad=noise.fractal(Vector((x*.52,y*.48,side*3.2)),1.0,2.0,5)
            crinkle=noise.fractal(Vector((x*2.2,y*2.2,7.2)),.85,2.1,3)
            h=max(.12,1.45+(y+8.7)*.11+1.25*broad+.27*crinkle)
            z=.025+max(0,end)*envelope*h
            vv.append((x,y,z))
    for j in range(nv):
        for i in range(nu):
            a=j*(nu+1)+i
            face=(a,a+1,a+nu+2,a+nu+1)
            ff.append(face if side>0 else tuple(reversed(face)))
    link_mesh('Eroded fjord wall '+str(side),vv,ff,rock,True)
    for i in range(10):
        y=-7.0+i*1.75
        limit=9.12*math.sqrt(max(.01,1-(y/12.17)**2))
        x=side*(limit-2.0+rng.uniform(-.25,.25))
        crag('Shoreline talus',(x,y,.02),(.38,.61,rng.uniform(.22,.62)),180+i+side*10)
for i in range(9):
    x=-5.2+i*1.3
    crag('Rear mountain ridge',(x,9.1,.15),(1.3,1.7,rng.uniform(1.6,3.7)),100+i)
# Terraced plaza, stairs and fine inlaid bands.
for i in range(5):
    box(masonry,(0,5.0,.47+i*.16),(9.0-i*.28,5.9-i*.22,.19))
for i in range(6):
    box(masonry,(0,1.35+i*.28,.16+i*.13),(3.3,.31,.20))
    tube(metal,[(-1.62,1.21+i*.28,.27+i*.13),(1.62,1.21+i*.28,.27+i*.13)],.025)
# Architectural facade with a pointed open arch and recessed inner door.
def arch_points(cx,y,z0,width,spring,rise,n=36):
    pts=[(cx-width,y,z0),(cx-width,y,spring)]
    for i in range(1,n):
        t=i/n;u=2*t-1
        pts.append((cx+width*u,y,spring+rise*(1-abs(u))**.65))
    pts.extend([(cx+width,y,spring),(cx+width,y,z0)])
    return pts
def facade_arch(cx,y,width,z0,spring,rise,top):
    pts=arch_points(cx,y,z0,width,spring,rise)
    tube(metal,pts,.13,12)
    tube(glow,[(x,y-.105,z) for x,_,z in pts],.027,8)
    tube(metal,arch_points(cx,y-.11,z0,width+.19,spring,rise+.21),.045)
    # Spandrel above the arch is a thick, shaped architectural surface.
    vv=[];ff=[]
    for i in range(37):
        u=2*i/36-1; x=cx+width*u;z=spring+rise*(1-abs(u))**.65
        vv.extend([(x,y+.02,z),(x,y+.02,top),(x,y+.65,z),(x,y+.65,top)])
    for i in range(36):
        a=4*i
        ff.extend([(a,a+4,a+5,a+1),(a+2,a+3,a+7,a+6),(a,a+2,a+6,a+4),(a+1,a+5,a+7,a+3)])
    masonry.add(vv,ff)
    for side in (-1,1):
        x=cx+side*(width+.10)
        box(masonry,(x,y+.30,(z0+top)/2),(.27,.72,top-z0))
        for j in range(5):
            dx=(j-2)*.047
            tube(metal,[(x+dx,y-.09,z0),(x+dx,y-.09,top-.15)],.018,6)
        for z in [z0+.10,spring-.06,top-.09]:
            box(metal,(x,y+.2,z),(.42,.88,.12))
# Deep side walls leave a real recessed entrance.
box(masonry,(-4.05,5.1,2.8),(.52,4.2,4.0))
box(masonry,(4.05,5.1,2.8),(.52,4.2,4.0))
box(masonry,(0,7.0,2.8),(8.2,.55,4.0))
box(masonry,(0,5.1,4.55),(8.6,4.7,.45))
for cx,w,s,r,top in [(-2.85,.82,2.7,1.1,4.7),(0,1.35,3.0,1.65,5.25),(2.85,.82,2.7,1.1,4.7)]:
    facade_arch(cx,2.95,w,.98,s,r,top)
    # Recessed door plane with actual interlaced lattice.
    box(bronze,(cx,4.10,2.65),(w*1.91,.18,3.35))
    tube(metal,arch_points(cx,3.95,1.02,w*.90, s-.05,r*.9),.065)
    for j in range(-3,4):
        x=cx+w*j/4
        tube(metal,[(x,3.95,1.06),(x,3.95,s+.10)],.024,6)
    for j in range(4):
        z=1.35+j*.41
        tube(metal,[(cx-w*.88,3.93,z),(cx+w*.88,3.93,z)],.018,6)
# Fluted, faceted golden spires with tapering crowns and inset ribs.
def spire(cx,cy,z0,height,rad):
    # Rounded rectangular gold fins echo the palace silhouette.
    sides=48;vv=[];ff=[]
    levels=[(0,1.04),(.045,1.04),(.10,.96),(.72,.89),(.88,.78),(.96,.54),(1,.05)]
    def section(t,r):
        c=math.cos(t);s=math.sin(t)
        return (rad*r*math.copysign(abs(c)**.35,c),
                rad*r*.76*math.copysign(abs(s)**.35,s))
    for h,r in levels:
        for j in range(sides):
            t=math.tau*j/sides;dx,dy=section(t,r)
            vv.append((cx+dx,cy+dy,z0+h*height))
    for k in range(len(levels)-1):
        for j in range(sides):
            a=k*sides+j;b=k*sides+(j+1)%sides
            ff.append((a,b,b+sides,a+sides))
    metal.add(vv,ff)
    for j in range(12):
        t=math.tau*(j+.5)/12
        pts=[]
        for h,r in levels[1:-1]:
            dx,dy=section(t,r*1.006)
            pts.append((cx+dx,cy+dy,z0+h*height))
        tube(bronze,pts,.016,6)
    for h,r in [(0,1.03),(.10,.96),(.72,.89)]:
        pts=[]
        for j in range(49):
            dx,dy=section(math.tau*j/48,r)
            pts.append((cx+dx,cy+dy,z0+h*height))
        tube(metal,pts,.035,7)
spire(0,5.4,4.72,5.65,.76)
for side in (-1,1):
    for i in range(5):
        spire(side*(.76+i*.72),5.1+.20*i,4.70,4.75-i*.65,.40-i*.025)
    for i in range(3):
        spire(side*(2.2+i*.80),6.4,4.7,3.6-i*.54,.40)
    # Sweeping ribbed flying buttresses rise from terrace to central crown.
    for i in range(4):
        x0=side*(4.35-i*.17); y=3.35+i*.49
        pts=[]
        for j in range(31):
            t=j/30
            pts.append((x0*(1-t)+side*.42*t,y+1.0*t,1.04+5.6*t**2.15))
        tube(metal,pts,.11-i*.012,10)
        tube(glow,[(x,y-.07,z+.03) for x,y,z in pts],.021,6)
# Side galleries and carved friezes distinguish the palace from a plain block.
for side in (-1,1):
    x=side*4.33
    for cy in (3.75,5.12,6.49):
        # Dark recessed-looking panels sit behind a real extruded gold surround.
        box(bronze,(x,cy,2.65),(.10,1.03,2.65))
        for offset,rad in [(0,.065),(.13,.025)]:
            w=.48+offset
            pts=[(x+side*.075,cy-w,1.30),(x+side*.075,cy-w,2.85)]
            for j in range(1,36):
                u=2*j/36-1
                pts.append((x+side*.075,cy+w*u,2.85+(1.15+offset)*(1-abs(u))**.65))
            pts.extend([(x+side*.075,cy+w,2.85),(x+side*.075,cy+w,1.30)])
            tube(metal,pts,rad,8)
        for j in range(5):
            yy=cy+(j-2)*.17
            tube(metal,[(x+side*.10,yy,1.40),(x+side*.10,yy,2.75)],.019,6)
        # Interlaced lozenges in each gallery.
        for z in (1.85,2.45):
            tube(metal,[(x+side*.12,cy-.28,z),(x+side*.12,cy,z+.23),
                         (x+side*.12,cy+.28,z),(x+side*.12,cy,z-.23),
                         (x+side*.12,cy-.28,z)],.025,6)
    for z in (1.08,4.18,4.42):
        tube(metal,[(x,2.95,z),(x,7.24,z)],.065,8)
    # Curving masonry fins rise toward the crown; thin inset ribs follow them.
    for j in range(3):
        y=3.55+j*.70
        pts=[(side*(4.20*(1-t)+.52*t),y+1.15*t,4.62+2.65*t**2.0)
             for t in [k/40 for k in range(41)]]
        tube(metal,pts,.13-j*.018,12)
        tube(glow,[(x,y-.075,z+.045) for x,y,z in pts],.025,7)
    # Satellite arcades along the palace terrace.
    for i in range(4):
        cy=3.6+i*.91
        cx=side*4.62
        box(masonry,(cx,cy,1.12),(.60,.76,.22))
        for dy in (-.30,.30):
            tube(metal,[(cx,cy+dy,1.23),(cx,cy+dy,2.03)],.065,8)
        tube(metal,[(cx,cy-.32+.64*t,2.03+.45*math.sin(math.pi*t)**.70)
                    for t in [k/24 for k in range(25)]],.075,8)
        spire(cx,cy,2.45,1.15+.18*(i%2),.24)
# Fine roof courses and inlaid rosettes across the front elevation.
for z,w in [(4.60,4.32),(4.84,2.00),(5.12,1.48)]:
    tube(metal,[(-w,2.83,z),(w,2.83,z)],.055,8)
for cx in (-3.85,-1.62,1.62,3.85):
    for z in (1.65,2.20,3.65,4.18):
        tube(metal,[(cx+.13*math.cos(t),2.79,z+.19*math.sin(t))
                    for t in [math.tau*k/24 for k in range(25)]],.028,6)
# Narrow cascading fjord ribbons fall over the rock to the modeled water.
for side in (-1,1):
    for cy in (2.1,6.3):
        vv=[];ff=[]
        for j in range(25):
            t=j/24
            x=side*(6.35-.55*math.sin(t*math.pi/2))
            z=2.10*(1-t)**.85+.07
            for k in range(9):
                u=k/8-.5
                vv.append((x+side*.045*math.sin(k*2+j*.7),cy+u*.70,z+.015*math.sin(k*2+j)))
        for j in range(24):
            for k in range(8):
                a=j*9+k;ff.append((a,a+1,a+10,a+9))
        link_mesh('Fjord cascade',vv,ff,water,True)
# Distinctive bridge railings and woven inlay. State-specific deck is built below.
for side in (-1,1):
    x=side*1.03
    for i in range(18):
        y=-10.5+i*.68
        if y>1.5:break
        # Rail modules stop at the break in the severed state.
        if -3.8<y<-2.3:continue
        tube(metal,[(x,y,.28),(x,y,.96)],.045)
        pts=[(x,y+.65*t,.30+.60*math.sin(math.pi*t)**.72) for t in [j/18 for j in range(19)]]
        tube(metal,pts,.035)
    for y0,y1 in [(-10.6,-3.8),(-2.3,1.7)]:
        tube(metal,[(x,y0,1.0),(x,y1,1.0)],.058)
        tube(glow,[(x,y0,1.035),(x,y1,1.035)],.018)
    # Structural arches under the causeway.
    for i in range(8):
        y=-10.4+i*1.45
        if -4.5<y<-2.3:continue
        pts=[(x,y+1.38*t,-.92+1.12*math.sin(math.pi*t)**.7) for t in [j/24 for j in range(25)]]
        tube(metal,pts,.085)
# Radial braided gold ornament on plaza perimeter.
for side in (-1,1):
    for i in range(15):
        y=2.25+i*.34
        x=side*4.30
        tube(metal,[(x,y-.12,1.05),(x+side*.12,y,1.22),(x,y+.12,1.05)],.023,6)
masonry.emit('Carved palace masonry and terraces',stone)
metal.emit('Electrum architecture and bridge tracery',gold,True)
bronze.emit('Recessed architectural bronze',dark,True)
glow.emit('Warm architectural inlays',light,True)
blue.emit('Cool cutaway inlay',cool,True)
# Each bridge deck is a genuine independent mesh. The severed state has a gap
# and jagged faces; no overlay substitutes for missing geometry.
for col,broken in [(intact,False),(severed,True)]:
    active=col
    deck=Batch(); trim=Batch(); shine=Batch()
    sections=[(-10.65,1.80)] if not broken else [(-10.65,-4.02),(-2.02,1.80)]
    for y0,y1 in sections:
        steps=max(2,int((y1-y0)*8)); vv=[];ff=[]
        for i in range(steps+1):
            y=y0+(y1-y0)*i/steps
            end=broken and (i==0 and y0>-3 or i==steps and y1<-3)
            for x,z in [(-1.06,.27),(1.06,.27),(-1.06,.03),(1.06,.03)]:
                yy=y+(rng.uniform(-.19,.19) if end else 0)
                vv.append((x,yy,z))
        for i in range(steps):
            a=4*i
            ff.extend([(a,a+1,a+5,a+4),(a+2,a+6,a+7,a+3),(a,a+4,a+6,a+2),(a+1,a+3,a+7,a+5)])
        ff.extend([(0,2,3,1),tuple(4*steps+j for j in (0,1,3,2))])
        deck.add(vv,ff)
        tube(shine,[(0,y0,.286),(0,y1,.286)],.022)
        for side in (-1,1):
            tube(trim,[(side*.86,y0,.282),(side*.86,y1,.282)],.035)
        for j in range(int((y1-y0)/.43)):
            y=y0+.20+j*.43
            tube(trim,[(-.62,y,.285),(0,y+.19,.285),(.62,y,.285)],.017,6)
    if not broken:
        for side in (-1,1):
            x=side*1.03
            tube(trim,[(x,-3.8,1.0),(x,-2.3,1.0)],.058)
            tube(shine,[(x,-3.8,1.035),(x,-2.3,1.035)],.018)
            for y in (-3.65,-2.95):
                tube(trim,[(x,y,.28),(x,y,.98)],.045)
    deck.emit('Severed deck' if broken else 'Intact deck',stone)
    trim.emit('Deck engraved borders',gold,True)
    shine.emit('Bridge center light',light,True)
active=common
def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,color,power,size,target):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.color=color;data.shape='DISK';data.size=size
    ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);ob.location=loc;aim(ob,target)
area('Warm sunrise key',(0,1,17),(1,.73,.40),9500,12,(0,5,2))
area('Cool fjord fill',(-12,-4,10),(.24,.70,1),6500,9,(0,1,2))
area('Gold palace rim',(5,9,12),(1,.60,.24),8000,7,(0,4,3))
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=rgba((5,8,17))
scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.75
camdata=bpy.data.cameras.new('Crossing camera')
cam=bpy.data.objects.new('Crossing camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
camdata.type='ORTHO';camdata.ortho_scale=34
# Camera rails use world-space poses, with a deliberate pause before reveal.
rail=[{'frame':1,'position':[12,-20,15],'target':[0,1.0,3.0]},
      {'frame':60,'position':[7,-16,10],'target':[0,.6,2.8]},
      {'frame':120,'position':[4,-13,8.6],'target':[0,2.0,2.8]}]
for key in rail:
    cam.location=key['position'];aim(cam,key['target'])
    cam.keyframe_insert(data_path='location',frame=key['frame'])
    cam.keyframe_insert(data_path='rotation_euler',frame=key['frame'])
scene.frame_start=1;scene.frame_end=120;scene.frame_set(1)
scene.render.engine='CYCLES';scene.cycles.samples=CFG['samples'];scene.cycles.use_denoising=True
scene.render.threads_mode='FIXED';scene.render.threads=CFG['threads']
scene.render.resolution_x=CFG['renderWidth'];scene.render.resolution_y=CFG['renderHeight'];scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene['source_event']=CFG['sourceEvent'];scene['source_sha256']=CFG['sourceSha256']
scene['review_status']='INTERPRETIVE_STUDY_UNAPPROVED'
scene['state_switch']='Hide STATE_INTACT and show STATE_SEVERED for the severed crossing'
severed.hide_render=True;severed.hide_viewport=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'asgard-crossing.blend'))
(out/'camera-rail.json').write_text(json.dumps({'sourceEvent':CFG['sourceEvent'],'coordinateSystem':'Blender Z-up','fps':24,'keys':rail,'stateAction':'Explicit reveal switches intact and severed geometry at the same camera pose'},indent=2)+'\n')
# Bake object transforms for the native WebGL loader.
sys.path.insert(0,str(HERE))
from export_baked import export_states
export_states(out)
if '--render' in sys.argv:
    for col,label in [(intact,'intact'),(severed,'severed')]:
        intact.hide_render=(col!=intact);severed.hide_render=(col!=severed)
        scene.frame_set(1)
        scene.render.filepath=str(out/('asgard-'+label+'.png'))
        bpy.ops.render.render(write_still=True)
