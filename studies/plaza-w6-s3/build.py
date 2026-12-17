"""Interpretive Stuttgart civic square. No event performance is staged."""
import bpy, sys, math, random
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from scene_helpers import reset,material,mesh,box,disk,tube,circle,area,finish
reset();rng=random.Random(603)
stone=material('Warm limestone',(.40,.32,.21))
roof=material('Slate roof',(.065,.09,.105),.25)
trim=material('Pale carved stone',(.60,.50,.34))
glass=material('Window glass',(.055,.14,.17),.45,.23)
wood=material('Dark oak',(.15,.064,.025))
pave=[material('Paving '+str(i),c) for i,c in enumerate([(.22,.22,.17),(.27,.25,.19),(.31,.28,.21)])]
dark=material('Base stone',(.055,.075,.075))
cyan=material('Cyan rim',(.01,.56,.67),.1,.3,2)
gold=material('Brass detail',(.55,.32,.09),.65,.28)
box('Cutaway',(0,0,-.25),(11,8.5,.48),dark,.12)
box('Rim',(0,-4.24,-.27),(10.7,.025,.035),cyan,.01)
for i in range(22):
 for j in range(17):
  box('Paving slab',(-5.25+i*.50,-4+j*.50,.015),(.488,.488,.06),rng.choice(pave),.006)
# Civic facade with a stepped roofline and recessed window frames.
for cx,width,height in [(-3.4,3.3,3.65),(0,3.5,4.55),(3.4,3.3,3.65)]:
 box('Civic masonry',(cx,2.6,height/2),(width,2.1,height),stone,.05)
 for z in [.22,1.75,height-.18]:
  box('Stone course',(cx,1.51,z),(width+.05,.18,.13),trim,.02)
 box('Slate roof',(cx,2.6,height+.08),(width+.15,2.3,.19),roof,.06)
 for x in [cx-width*.32,cx,cx+width*.32]:
  for z in [1.03,2.65]:
   box('Window surround',(x,1.50,z),(.77,.18,1.13),trim,.035)
   box('Recess glazing',(x,1.39,z),(.61,.07,.94),glass,.015)
   box('Window mullion',(x,1.34,z),(.035,.06,.96),wood,.006)
   box('Window sill',(x,1.30,z-.55),(.84,.30,.08),trim,.015)
box('Entry surround',(0,1.30,.89),(1.0,.25,1.75),trim,.06)
box('Entry door',(0,1.15,.83),(.78,.09,1.59),wood,.03)
# Low stone fountain and benches provide a legible foreground.
disk('Fountain basin',(0,-1.25,.15),.83,.24,trim)
disk('Water',(0,-1.25,.28),.71,.025,glass)
tube('Basin rim',circle(0,-1.25,.29,.77),.045,stone)
for x in [-3.1,3.1]:
 for dx in [-.55,.55]:
  box('Bench support',(x+dx,-1.8,.25),(.16,.45,.48),dark,.025)
 for j in range(4):
  box('Bench slat',(x,-2.02+j*.15,.51),(1.55,.12,.10),wood,.02)
area((3,-6,9),(1,.77,.48),3200,5,(0,0,1))
area((-6,1,6),(.24,.68,1),1700,4,(0,0,1))
finish(out,'plaza',22)
