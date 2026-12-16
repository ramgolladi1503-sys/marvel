"""Build the source-linked w1-s2 workshop study in Blender 5.3.
Run blender -b -t 4 -P spatial/stark-workshop/build.py from the project root.
The original GLB is never modified. This is interpretive previsualization.
"""
from pathlib import Path
import bpy, math, hashlib, json
import numpy as np
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SRC = ROOT / 'assets/preproduction/workshop-sculpt/workshop-sculpt.glb'
EXPECTED = '423c1be27a862ec70f1d70dc3a323502f064d77a0cc001395230422bdb400e71'
assert hashlib.sha256(SRC.read_bytes()).hexdigest() == EXPECTED
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(SRC))
scene = bpy.context.scene
original = list(scene.objects)
detail = bpy.data.collections.new('w1-s2 | editable set dressing')
scene.collection.children.link(detail)
def move_to_collection(obj, collection):
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    collection.objects.link(obj)
def finish(obj, name, mat, bevel=0):
    obj.name = name
    move_to_collection(obj, detail)
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new('Machined edge radius', 'BEVEL')
        mod.width, mod.segments = bevel, 3
        mod = obj.modifiers.new('Weighted surface normals', 'WEIGHTED_NORMAL')
    return obj
def material(name, color, metal=0, rough=.4, emission=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    if emission:
        p.inputs['Emission Color'].default_value = (*color, 1)
        p.inputs['Emission Strength'].default_value = emission
    return m
# Tileable raster textures generated from a fixed analytic field.
def texture(name, normal=False):
    size = 256
    y, x = np.mgrid[0:size, 0:size] * (math.tau / size)
    h = (.5*np.sin(43*y + .6*np.sin(3*x)) +
         .25*np.sin(87*y + .3*np.cos(5*x)) + .15*np.cos(19*x+11*y))
    if normal:
        dx = (np.roll(h,-1,axis=1)-np.roll(h,1,axis=1))*.18
        dy = (np.roll(h,-1,axis=0)-np.roll(h,1,axis=0))*.18
        data = np.stack([-dx,-dy,np.ones_like(h)],axis=-1)
        data /= np.linalg.norm(data,axis=-1,keepdims=True)
        rgb = data*.5+.5
    else:
        rgb = np.stack([.27+.035*h,.33+.035*h,.38+.035*h],axis=-1)
    rgba = np.concatenate([rgb,np.ones((size,size,1))],axis=-1).astype(np.float32)
    image = bpy.data.images.new(name, width=size, height=size, alpha=True)
    image.colorspace_settings.name = 'Non-Color' if normal else 'sRGB'
    image.pixels.foreach_set(rgba.ravel())
    image.filepath_raw = str(OUT / (name+'.png'))
    image.file_format = 'PNG'
    image.save()
    image.pack()
    return image
albedo = texture('brushed-alloy-color')
normal = texture('brushed-alloy-normal', True)
alloy = material('Brushed alloy | textured', (.27,.33,.38), .82, .29)
nt = alloy.node_tree
p = nt.nodes.get('Principled BSDF')
tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = albedo
nt.links.new(tex.outputs['Color'], p.inputs['Base Color'])
texn = nt.nodes.new('ShaderNodeTexImage'); texn.image = normal
nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .45
nt.links.new(texn.outputs['Color'], nm.inputs['Color'])
nt.links.new(nm.outputs['Normal'], p.inputs['Normal'])
dark = material('Graphite ceramic', (.024,.039,.052), .48, .36)
copper = material('Warm copper', (.56,.22,.075), .77, .27)
light = material('Cool luminous glass', (.10,.65,1), .20, .22, 3.2)
soft = material('Work surface elastomer', (.045,.063,.071), .08, .8)
def cube(name, loc, dims, mat, bevel=.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object
    o.scale=dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o,name,mat,bevel)
def cyl(name, loc, radius, depth, mat, verts=64, bevel=.005):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc)
    o=bpy.context.object
    for poly in o.data.polygons:
        poly.use_smooth = len(poly.vertices)==4
    return finish(o,name,mat,bevel)
def ring(name, loc, major, minor, mat):
    bpy.ops.mesh.primitive_torus_add(major_segments=96, minor_segments=12,
        major_radius=major, minor_radius=minor, location=loc)
    o=bpy.context.object
    for poly in o.data.polygons: poly.use_smooth=True
    return finish(o,name,mat)
