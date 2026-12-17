import sys, math
from pathlib import Path
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
import bpy
from scene_helpers import reset,material,box,disk,tube,circle,area,finish
reset()
wood=material('Walnut',(.18,.065,.025))
gold=material('Brass',(.58,.32,.08),.7,.27)
felt=material('Green felt',(.035,.20,.13))
red=material('Oxblood leather',(.26,.035,.04))
dark=material('Dark stone',(.035,.05,.055))
cream=material('Ivory',(.67,.54,.34))
glow=material('Warm light',(.95,.58,.22),0,.4,2)
box('Cutaway plinth',(0,0,-.25),(10,8,.5),dark,.12)
box('Floor',(0,0,.02),(9.8,7.8,.1),wood,.04)
box('Rear wall',(0,3.8,2),(9.8,.2,4),cream,.05)
box('Side wall',(-4.8,0,2),(.2,7.6,4),cream,.05)
for x in [-3.8,-1.9,0,1.9,3.8]:
 box('Wall inset',(x,3.65,2.2),(1.65,.12,3.1),red,.08)
 for dx in [-.77,.77]:
  box('Brass trim',(x+dx,3.56,2.2),(.035,.06,3),gold,.01)
for x in [-2.4,2.4]:
 disk('Table foot',(x,0,.15),.65,.2,dark)
 disk('Pedestal',(x,0,.65),.23,.9,gold)
 o=disk('Table rim',(x,0,1.15),1.48,.23,wood);o.scale.y=.73
 o=disk('Felt inset',(x,0,1.28),1.34,.045,felt);o.scale.y=.73
 for j in range(8):
  a=math.tau*j/8
  xx=x+1.85*math.cos(a); yy=1.35*math.sin(a)
  disk('Chair foot',(xx,yy,.12),.25,.12,gold)
  disk('Chair stem',(xx,yy,.42),.075,.55,dark)
  box('Leather seat',(xx,yy,.72),(.53,.53,.18),red,.09)
  box('Chair back',(xx,yy+.20,.98),(.53,.12,.5),red,.07)
 for j in range(6):
  disk('Table token',(x-.65+j*.25,-.3,1.34),.075,.04,cream if j%2 else red)
for x in [-3.5,0,3.5]:
 tube('Pendant cord',[(x,1.5,3.95),(x,1.5,3.3)],.025,gold)
 disk('Pendant shade',(x,1.5,3.22),.33,.16,gold)
 disk('Diffuser',(x,1.5,3.13),.28,.025,glow)
area((2,-5,9),(1,.73,.4),3200,5,(0,0,1))
area((-6,2,6),(.22,.7,1),1800,4,(0,0,1))
finish(out,'casino',22)
