"""Export portable, procedurally textured library geometry to WebGL."""
import bpy
import numpy as np
from pathlib import Path
import runpy
import sys

out = Path(__file__).resolve().parent
root = out.parents[1]
textures = out / 'textures'
textures.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(out / 'greenhouse.blend'))


# Periodic Fourier fields keep the material maps seamless at UV boundaries.
size = 512
u, v = np.meshgrid(np.arange(size) / size, np.arange(size) / size)
rng = np.random.default_rng(142)
noise = np.zeros_like(u)
for frequency, amplitude in [(2, .45), (5, .25), (13, .15), (31, .09), (73, .05)]:
    for _ in range(4):
        kx, ky = rng.integers(-frequency, frequency + 1, size=2)
        noise += amplitude * np.sin(2 * np.pi * (kx * u + ky * v) + rng.uniform(0, 2*np.pi)) / 4
noise = np.clip(noise, -1, 1)
grain = np.sin(2*np.pi * (42*u + 2.5*noise + .35*np.sin(2*np.pi*3*v)))
pores = np.sin(2*np.pi*(117*u + 4*noise)) * .18

def image(name, rgb, noncolor=False):
    rgba = np.ones((size, size, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(rgb, 0, 1)
    tex = bpy.data.images.new(name, width=size, height=size, alpha=False)
    if noncolor:
        tex.colorspace_settings.name = 'Non-Color'
    tex.pixels.foreach_set(rgba.ravel())
    tex.filepath_raw = str(textures / (name + '.png'))
    tex.file_format = 'PNG'
    tex.save()
    return tex

for mat in list(bpy.data.materials):
    if not mat.use_nodes:
        continue
    principled = mat.node_tree.nodes.get('Principled BSDF')
    if not principled:
        continue
    name = mat.name.lower()
    if 'rim' in name:
        continue
    base = np.array(mat.diffuse_color[:3])
    wood = 'walnut' in name or 'linen' in name
    leather = 'leather' in name
    field = (grain * .12 + noise * .15 + pores * .10) if wood else noise * (.18 if leather else .12)
    height = field
    dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * 3
    dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * 3
    normal = np.stack((-dx, -dy, np.ones_like(dx)), axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    safe = ''.join(c if c.isalnum() else '-' for c in name)
    color = image(safe + '-color', base[None, None, :] * (1 + field[:, :, None]))
    normal_tex = image(safe + '-normal', normal * .5 + .5, True)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    for socket in ('Base Color', 'Normal'):
        for link in list(principled.inputs[socket].links):
            links.remove(link)
    color_node = nodes.new('ShaderNodeTexImage')
    color_node.image = color
    normal_node = nodes.new('ShaderNodeTexImage')
    normal_node.image = normal_tex
    normal_map = nodes.new('ShaderNodeNormalMap')
    normal_map.inputs['Strength'].default_value = .35
    links.new(color_node.outputs['Color'], principled.inputs['Base Color'])
    links.new(normal_node.outputs['Color'], normal_map.inputs['Color'])
    links.new(normal_map.outputs['Normal'], principled.inputs['Normal'])

# Bake evaluated bevels and normals before joining. Joining source objects
# directly would discard most of their individual modifiers.
deps = bpy.context.evaluated_depsgraph_get()
originals = [o for o in bpy.context.scene.objects if o.type == 'MESH']
baked = []
for obj in originals:
    evaluated = obj.evaluated_get(deps)
    mesh = bpy.data.meshes.new_from_object(evaluated, depsgraph=deps)
    mesh.transform(evaluated.matrix_world)
    copy = bpy.data.objects.new(obj.name + ' baked', mesh)
    bpy.context.collection.objects.link(copy)
    baked.append(copy)
for obj in originals:
    bpy.data.objects.remove(obj, do_unlink=True)
groups = {}
for obj in baked:
    if obj.type == 'MESH' and obj.data.materials:
        groups.setdefault(obj.data.materials[0].name, []).append(obj)
for objects in groups.values():
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects) > 1:
        bpy.ops.object.join()
sys.argv = ['blender', '--', str(out / 'webgl.glb')]
runpy.run_path(str(root / 'diorama/export_webgl.py'), run_name='__main__')
