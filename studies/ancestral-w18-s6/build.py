"""Interpretive ancestral landscape. No characters or encounter are staged."""
import sys, math, random
from pathlib import Path
from mathutils import Vector, noise
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from scene_helpers import reset, material, mesh, disk, tube, circle, area, finish
reset();rng=random.Random(180106)
rock=material('Dark violet cutaway',(.085,.065,.13))
water=material('Still violet water',(.10,.055,.21),.48,.22)
bark=material('Pale ancestral bark',(.38,.30,.29))
leaves=[material('Violet canopy '+str(i),c,.08,.48,.18) for i,c in enumerate([
 (.22,.07,.39),(.36,.13,.48),(.47,.22,.54)])]
light=material('Distant points',(.65,.42,.92),.1,.3,2)
edge=material('Cyan edge',(.012,.57,.69),.15,.28,2)
gold=material('Gold edge',(.85,.43,.07),.15,.28,2)
disk('Cutaway base',(0,0,-.55),8,.9,rock)
# A gently displaced, vertex-tinted surface survives GLB export.
v=[(0,0,.012)];f=[];segments=192;rings=48
for j in range(1,rings+1):
 r=7.94*j/rings
 for i in range(segments):
  a=math.tau*i/segments;x=r*math.cos(a);y=r*math.sin(a)
  h=.008*noise.fractal(Vector((x*1.8,y*2.5,2.1)),1,2,3)
  v.append((x,y,.012+h))
for i in range(segments):f.append((0,1+i,1+(i+1)%segments))
for j in range(rings-1):
 for i in range(segments):
  a=1+j*segments+i;b=1+j*segments+(i+1)%segments
  f.append((a,a+segments,b+segments,b))
surface=mesh('Still rippled water',v,f,water,True)
colors=surface.data.color_attributes.new(name='Water variation',type='FLOAT_COLOR',domain='POINT')
for i,p in enumerate(v):
 n=noise.fractal(Vector((p[0]*.5,p[1]*.5,1)),1,2,3)
 colors.data[i].color=(.10+.025*n,.055+.017*n,.21+.045*n,1)
node=water.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name=colors.name
water.node_tree.links.new(node.outputs['Color'],water.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
tube('Cyan rim',circle(0,0,-.26,8.01)[:49],.036,edge)
tube('Gold rim',circle(0,0,-.26,8.01)[48:],.036,gold)
for x,y in [(-1,2),(2,1),(-3,-2),(3,-3)]:
 for r in [.20,.42,.68,.97]:
  tube('Quiet ripple',circle(x,y,.023,r,64),.009,leaves[1])
# Branches use tapered mesh segments, collected into one exportable object.
v=[];f=[]
def branch(a,b,r1,r2):
 a,b=Vector(a),Vector(b);d=(b-a).normalized()
 u=d.cross(Vector((0,1,0))).normalized();w=d.cross(u).normalized()
 start=len(v);n=7
 for p,r in [(a,r1),(b,r2)]:
  for j in range(n):
   t=math.tau*j/n;v.append(tuple(p+r*(u*math.cos(t)+w*math.sin(t))))
 for j in range(n):
  k=(j+1)%n;f.append((start+j,start+k,start+n+k,start+n+j))
tips=[]
def grow(a,d,r,depth):
 b=Vector(a)+Vector(d);branch(a,b,r,r*.68)
 if depth==0:tips.append(b);return
 for j in range(3 if depth>1 else 2):
  angle=rng.uniform(0,math.tau)
  direction=Vector((math.cos(angle)*.72,math.sin(angle)*.72,rng.uniform(.42,.84)))
  direction=(Vector(d).normalized()*.24+Vector((direction.x*1.3,direction.y*1.3,direction.z*.65))).normalized()*Vector(d).length*rng.uniform(.62,.78)
  grow(b,direction,r*.58,depth-1)
for i in range(8):
 a=math.tau*i/8
 root=Vector((.85*math.cos(a),2+.85*math.sin(a),.035))
 branch(root,Vector((0,2,.65)),.075,.19)
grow(Vector((0,2,.04)),Vector((-.18,.03,2.6)),.35,4)
mesh('Tapered ancestral tree',v,f,bark,True)
for mat in leaves:
 v=[];f=[]
 for tip in tips:
  for j in range(34):
   a=rng.random()*math.tau
   start=tip+Vector((rng.uniform(-.38,.38),rng.uniform(-.38,.38),rng.uniform(-.16,.22)))
   d=Vector((math.cos(a),math.sin(a),rng.uniform(-.3,.7)))*rng.uniform(.10,.22)
   w=Vector((-math.sin(a),math.cos(a),0))*.042
   k=len(v);v.extend([tuple(start),tuple(start+d*.5-w),tuple(start+d*.5+Vector((0,0,.018))),tuple(start+d*.5+w),tuple(start+d)])
   f.extend([(k,k+1,k+2),(k,k+2,k+3),(k+1,k+4,k+2),(k+2,k+4,k+3)])
 mesh('Canopy leaf sprays',v,f,mat,True)
# Small, individually modeled distant points stay within the cutaway perimeter.
v=[];f=[]
for i in range(420):
 a=rng.uniform(0,math.tau);r=rng.uniform(5.7,7.6)
 x,y=r*math.cos(a),r*math.sin(a);z=rng.uniform(.2,4.4)
 q=rng.uniform(.008,.023);k=len(v)
 v.extend([(x-q,y,z),(x+q,y,z),(x,y-q,z),(x,y+q,z),(x,y,z-q),(x,y,z+q)])
 f.extend([(k,k+2,k+5),(k+2,k+1,k+5),(k+1,k+3,k+5),(k+3,k,k+5),
           (k+2,k,k+4),(k+1,k+2,k+4),(k+3,k+1,k+4),(k,k+3,k+4)])
mesh('Distant light points',v,f,light)
area((3,-6,10),(1,.72,.48),2400,6,(0,1,1))
area((-6,3,6),(.45,.22,1),2600,5,(0,2,2))
finish(out,'ancestral',20)
