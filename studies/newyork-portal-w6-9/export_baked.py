"""Export selected world-space geometry without the hidden source reference."""
import bpy

def export_geometry(collection, destination):
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    copies=[]
    try:
        for obj in collection.objects:
            if obj.type!='MESH':
                continue
            mesh=obj.data.copy()
            mesh.transform(obj.matrix_world)
            mesh.update()
            copy=bpy.data.objects.new(obj.name+' baked',mesh)
            bpy.context.scene.collection.objects.link(copy)
            copy.select_set(True)
            copies.append(copy)
        if not copies:
            raise RuntimeError('No study geometry to export')
        bpy.context.view_layer.objects.active=copies[0]
        bpy.ops.export_scene.gltf(filepath=str(destination),export_format='GLB',
                                 use_selection=True,export_yup=True)
    finally:
        for copy in copies:
            mesh=copy.data
            bpy.data.objects.remove(copy,do_unlink=True)
            bpy.data.meshes.remove(mesh)
