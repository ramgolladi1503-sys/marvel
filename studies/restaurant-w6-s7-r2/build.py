"""Add editable anonymous seated blocking rigs to the held restaurant study."""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from scene_helpers import material, mesh, tube
bpy.ops.wm.open_mainfile(filepath=str(out.parent/'restaurant-w6-s7/restaurant.blend'))
scene=bpy.context.scene
skin=[material('Blocking skin '+str(i),c,0,.56) for i,c in enumerate([
 (.38,.21,.13),(.20,.10,.062),(.47,.28,.18)])]
cloth=[material('Blocking fabric '+str(i),c,0,.78) for i,c in enumerate([
 (.055,.12,.16),(.14,.085,.07),(.075,.13,.09)])]
pants=material('Blocking trousers',(.045,.055,.065),0,.8)
hair=material('Blocking hair',(.027,.021,.018),0,.65)
eye=material('Blocking eyes',(.08,.055,.04),0,.45)
shoe=material('Blocking footwear',(.035,.03,.025),.05,.6)

def ellipsoid(name,center,scale,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=center)
 o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(mat)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for p in o.data.polygons:p.use_smooth=True
 return o

def bind(obj,rig,bone):
 g=obj.vertex_groups.new(name=bone)
 g.add(list(range(len(obj.data.vertices))),1,'REPLACE')
 mod=obj.modifiers.new('Blocking rig','ARMATURE');mod.object=rig
 obj.parent=rig

def loft(name, centers, widths, depths, mat):
 verts=[];faces=[];n=24
 for i,c in enumerate(centers):
  c=Vector(c)
  tangent=(Vector(centers[min(i+1,len(centers)-1)])-Vector(centers[max(i-1,0)])).normalized()
  u=Vector((1,0,0));u=(u-tangent*u.dot(tangent)).normalized()
  v=tangent.cross(u).normalized()
  for j in range(n):
   a=math.tau*j/n
   verts.append(tuple(c+u*widths[i]*math.cos(a)+v*depths[i]*math.sin(a)))
 for i in range(len(centers)-1):
  for j in range(n):
   a=i*n+j;b=i*n+(j+1)%n;faces.append((a,b,b+n,a+n))
 faces.extend([tuple(reversed(range(n))),tuple((len(centers)-1)*n+j for j in range(n))])
 o=mesh(name,verts,faces,mat,True)
 sub=o.modifiers.new('Sculpt smoothing','SUBSURF');sub.levels=1;sub.render_levels=1
 return o

