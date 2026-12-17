"""Held diner interior and intact table setting. No action is staged."""
import bpy, sys, math
from pathlib import Path
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from scene_helpers import reset,material,mesh,box,disk,tube,circle,area,finish
reset()
cream=material('Cream enamel',(.62,.51,.34),.1,.3)
red=material('Red vinyl',(.32,.038,.024),0,.38)
chrome=material('Brushed chrome',(.45,.49,.47),.85,.23)
tile=material('Dark tile',(.055,.075,.075))
light=material('Light tile',(.34,.32,.23))
wood=material('Laminate table',(.22,.10,.04),.05,.32)
white=material('Porcelain',(.76,.68,.51),0,.23)
cyan=material('Cyan edge',(.01,.58,.68),.1,.3,2)
box('Cutaway base',(0,0,-.23),(9.5,7.4,.45),tile,.10)
box('Edge light',(0,-3.70,-.27),(9.2,.025,.035),cyan,.01)
for i in range(19):
 for j in range(14):
  box('Floor tile',(-4.5+i*.50,-3.25+j*.50,.02),(.49,.49,.06),light if (i+j)%2 else tile,.007)
box('Rear wall',(0,3.5,1.8),(9.4,.18,3.6),cream,.03)
box('Side wall',(-4.6,0,1.8),(.18,7,3.6),cream,.03)
for z in [.15,1.28,3.48]:
 box('Rear chrome rail',(0,3.36,z),(9.2,.12,.09),chrome,.02)
for x in [-3.1,0,3.1]:
 box('Window frame',(x,3.35,2.4),(2.75,.15,1.96),chrome,.04)
 box('Window pane',(x,3.25,2.4),(2.54,.06,1.74),tile,.02)
 box('Window divider',(x,3.20,2.4),(.05,.07,1.76),chrome,.01)
 box('Booth base',(x,2.75,.30),(2.5,.73,.53),wood,.04)
 box('Vinyl seat',(x,2.70,.58),(2.48,.76,.19),red,.08)
 box('Vinyl back',(x,3.06,1.0),(2.48,.19,.78),red,.07)
 for dx in [-.9,-.45,0,.45,.9]:
  box('Seat piping',(x+dx,2.94,1.0),(.02,.03,.60),cream,.008)
 for y in [1.55,-1.45]:
  disk('Table foot',(x,y,.13),.33,.12,chrome)
  disk('Table pedestal',(x,y,.48),.09,.67,chrome)
  box('Table edge',(x,y,.83),(1.66,1.08,.12),chrome,.09)
  box('Table top',(x,y,.90),(1.60,1.02,.09),wood,.075)
  disk('Saucer',(x-.38,y,.97),.18,.035,white)
  disk('Cup base',(x-.38,y,1.01),.075,.07,white)
  tube('Cup rim',circle(x-.38,y,1.05,.075,40),.014,white)
area((2,-5,9),(1,.72,.40),3000,5,(0,0,1))
area((-6,1,6),(.22,.68,1),1700,4,(0,0,1))
finish(out,'diner',19)
