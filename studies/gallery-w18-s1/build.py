"""Held museum gallery. Display contents remain unspecified."""
import bpy, sys, math
from pathlib import Path
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from scene_helpers import reset,material,mesh,box,disk,tube,circle,area,finish
reset()
wall=material('Museum plaster',(.55,.48,.36))
floor=material('Warm terrazzo',(.29,.23,.15),.15,.32)
dark=material('Dark stone',(.065,.075,.07))
brass=material('Brass',(.52,.31,.10),.65,.27)
glass=material('Display glazing',(.075,.19,.20),.4,.20)
label=material('Label paper',(.72,.63,.45))
cyan=material('Cyan edge',(.01,.58,.68),.1,.3,2)
box('Cutaway base',(0,0,-.23),(9.6,7.5,.45),dark,.10)
box('Edge light',(0,-3.75,-.27),(9.3,.025,.035),cyan,.01)
box('Terrazzo floor',(0,0,.02),(9.4,7.3,.11),floor,.03)
box('Rear wall',(0,3.55,1.9),(9.4,.20,3.8),wall,.03)
box('Side wall',(-4.6,0,1.9),(.20,7.1,3.8),wall,.03)
for z in [.20,3.58]:
 box('Rear molding',(0,3.39,z),(9.2,.14,.12),dark,.02)
 box('Side molding',(-4.45,0,z),(.14,7,.12),dark,.02)
# Glass cases are represented by frames and tinted panels for clear WebGL review.
for x in [-2.9,0,2.9]:
 box('Wall recess',(x,3.40,2.1),(2.30,.12,2.45),dark,.045)
 box('Display backing',(x,3.31,2.1),(2.10,.06,2.22),glass,.025)
 for dx in [-1.08,1.08]:
  box('Case upright',(x+dx,3.19,2.1),(.055,.16,2.3),brass,.01)
 box('Case shelf',(x,3.08,1.03),(2.2,.55,.10),dark,.02)
for x in [-2.3,1.1]:
 box('Display plinth',(x,.15,.48),(1.15,1.15,.91),dark,.055)
 box('Display cap',(x,.15,.97),(1.26,1.26,.12),wall,.03)
 # Empty case avoids asserting the identity of an unverified object.
 for dx in [-.52,.52]:
  for dy in [-.52,.52]:
   tube('Case frame',[(x+dx,.15+dy,1.04),(x+dx,.15+dy,1.85)],.018,brass)
 tube('Case top',[(x-.52,.15-.52,1.85),(x+.52,.15-.52,1.85),(x+.52,.15+.52,1.85),(x-.52,.15+.52,1.85),(x-.52,.15-.52,1.85)],.02,brass)
 box('Label stand',(x,-.67,.38),(.16,.16,.70),dark,.02)
 o=box('Label panel',(x,-.67,.76),(.55,.37,.045),label,.015);o.rotation_euler.x=.4
area((2,-5,9),(1,.78,.48),3000,5,(0,0,1))
area((-6,1,6),(.25,.68,1),1700,4,(0,0,1))
finish(out,'gallery',19)
