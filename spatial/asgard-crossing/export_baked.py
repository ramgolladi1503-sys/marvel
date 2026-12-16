"""Export transform-baked, mesh-only Asgard state GLBs for the local viewer."""
import bpy
from pathlib import Path

def export_states(out):
    out=Path(out)
    common=bpy.data.collections['COMMON_SPATIAL_GEOMETRY']
    bpy.context.view_layer.update()
    for state in ('intact','severed'):
        col=bpy.data.collections['STATE_'+state.upper()]
        bpy.ops.object.select_all(action='DESELECT')
        copies=[]
        for obj in list(common.objects)+list(col.objects):
            if obj.type!='MESH':continue
            mesh=obj.data.copy()
            mesh.transform(obj.matrix_world)
            mesh.update()
            copy=bpy.data.objects.new(obj.name+' baked',mesh)
            bpy.context.scene.collection.objects.link(copy)
            copy.select_set(True)
            copies.append(copy)
        if not copies:raise RuntimeError('No state geometry')
        bpy.context.view_layer.objects.active=copies[0]
        bpy.ops.export_scene.gltf(filepath=str(out/('asgard-'+state+'.glb')),
            export_format='GLB',use_selection=True,export_yup=True)
        for copy in copies:
            mesh=copy.data
            bpy.data.objects.remove(copy,do_unlink=True)
            bpy.data.meshes.remove(mesh)

if __name__=='__main__':
    export_states(Path(__file__).resolve().parent/'output')
