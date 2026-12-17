"""Interpretive design centre for the Oakland observation. No people are staged."""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from scene_helpers import reset, material, mesh, box, disk, tube, circle, area, finish
reset()
stone=material('Warm concrete',(.37,.32,.24))
wood=material('Oiled walnut',(.19,.08,.032))
steel=material('Dark window frames',(.035,.095,.10),.6,.28)
glass=material('Blue glazing',(.06,.18,.21),.4,.2)
cream=material('Ivory model walls',(.68,.59,.43))
plant=material('Model planting',(.10,.26,.07))
gold=material('Brass details',(.53,.30,.09),.7,.28)
cyan=material('Cyan edge',(.01,.57,.69),.1,.28,2)
dark=material('Cutaway base',(.06,.085,.085))
box('Cutaway plinth',(0,0,-.24),(9.4,7.4,.45),dark,.12)
box('Cyan plinth edge',(0,-3.69,-.25),(9.1,.025,.035),cyan,.01)
box('Floor slab',(0,0,.02),(9.2,7.2,.12),stone,.04)
box('Rear wall',(0,3.5,1.75),(9.2,.18,3.5),stone,.035)
box('Side wall',(-4.5,0,1.75),(.18,7,3.5),stone,.035)
for x in [-3.45,-1.15,1.15,3.45]:
 box('Window surround',(x,3.36,2.23),(2.14,.16,2.24),steel,.05)
 box('Glazing',(x,3.25,2.23),(1.96,.04,2.04),glass,.02)
 for dx in [-.65,0,.65]:
  box('Mullion',(x+dx,3.20,2.23),(.045,.07,2.06),gold,.01)
 box('Sill',(x,3.13,1.19),(2.18,.40,.10),wood,.03)
for y in [-2.3,0,2.3]:
 box('Wall panel',(-4.37,y,1.85),(.10,2.08,3.0),wood,.035)
 for j in range(8):
  box('Wall slat',(-4.29,y-.86+j*.245,1.85),(.05,.06,2.75),gold,.01)
# Large architectural model on a shared worktable.
for x in [-1.75,1.75]:
 for y in [-.83,.83]:
  box('Table leg',(x,y,.51),(.12,.12,1.0),steel,.03)
box('Table top',(0,0,1.05),(4.35,2.5,.18),wood,.08)
box('Model base',(0,0,1.20),(3.8,2.04,.12),cream,.04)
for x,y,w,d,h in [(-1.15,.18,.78,1.16,.55),(-.12,.25,.95,1.1,.76),(1.0,.2,.85,1.2,.63)]:
 box('Model building',(x,y,1.27+h/2),(w,d,h),cream,.04)
 box('Model roof',(x,y,1.28+h),(w+.04,d+.04,.065),steel,.02)
 for i in range(4):
  box('Model glazing',(x-w/2+.12+i*(w-.24)/3,y-d/2-.018,1.31+h*.49),(.10,.035,h*.58),glass,.008)
for x in [-1.55,-.75,.05,.85,1.55]:
 disk('Model planter',(x,-.72,1.30),.14,.07,stone)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.16,location=(x,-.72,1.48))
 bpy.context.object.name='Model canopy';bpy.context.object.scale.z=.82
 bpy.context.object.data.materials.append(plant)
 for p in bpy.context.object.data.polygons:p.use_smooth=True
for x,y in [(-2.75,0),(2.75,0),(0,-2.25)]:
 disk('Chair foot',(x,y,.12),.32,.10,steel)
 disk('Chair stem',(x,y,.36),.075,.44,gold)
 box('Chair cushion',(x,y,.60),(.65,.65,.15),glass,.08)
area((2,-5,9),(1,.76,.47),2600,5,(0,0,1))
area((-6,1,6),(.22,.68,1),1800,4,(0,0,1))
finish(out,'centre',18)
