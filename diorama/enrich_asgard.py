"""Add an original, interpretive terrain layer to the inherited Asgard study.
Run in Blender on the preserved source diorama. Geometry is exported separately.
"""
import bpy
import math
import random
from pathlib import Path
from mathutils import Vector, noise

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/dioramas/asgard-arrival-r3'
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'assets/dioramas/asgard/diorama.blend'))
rng = random.Random(403)
scene = bpy.context.scene

def material(name, rgb, rough=.65, metal=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*rgb, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    return m

palette = [
    material('Terrain | slate', (.10,.15,.18)),
    material('Terrain | stone', (.20,.24,.23)),
    material('Terrain | moss', (.12,.22,.10)),
    material('Terrain | meadow', (.23,.31,.12)),
    material('Terrain | sunlit grass', (.34,.38,.18)),
    material('Terrain | pale rock', (.36,.37,.30)),
    material('Terrain | snow', (.63,.69,.68)),
]
def terrain_height(x, y):
    radius = math.hypot(x, y)
    edge = min(1, max(0, (radius - 1.75) / .55))
    back = min(1, max(0, (y + .55) / 2.5))
    n = noise.fractal(Vector((x*2.2, y*2.2, .37)), 1.0, 2.0, 4)
    ridges = abs(noise.noise(Vector((x*1.8, y*1.8, 5.1))))
    return .022 + edge * (.026 + .022*n + back*(.12 + .32*ridges))

# Circular triangulated terrain. The original central study is preserved.
verts, faces = [(0,0,.022)], []
rings, sectors = 88, 240
for j in range(1, rings+1):
    r = 2.475*j/rings
    for i in range(sectors):
        a = math.tau*i/sectors
        x, y = r*math.cos(a), r*math.sin(a)
        verts.append((x, y, terrain_height(x,y)))
for i in range(sectors):
    faces.append((0, 1+i, 1+(i+1)%sectors))
for j in range(1, rings):
    for i in range(sectors):
        a=1+(j-1)*sectors+i
        b=1+(j-1)*sectors+(i+1)%sectors
        c=1+j*sectors+i
        d=1+j*sectors+(i+1)%sectors
        faces.extend(((a,c,d),(a,d,b)))
mesh = bpy.data.meshes.new('Circular terrain surface')
mesh.from_pydata(verts, [], faces)
mesh.update()
obj = bpy.data.objects.new('Sculpted outer terrain', mesh)
bpy.context.collection.objects.link(obj)
# Continuous vertex colors avoid hard material boundaries on the terrain.
surface = material('Terrain | blended mineral and vegetation', (1,1,1))
nodes = surface.node_tree.nodes
color_node = nodes.new('ShaderNodeVertexColor')
color_node.layer_name = 'TerrainColor'
surface.node_tree.links.new(color_node.outputs['Color'], nodes.get('Principled BSDF').inputs['Base Color'])
mesh.materials.append(surface)
colors = mesh.color_attributes.new(name='TerrainColor', type='FLOAT_COLOR', domain='POINT')
def blend(a, b, t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))
for vertex in mesh.vertices:
    x,y,z = vertex.co
    n = noise.fractal(Vector((x*3.5,y*3.5,1.2)), 1.0, 2.0, 3)
    grain = noise.noise(Vector((x*29,y*29,2.3)))
    t = min(1,max(0,.5+n*.6+grain*.12))
    color = blend((.095,.18,.075),(.34,.38,.16),t)
    rock = min(1,max(0,(z-.16)*5 + abs(n)*.12))
    color = blend(color,(.32,.34,.30),rock)
    snow = min(1,max(0,(z-.33)*12))
    color = blend(color,(.63,.69,.68),snow)
    colors.data[vertex.index].color = (*color,1)
for face in mesh.polygons:
    face.use_smooth = True

# Small outcrops and layered tree crowns provide readable scale at the rim.
trunk = material('Vegetation | bark', (.12,.072,.035))
leaf = [material('Vegetation | canopy '+str(i), c) for i,c in enumerate([
    (.09,.19,.08),(.17,.28,.10),(.24,.33,.13)])]
def ico(name, location, scale, mat, detail=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1, location=location)
    o=bpy.context.object
    o.name=name
    o.scale=scale
    o.data.materials.append(mat)
    for v in o.data.vertices:
        v.co *= 1 + rng.uniform(-.12,.12)
    for p in o.data.polygons:
        p.use_smooth=True
    return o

for i in range(75):
    a=rng.uniform(0,math.tau)
    r=rng.uniform(1.94,2.40)
    x,y=r*math.cos(a),r*math.sin(a)
    z=terrain_height(x,y)
    size=rng.uniform(.025,.075)
    ico('Weathered outcrop', (x,y,z), (size*1.4,size,size*.7), palette[rng.choice([0,1,5])])
for i in range(45):
    a=rng.uniform(0,math.tau)
    r=rng.uniform(1.97,2.36)
    x,y=r*math.cos(a),r*math.sin(a)
    if y > 1.3: continue
    z=terrain_height(x,y)
    h=rng.uniform(.08,.16)
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=.012, radius2=.006,
                                   depth=h, location=(x,y,z+h/2))
    bpy.context.object.name='Tree trunk'
    bpy.context.object.data.materials.append(trunk)
    mat=rng.choice(leaf)
    for dx,dy,dz in [(0,0,.9),(-.04,.01,.72),(.035,-.02,.78)]:
        ico('Layered canopy',(x+dx,y+dy,z+h*dz),(.045,.045,.055),mat)

# Keep the inherited camera and source geometry. This is a held interpretation.
scene['source_asset'] = 'asgard_arrival_r3'
scene['source_revision'] = 'asgard_arrival_v2'
scene['status'] = 'HOLD_SOURCE_AND_VISUAL_REVIEW'
scene.render.resolution_x=1440
scene.render.resolution_y=810
scene.render.resolution_percentage=100
scene.cycles.samples=16
scene.render.threads_mode='FIXED'
scene.render.threads=3
scene.render.filepath='//preview.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'diorama.blend'))
bpy.ops.render.render(write_still=True)