def actor(x,y,index):
 data=bpy.data.armatures.new('Seated blocking skeleton')
 rig=bpy.data.objects.new('Anonymous seated performer '+str(index+1),data)
 bpy.context.collection.objects.link(rig)
 bpy.context.view_layer.objects.active=rig;rig.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 def bone(name,a,b,parent=None):
  o=data.edit_bones.new(name);o.head=a;o.tail=b
  if parent:o.parent=data.edit_bones[parent]
 bone('Torso',(x,y,.66),(x,y,1.36))
 bone('Head',(x,y,1.36),(x,y,1.76),'Torso')
 for sign,side in [(-1,'L'),(1,'R')]:
  shoulder=(x+sign*.24,y,1.27);elbow=(x+sign*.30,y-.20,1.02);wrist=(x+sign*.22,y-.52,.99)
  hip=(x+sign*.14,y,.70);knee=(x+sign*.15,y-.48,.53);ankle=(x+sign*.15,y-.49,.13)
  bone('UpperArm.'+side,shoulder,elbow,'Torso')
  bone('Forearm.'+side,elbow,wrist,'UpperArm.'+side)
  bone('Thigh.'+side,hip,knee,'Torso')
  bone('Shin.'+side,knee,ankle,'Thigh.'+side)
 bpy.ops.object.mode_set(mode='OBJECT');rig.show_in_front=True
 def attach(o,b):bind(o,rig,b)
 attach(loft('Tailored torso',[(x,y,.65),(x,y,.75),(x,y,1.03),(x,y,1.23),(x,y,1.32),(x,y,1.37)],
  [.16,.20,.21,.26,.23,.11],[.13,.15,.15,.15,.13,.09],cloth[index]),'Torso')
 attach(loft('Neck',[(x,y,1.31),(x,y,1.45)],[.085,.075],[.08,.07],skin[index]),'Head')
 # Smooth facial volume with shaped jaw, brow and crown.
 attach(loft('Head sculpt',[(x,y-.015,z) for z in [1.42,1.46,1.54,1.63,1.71,1.76]],
  [.07,.105,.125,.128,.105,.045],[.08,.10,.12,.115,.10,.055],skin[index]),'Head')
 attach(ellipsoid('Nose',(x,y-.125,1.57),(.035,.043,.05),skin[index]),'Head')
 for sign in [-1,1]:
  attach(ellipsoid('Ear',(x+sign*.125,y,1.57),(.026,.038,.053),skin[index]),'Head')
  attach(ellipsoid('Eye',(x+sign*.049,y-.113,1.62),(.025,.012,.012),eye),'Head')
  attach(ellipsoid('Brow',(x+sign*.05,y-.115,1.65),(.041,.014,.012),hair),'Head')
 attach(ellipsoid('Hair cap',(x,y+.015,1.704),(.128,.12,.077),hair),'Head')
 # Fabric collar follows the neckline.
 attach(tube('Collar seam',[(x+.105*math.cos(math.tau*i/48),y+.09*math.sin(math.tau*i/48),1.345) for i in range(49)],.012,cloth[index]),'Torso')
 for sign,side in [(-1,'L'),(1,'R')]:
  a=(x+sign*.24,y,1.27);e=(x+sign*.30,y-.20,1.02);w=(x+sign*.22,y-.52,.99)
  attach(loft('Sleeve',[a,tuple(Vector(a).lerp(Vector(e),.55)),e],[.105,.10,.075],[.105,.09,.075],cloth[index]),'UpperArm.'+side)
  attach(loft('Forearm sleeve',[e,tuple(Vector(e).lerp(Vector(w),.5)),w],[.077,.07,.052],[.078,.07,.05],cloth[index]),'Forearm.'+side)
  attach(ellipsoid('Resting hand',(w[0],w[1]-.045,w[2]),(.055,.09,.035),skin[index]),'Forearm.'+side)
  hip=(x+sign*.14,y,.70);k=(x+sign*.15,y-.48,.53);ank=(x+sign*.15,y-.49,.13)
  attach(loft('Trouser thigh',[hip,tuple(Vector(hip).lerp(Vector(k),.5)),k],[.12,.115,.09],[.13,.12,.10],pants),'Thigh.'+side)
  attach(loft('Trouser lower leg',[k,tuple(Vector(k).lerp(Vector(ank),.5)),ank],[.09,.084,.06],[.10,.085,.065],pants),'Shin.'+side)
  attach(ellipsoid('Shoe',(ank[0],ank[1]-.07,.115),(.078,.16,.075),shoe),'Shin.'+side)
 # Subtle proposed resting motion for review, with no canonical performance claim.
 for frame,tilt,turn in [(1,0,0),(48,.025,.10),(96,0,0),(144,-.015,-.06),(180,0,0)]:
  for name,angles in [('Torso',(tilt,0,0)),('Head',(tilt*.5,0,turn*(-1 if index%2 else 1)))]:
   pose=rig.pose.bones[name];pose.rotation_mode='XYZ';pose.rotation_euler=angles
   pose.keyframe_insert(data_path='rotation_euler',frame=frame,group=name)
 if rig.animation_data and rig.animation_data.action:
  rig.animation_data.action.name='Held seated blocking '+str(index+1)
 rig.select_set(False)
for i,x in enumerate([-2.9,0,2.9]):actor(x,2.62,i)
scene.frame_start=1;scene.frame_end=180;scene.render.fps=30;scene.frame_set(1)
scene['blocking_status']='Anonymous seated rigs. Source identity and performance review pending.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'restaurant.blend'))
scene.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
