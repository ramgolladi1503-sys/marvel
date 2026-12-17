"""Shared Blender helpers for held environmental studies."""
import bpy
import math
from pathlib import Path
from mathutils import Vector

def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    return bpy.context.scene

def material(name, color, metal=0, rough=.5, emission=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    p.inputs['Emission Color'].default_value=(*color,1)
    p.inputs['Emission Strength'].default_value=emission
    return m

def mesh(name, verts, faces, mat, smooth=False):
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    if smooth:
        for p in data.polygons:p.use_smooth=True
    return obj

def box(name,loc,dim,mat,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object;o.name=name;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new('Soft edge','BEVEL');b.width=bevel;b.segments=3
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    return o

def disk(name,loc,r,h,mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=h,location=loc)
    o=bpy.context.object;o.name=name;o.data.materials.append(mat)
    return o

def tube(name,points,r,mat):
    v=[];f=[]
    for i,p in enumerate(points):
        p=Vector(p);t=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)])).normalized()
        u=t.cross(Vector((0,0,1)))
        if u.length<.01:u=t.cross(Vector((1,0,0)))
        u.normalize();w=t.cross(u).normalized()
        for j in range(6):
            a=math.tau*j/6;v.append(tuple(p+r*(u*math.cos(a)+w*math.sin(a))))
    for i in range(len(points)-1):
        for j in range(6):
            a=i*6+j;b=i*6+(j+1)%6;f.append((a,b,b+6,a+6))
    return mesh(name,v,f,mat,True)

def circle(x,y,z,r,n=96):
    return [(x+r*math.cos(math.tau*i/n),y+r*math.sin(math.tau*i/n),z) for i in range(n+1)]

def area(loc,color,power,size,target):
    bpy.ops.object.light_add(type='AREA',location=loc)
    o=bpy.context.object;o.data.color=color;o.data.energy=power;o.data.size=size
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()

def finish(folder,name,scale=20):
    s=bpy.context.scene
    bpy.ops.object.camera_add(location=(8,-13,9));cam=bpy.context.object
    cam.rotation_euler=(Vector((0,0,1.3))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=scale;s.camera=cam
    s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=True
    s.render.resolution_x=1440;s.render.resolution_y=900;s.render.resolution_percentage=100
    s.world.use_nodes=True
    s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/(name+'.blend')))
    s.render.filepath=str(folder/'preview.png');bpy.ops.render.render(write_still=True)