x,y,z = -.45,-4.12,1.235
# Device is an abstract visual proxy, with no functional engineering detail.
cyl('Device | ceramic rim', (x,y,z+.025), .205,.050,dark)
cyl('Device | alloy face', (x,y,z+.053), .183,.025,alloy)
cyl('Device | inset glass', (x,y,z+.069), .124,.015,light)
for r,mat in [(.193,alloy),(.164,copper),(.136,dark),(.104,alloy),(.054,copper)]:
    ring('Device | concentric trim', (x,y,z+.080),r,.007,mat)
for i in range(24):
    a=math.tau*i/24
    o=cube('Device | radial face detail', (x+.149*math.cos(a),y+.149*math.sin(a),z+.080),
           (.022,.008,.009),copper,.002)
    o.rotation_euler.z=a
for i in range(8):
    a=math.tau*i/8
    cyl('Device | face fastener', (x+.177*math.cos(a),y+.177*math.sin(a),z+.073),
        .009,.009,dark,12,.0015)
# A small inspection pad is set beside the existing examination surface.
cube('Inspection pad', (-1.45,-3.78,1.10),(.42,.66,.028),soft,.018)
for i in range(5):
    cube('Pad | inset rib',(-1.45,-4.01+i*.105,1.118),(.30,.012,.006),alloy,.003)
# Explicit locator in Blender Z-up. glTF equivalent [-.45,1.315,4.12].
locator = bpy.data.objects.new('LOCATOR_device', None)
scene.collection.objects.link(locator)
locator.location=(x,y,z+.080)
locator.empty_display_type='PLAIN_AXES'; locator.empty_display_size=.12
target = bpy.data.objects.new('Camera target', None)
scene.collection.objects.link(target); target.location=(x,y,z+.05)
bpy.ops.object.camera_add(location=(1.75,-6.6,2.7))
cam=bpy.context.object; cam.name='w1-s2 | dolly camera'
cam.data.lens=48
cam.data.dof.use_dof=True
cam.data.dof.focus_object=locator
cam.data.dof.aperture_fstop=5.6
track=cam.constraints.new('TRACK_TO');track.target=target
track.track_axis='TRACK_NEGATIVE_Z';track.up_axis='UP_Y'
cam.keyframe_insert(data_path='location',frame=1)
cam.location=(.05,-4.75,2.15)
cam.keyframe_insert(data_path='location',frame=72)
scene.camera=cam
scene.frame_start=1;scene.frame_end=72;scene.render.fps=24
def area(name, loc, target, color, energy, size):
    bpy.ops.object.light_add(type='AREA', location=loc)
    obj=bpy.context.object;obj.name=name
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    obj.data.energy=energy;obj.data.shape='DISK';obj.data.size=size;obj.data.color=color
area('Key | warm practical', (0,-3.5,3.6),(x,y,z),(1,.63,.34),350,2.0)
area('Rim | cool practical',(-2.3,-4.8,3.1),(x,y,z),(.14,.60,1),290,1.5)
area('Fill | soft neutral',(2,-6,3.5),(x,y,z),(.66,.8,1),170,2)
scene.render.engine='CYCLES';scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.render.resolution_x=960;scene.render.resolution_y=640
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.world.color=(.09,.09,.09)
scene.frame_set(48)
scene['source_event']='w1-s2'
scene['scope']='Interpretive companion observation; no surgery or likeness claim'
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'stark-workshop-editable.blend'))
# Flatten a separate evaluated copy for the constrained WebGL loader.
deps=bpy.context.evaluated_depsgraph_get()
meshes=[o for o in scene.objects if o.type=='MESH']
flat=[]
for obj in meshes:
    evaluated=obj.evaluated_get(deps)
    mesh=bpy.data.meshes.new_from_object(evaluated, depsgraph=deps)
    mesh.transform(evaluated.matrix_world)
    copy=bpy.data.objects.new('export-part',mesh)
    scene.collection.objects.link(copy);flat.append(copy)
bpy.ops.object.select_all(action='DESELECT')
for obj in flat: obj.select_set(True)
bpy.context.view_layer.objects.active=flat[0]
bpy.ops.object.join()
merged=bpy.context.object;merged.name='Stark workshop | w1-s2'
bpy.ops.export_scene.gltf(filepath=str(OUT/'stark-workshop-detailed.glb'),
    export_format='GLB',use_selection=True,export_apply=True,export_yup=True,
    export_cameras=False,export_lights=False,export_animations=False)
print('EXPORTED',len(meshes),'mesh objects to flattened GLB',flush=True)
