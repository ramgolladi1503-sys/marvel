"""Held Sanctum room and sculpted garment display. No character action is staged."""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from scene_helpers import reset, material, mesh, box, disk, tube, circle, area, finish
reset()
stone=material('Carved umber stone',(.12,.09,.065))
plaster=material('Warm limestone',(.31,.24,.16))
wood=material('Dark oak',(.105,.042,.019))
gold=material('Patinated brass',(.49,.28,.09),.7,.3)
glass=material('Amber glazing',(.32,.17,.055),.45,.23,.35)
red=material('Crimson woven fabric',(.36,.025,.035),.05,.64)
lining=material('Deep red lining',(.14,.013,.02),.02,.7)
edge=material('Cyan edge',(.01,.55,.68),.1,.28,2)
amber=material('Amber edge',(.85,.43,.06),.1,.28,2)
box('Cutaway foundation',(0,0,-.23),(9.3,7.3,.45),stone,.10)
box('Cyan base edge',(0,-3.65,-.27),(9.02,.025,.035),edge,.01)
box('Amber base edge',(4.65,0,-.27),(.025,7.05,.035),amber,.01)
for i in range(18):
 for j in range(14):
  box('Stone floor tile',(-4.25+i*.50,-3.25+j*.50,.018),(.49,.49,.06),plaster if (i+j)%3 else stone,.008)
box('Rear masonry',(0,3.5,1.9),(9.2,.2,3.8),plaster,.03)
box('Side masonry',(-4.5,0,1.9),(.2,7,3.8),plaster,.03)
for z in [.15,.95,3.65]:
 box('Rear moulding',(0,3.35,z),(9.1,.14,.12),wood,.025)
 box('Side moulding',(-4.35,0,z),(.14,6.9,.12),wood,.025)
# Circular window with radial ribs, an architectural motif of the proposed room.
o=disk('Window glass',(0,3.35,2.44),1.07,.09,glass)
o.rotation_euler.x=math.pi/2
def window_circle(r):
 return [(r*math.cos(math.tau*i/96),3.23,2.44+r*math.sin(math.tau*i/96)) for i in range(97)]
for r in [.27,.62,1.08,1.16]:tube('Window tracery',window_circle(r),.035,gold)
for i in range(16):
 a=math.tau*i/16
 tube('Window spokes',[(r*math.cos(a),3.22,2.44+r*math.sin(a)) for r in [.27,1.08]],.022,gold)
# Shelves occupy the side wall, leaving the display unobscured.
for y in [-2.15,0,2.15]:
 box('Shelf backing',(-4.32,y,2.05),(.14,1.95,2.95),wood,.03)
 for z in [.72,1.45,2.18,2.91,3.53]:
  box('Shelf',(-4.04,y,z),(.65,2.0,.10),wood,.02)
 for z in [.79,1.52,2.25,2.98]:
  for k in range(7):
   box('Book spine',(-3.93,y-.78+k*.25,z+.25),(.32,.19,.50),stone if k%3 else gold,.02)
# Display support and sculpted cloak with a broad collar and folded hem.
disk('Display base',(0,.8,.12),1.08,.18,stone)
tube('Display edge',circle(0,.8,.22,1.03),.025,gold)
tube('Display support',[(0,.8,.2),(0,.8,2.9)],.055,gold)
v=[];f=[];N=72;L=24
for j in range(L+1):
 t=j/L
 for i in range(N+1):
  a=-math.pi*.86+math.pi*1.72*i/N
  width=.39+.53*(1-t)**1.3
  fold=(.035+.055*(1-t))*math.cos(9*a+1.2*t)
  x=(width+fold)*math.sin(a)
  y=.8+(width*.48+fold)*math.cos(a)
  z=.36+2.47*t+.06*(1-t)*math.cos(5*a)
  v.append((x,y,z))
for j in range(L):
 for i in range(N):
  k=j*(N+1)+i;f.append((k,k+1,k+N+2,k+N+1))
mesh('Folded cloak surface',v,f,red,True)
for side in [0,N]:
 tube('Embroidered cloak edge',[v[j*(N+1)+side] for j in range(L+1)],.025,gold)
tube('Hem embroidery',[v[i] for i in range(N+1)],.025,gold)
for side in [-1,1]:
 tube('Raised collar',[(side*(.12+.38*t),.79-.08*t,2.77+.50*math.sin(t*math.pi/2)) for t in [i/24 for i in range(25)]],.075,lining)
area((3,-5,9),(1,.72,.40),2800,5,(0,0,1))
area((-6,1,6),(.22,.65,1),1900,4,(0,0,1))
finish(out,'sanctum',18)
