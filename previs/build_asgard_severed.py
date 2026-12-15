"""Original severed Asgard bridge environment study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/asgard-severed';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Honey gold',[.71,.38,.10,1],.72,.28),
 ('Pale gilding',[.90,.66,.30,1],.64,.25),
 ('Bronze shadow',[.21,.095,.032,1],.64,.4),
 ('Weathered sandstone',[.60,.38,.18,1],.15,.65),
 ('Blue crystal',[.17,.47,.60,1],.33,.25),
 ('Cliff basalt',[.20,.24,.28,1],.13,.85),
 ('Moss',[.17,.28,.12,1],.03,.86),
 ('Foliage',[.23,.34,.11,1],.03,.8),
 ('Water',[.18,.46,.52,1],.4,.2),
 ('Foam',[.68,.77,.74,1],.05,.68),
 ('Window shadow',[.055,.14,.19,1],.36,.22)]
parts=[{'p':[],'n':[],'uv':[],'i':[]} for _ in materials]
def face(m,pts):
 p=parts[m]; v=np.array(pts,dtype=float); n=np.cross(v[1]-v[0],v[2]-v[0]); l=np.linalg.norm(n)
 if l<1e-9:return
 n/=l; start=len(p['p'])
 for a in v:
  p['p'].append(a.tolist());p['n'].append(n.tolist())
  axis=int(np.argmax(abs(n))); uv=([a[2],a[1]] if axis==0 else [a[0],a[2]] if axis==1 else [a[0],a[1]])
  p['uv'].append([uv[0]*.65,uv[1]*.65])
 for j in range(1,len(v)-1):p['i'].extend([start,start+j,start+j+1])
def box(x,y,z,w,h,d,m,bevel=.025):
 # Chamfered horizontal perimeter and bevel rings.
 b=min(bevel,w/4,d/4,h/3)
 def ring(y,sh):
  X=w/2-sh;Z=d/2-sh;c=min(b,X/2,Z/2)
  return [(x+a,y,z+q) for a,q in [(-X+c,-Z),(X-c,-Z),(X,-Z+c),(X,Z-c),(X-c,Z),(-X+c,Z),(-X,Z-c),(-X,-Z+c)]]
 rings=[ring(y-h/2,b),ring(y-h/2+b,0),ring(y+h/2-b,0),ring(y+h/2,b)]
 face(m,rings[0][::-1]);face(m,rings[-1])
 for a,c in zip(rings,rings[1:]):
  for i in range(8):j=(i+1)%8;face(m,[a[i],a[j],c[j],c[i]])
from tube_geometry import make_tube
tube=make_tube(face)
def shard(x,y,z,r,h,m):
 base=[np.array([x+r*math.cos(k*math.tau/5),y,z+r*math.sin(k*math.tau/5)]) for k in range(5)]
 top=[v+np.array([.12*h,.72*h,0]) for v in base];tip=np.array([x+.2*h,y+h,z])
 for k in range(5):
  j=(k+1)%5;face(m,[base[k],base[j],top[j],top[k]]);face(m,[top[k],top[j],tip])
 face(m,base[::-1])
# Radial cliff strata with a broken, irregular rim.
N=88
angles=np.arange(N)*math.tau/N
jitter=rng.uniform(.94,1.07,N)
rings=[]
for height,scale in [(-25,.35),(-21,.66),(-16,.82),(-10,.96),(-5,1.01),(-1,1.0),(-.15,.96)]:
 ring=[]
 for k,t in enumerate(angles):
  r=scale*jitter[k]*rng.uniform(.97,1.03)
  ring.append((24*r*math.cos(t),height+rng.uniform(-.5,.5),-24+20*r*math.sin(t)))
 rings.append(ring)
for n,(a,b) in enumerate(zip(rings,rings[1:])):
 for k in range(N):
  q=(k+1)%N
  m=6 if n==5 else 5
  face(m,[a[k],a[q],b[q]]);face(m,[a[k],b[q],b[k]])
# Uneven but walkable upper terrace.
top=rings[-1]
for k in range(N):
 q=(k+1)%N
 face(6,[top[k],top[q],(0,-.15,-24)])
# Continuous eroded ridges. Smooth normals are derived from neighboring heights.
def noise2(x,z):
 return (math.sin(x*1.71+math.cos(z*1.39))*math.cos(z*1.27+math.sin(x*.92))
       +.5*math.sin(x*3.1+z*2.7)*math.cos(z*3.8-x*.8)
       +.25*math.sin(x*7.3-z*4.1)*math.cos(z*6.4+x*2.3))
def height(x,z):
 ridge=0.
 for cx,cz,h,wx,wz in [(-28,-42,16,10,9),(-16,-48,23,12,10),(-1,-51,24,12,11),(15,-47,21,13,10),(29,-40,15,10,9)]:
  d=((x-cx)/wx)**2+((z-cz)/wz)**2
  ridge=max(ridge,h*math.exp(-d*1.35))
 return -1.2+ridge*(.92+.12*noise2(x*.27,z*.27)) + min(ridge/5,1)*.55*noise2(x*.65,z*.65)
def smooth_face(m,pts,normals):
 start=len(parts[m]['p']);face(m,pts)
 if len(parts[m]['p'])==start:return
 for i,n in enumerate(normals):
  n=np.array(n,float);parts[m]['n'][start+i]=(n/np.linalg.norm(n)).tolist()
xs=np.linspace(-41,41,151);zs=np.linspace(-63,-30,71)
H=np.array([[height(x,z) for x in xs] for z in zs])
dz,dx=np.gradient(H,zs,xs)
def mountain_vertex(j,k):
 return (xs[k],H[j,k],zs[j]),(-dx[j,k],1,-dz[j,k])
for j in range(len(zs)-1):
 for k in range(len(xs)-1):
  for corners in [[(j,k),(j+1,k),(j+1,k+1)],[(j,k),(j+1,k+1),(j,k+1)]]:
   v,n=zip(*(mountain_vertex(a,b) for a,b in corners))
   m=9 if sum(p[1] for p in v)/3>19+noise2(xs[k]*.4,zs[j]*.4)*1.4 else 5
   smooth_face(m,v,n)
# Continuous valley floor anchors the cliff and the bridge in a wider landscape.
def smoothstep(a,b,x):
 u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
def valley(x,z):
 side=smoothstep(23,62,abs(x))
 rear=smoothstep(38,71,-z)
 bank=max(side,rear)
 return -19.5+bank*(23+3*noise2(x*.20,z*.20))+1.1*noise2(x*.44,z*.44)*bank
vx=np.linspace(-78,78,181);vz=np.linspace(-78,58,151)
vh=np.array([[valley(x,z) for x in vx] for z in vz]);vdz,vdx=np.gradient(vh,vz,vx)
def valley_vertex(j,k):
 return (vx[k],vh[j,k],vz[j]),(-vdx[j,k],1,-vdz[j,k])
for j in range(len(vz)-1):
 for k in range(len(vx)-1):
  for corners in [[(j,k),(j+1,k),(j+1,k+1)],[(j,k),(j+1,k+1),(j,k+1)]]:
   v,n=zip(*(valley_vertex(a,b) for a,b in corners))
   smooth_face(5 if vh[j,k]<-8 else 6,v,n)
# Rippling river surface. Terrain and cliff geometry occlude the water naturally.
wx=np.linspace(-55,55,111);wz=np.linspace(-65,57,123)
def wave(x,z):
 return -15.3+.055*math.sin(x*1.5+z*.7)+.032*math.sin(z*2.1-x*.8)
def water_vertex(x,z):
 y=wave(x,z);e=.01
 return (x,y,z),(-(wave(x+e,z)-wave(x-e,z))/(2*e),1,-(wave(x,z+e)-wave(x,z-e))/(2*e))
for j in range(len(wz)-1):
 for k in range(len(wx)-1):
  for coords in [[(k,j),(k,j+1),(k+1,j+1)],[(k,j),(k+1,j+1),(k+1,j)]]:
   v,n=zip(*(water_vertex(wx[a],wz[b]) for a,b in coords));smooth_face(8,v,n)
# Waterfalls follow the cliff lip and descend in folded sheets.
for t in np.linspace(0,math.tau,26,endpoint=False):
 if abs(math.cos(t))<.16 and math.sin(t)>0:continue
 x=24*math.cos(t);z=-24+20*math.sin(t)
 tangent=np.array([-math.sin(t),0,math.cos(t)])
 width=rng.uniform(.35,1.35)
 strips=[]
 for j in range(9):
  u=j/8;center=np.array([x*(1+.07*u),-.05-22*u,z+(z+24)*.07*u])
  strips.append([center+tangent*width*(k/4-.5)+np.array([.09*math.sin(j*1.7+k),0,.09*math.cos(j+k)]) for k in range(5)])
 for a,b in zip(strips,strips[1:]):
  for k in range(4):face(8,[a[k],a[k+1],b[k+1],b[k]])
 for k in range(2):
  pts=[np.array([x*(1+.07*u),-.05-22*u,z+(z+24)*.07*u])+tangent*width*(k-.5)*.55 for u in np.linspace(0,1,15)]
  tube(pts,.028,9,5)
# Conical and radial architectural forms, with recessed window bays.
def radial(x,y,z,rings,m,n=16):
 out=[]
 for h,r in rings:
  out.append([(x+r*math.cos(k*math.tau/n),y+h,z+r*math.sin(k*math.tau/n)) for k in range(n)])
 for a,b in zip(out,out[1:]):
  for k in range(n):
   q=(k+1)%n;face(m,[a[k],a[q],b[q],b[k]])
 face(m,out[-1])
def arch_front(x,y,z,w,h,m):
 pts=[(x-w/2,y,z),(x-w/2,y+h-w/2,z)]
 pts += [(x+math.cos(t)*w/2,y+h-w/2+math.sin(t)*w/2,z) for t in np.linspace(math.pi,0,13)]
 pts.append((x+w/2,y,z));tube(pts,.065,m,7)
def tower(x,z,r,h):
 radial(x,0,z,[(0,r*1.32),(.35,r*1.32),(.5,r*1.13),(h*.13,r*1.13),(h*.15,r),(h*.75,r*.76),(h*.78,r*.92)],3)
 for y in [h*.15,h*.38,h*.73,h*.78]:
  rr=r*(1-.3*y/h)
  radial(x,y,z,[(0,rr*1.1),(.13,rr*1.14),(.23,rr*1.05)],1)
 for k in range(12):
  t=k*math.tau/12
  pts=[(x+r*(1.03-.27*u)*math.cos(t),h*(.16+.59*u),z+r*(1.03-.27*u)*math.sin(t)) for u in np.linspace(0,1,5)]
  tube(pts,max(.045,r*.045),1,6)
  if k%2==0:
   t+=math.pi/12
   pts=[(x+r*(.99-.19*u)*math.cos(t),h*(.25+.39*u),z+r*(.99-.19*u)*math.sin(t)) for u in np.linspace(0,1,5)]
   tube(pts,r*.12,10,7)
 radial(x,h*.78,z,[(0,r*.99),(.025*h,r*1.02),(.055*h,r*.94),(.09*h,r*.72),(.13*h,r*.49),(.17*h,r*.30),(.21*h,r*.15),(.25*h,.025)],0,32)
 radial(x,h*1.03,z,[(0,r*.11),(.045*h,r*.035),(.10*h,.008)],1)
 for k in range(8):
  t=k*math.tau/8
  tube([(x+r*a*math.cos(t),h*b,z+r*a*math.sin(t)) for a,b in [(1,.78),(.82,.85),(.4,.93),(.1,1.0)]],.045,1,6)
# Palace terrace, steps and layered central hall.
for y,w,d in [(0,20,12),(.25,19,11.2),(.5,18,10.4),(.75,17,9.6)]:
 box(0,y,-26,w,.26,d,3,.05)
box(0,4.0,-26,14,6.4,7.5,3,.12)
for y in [1.05,2.0,6.9,7.25]:
 box(0,y,-26,14.6,.19,8.1,1,.04)
for x in np.linspace(-6.1,6.1,13):
 # Dark inset panels and raised arch surrounds facing the approach.
 box(x,3.7,-22.20,.73,3.1,.07,10,.02)
 arch_front(x,2.18,-22.12,.83,3.2,1)
 tube([(x,2.2,-22.07),(x,4.8,-22.07)],.025,0,5)
 box(x,6.4,-22.08,.28,.32,.16,0)
for x in np.linspace(-7,7,15):
 box(x,7.65,-22.25,.18,.7,.2,0)
box(0,8,-26,15,.32,8.3,0)
for x,z,r,h in [(0,-26,2.4,22),(-5.6,-24,1.25,13),(5.6,-24,1.25,13),(-4.5,-29,1.5,16),(4.5,-29,1.5,16)]:
 tower(x,z,r,h)
# Physically separated bridge spans. The gap contains no deck or rails.
for z in np.arange(-20,34,.8):
 if 8.5<z<16:continue
 box(0,-.18,z,4.8,.32,.79,3,.025)
 for x in [-1.85,1.85]:box(x,.005,z,.22,.035,.74,4,.01)
 for x in [-.9,0,.9]:box(x,.005,z,.86,.035,.73,3 if rng.random()<.75 else 0,.01)
for x in [-2.4,2.4]:
 for lo,hi in [(-20,8.4),(16.4,34)]:
  for y,r,m in [(.12,.13,0),(1.1,.064,1),(.35,.05,0)]:tube([(x,y,lo),(x,y,hi)],r,m)
 for z in np.arange(-20,34,1.5):
  if 7.2<z<16.5:continue
  box(x,.58,z,.13,1.05,.13,0)
  radial(x,1.08,z,[(0,.13),(.18,.085),(.34,.008)],1,8)
  if z+1.5<8.4 or z>16.4:
   tube([(x,.7+.3*math.sin(t*math.tau),z+1.5*t) for t in np.linspace(0,1,13)],.025,1,5)
 for z in np.arange(-18,32,6):
  if 3<z<16:continue
  box(x,-4.3,z,.36,8.2,.5,0)
  pts=[(x,-7+6*math.sin(t*math.pi),z+6*t) for t in np.linspace(0,1,25)]
  tube(pts,.26,0,8);tube([(a,b+.28,c) for a,b,c in pts],.09,1,6)
# Broken edges expose the crystalline deck core and scattered fragments.
for end,sign in [(8.4,1),(16.4,-1)]:
 for k in range(45):
  x=rng.uniform(-2.35,2.35);z=end+sign*rng.uniform(-.3,.7)
  shard(x,-.35,z,rng.uniform(.045,.19),rng.uniform(.10,.38),int(rng.choice([0,3,4,5])))
 for k in range(25):
  x=rng.uniform(-2.8,2.8);z=end+sign*rng.uniform(.8,3.2)
  shard(x,rng.uniform(-2.8,-.2),z,rng.uniform(.03,.14),rng.uniform(.08,.3),int(rng.choice([0,3,4])))
# Small terraces and planted groves create scale against the palace.
def leaf_cluster(x,y,z,rx,ry,rz,m):
 # Irregular nested ellipsoids, with smoothly varying leaf normals.
 n=11;levels=6;rings=[]
 for j in range(1,levels):
  phi=math.pi*j/levels;ring=[]
  for k in range(n):
   t=k*math.tau/n;v=rng.uniform(.83,1.14)
   p=np.array([x+rx*v*math.sin(phi)*math.cos(t),y+ry*math.cos(phi),z+rz*v*math.sin(phi)*math.sin(t)])
   normal=np.array([(p[0]-x)/rx**2,(p[1]-y)/ry**2,(p[2]-z)/rz**2])
   ring.append((p,normal))
  rings.append(ring)
 for a,b in zip(rings,rings[1:]):
  for k in range(n):
   q=(k+1)%n
   for tri in [[a[k],b[k],b[q]],[a[k],b[q],a[q]]]:
    smooth_face(m,[v[0] for v in tri],[v[1] for v in tri])
 for k in range(n):
  q=(k+1)%n
  smooth_face(m,[(x,y+ry,z),rings[0][q][0],rings[0][k][0]],[(0,1,0),rings[0][q][1],rings[0][k][1]])
  smooth_face(m,[(x,y-ry,z),rings[-1][k][0],rings[-1][q][0]],[(0,-1,0),rings[-1][k][1],rings[-1][q][1]])
rng=np.random.default_rng(132)
for k in range(270):
 x=rng.uniform(-22,22);z=rng.uniform(-41,-8)
 if (x/22)**2+((z+24)/18)**2>1 or (abs(x)<10.5 and -34<z<-18) or abs(x)<3.4:continue
 h=rng.uniform(.9,2.8);lean=rng.uniform(-.2,.2)
 tube([(x,0,z),(x+lean,h*.55,z),(x+lean,h*.85,z)],.065,2,7)
 for j in range(5):
  a=j*math.tau/5+rng.uniform(-.2,.2);xx=x+math.cos(a)*h*.22;zz=z+math.sin(a)*h*.22;yy=h*rng.uniform(.68,.91)
  tube([(x+lean,h*.45,z),(xx,yy,zz)],.032,2,5)
  leaf_cluster(xx,yy,zz,h*.24,h*.19,h*.25,7 if j%3 else 6)
# Side precincts rise in terraces, with distinct domes, colonnades and roof ribs.
for x,z,h in [(-13,-20,7),(13,-20,8.5),(-16,-29,9),(16,-29,6.5),(-11,-35,10),(11,-35,11)]:
 for y,w,d in [(0,5.2,5.2),(.24,4.8,4.8),(.48,4.4,4.4)]:
  box(x,y,z,w,.22,d,3,.05)
 box(x,1.85,z,3.9,2.6,3.9,3,.09)
 for side in [-1,1]:
  for k in range(5):
   xx=x-1.5+k*.75
   box(xx,1.8,z+side*1.97,.42,1.65,.065,10,.015)
   tube([(xx,1,z+side*2.03),(xx,2.7,z+side*2.03)],.046,1,6)
   zz=z-1.5+k*.75
   box(x+side*1.97,1.8,zz,.065,1.65,.42,10,.015)
 box(x,3.2,z,4.3,.24,4.3,1,.05)
 radial(x,3.3,z,[(0,2.15),(.2,2.15),(.45,1.9)],0,20)
 # Curved roof profile and raised radial seams.
 profile=[(0,1.95),(.10,2),(.25,1.92),(.44,1.55),(.65,1.05),(.82,.55),(.96,.14),(1,.025)]
 rise=h-3.7
 radial(x,3.65,z,[(u*rise,r) for u,r in profile],0,32)
 for k in range(16):
  t=k*math.tau/16
  tube([(x+(r+.02)*math.cos(t),3.65+u*rise,z+(r+.02)*math.sin(t)) for u,r in profile],.033,1,6)
 radial(x,h,z,[(0,.15),(.2,.21),(.4,.08),(.85,.012)],1,12)
# Palace entrance. The dark recess sits behind a projecting vaulted surround.
box(0,3.05,-22.01,2.0,4.05,.18,10,.04)
arch_front(0,1.05,-21.78,2.45,4.5,1)
arch_front(0,1.05,-21.68,2.8,4.75,0)
for x in [-1.65,1.65]:
 radial(x,1,-21.75,[(0,.29),(.2,.29),(.35,.19),(3.8,.15),(4.0,.30)],0,12)
 for y in [1.4,2,3,4.5]:radial(x,y,-21.75,[(0,.22),(.1,.22)],1,12)
for y in np.linspace(1.3,4.0,6):
 box(0,y,-21.87,.035,.03,.04,1,.003)
# Roof balustrades and window tracery.
for x in np.arange(-7.2,7.3,.38):
 radial(x,8.12,-22.15,[(0,.085),(.12,.09),(.3,.055),(.55,.07)],0,8)
tube([(-7.4,8.68,-22.15),(7.4,8.68,-22.15)],.065,1,8)
for x in np.linspace(-6.1,6.1,13):
 if abs(x)<1.5:continue
 for y in [2.7,3.5,4.3]:
  tube([(x-.31,y,-22.06),(x+.31,y,-22.06)],.025,0,5)
 # Raised carved lozenges in the frieze.
 face(1,[(x-.18,6.4,-22.0),(x,6.6,-22.0),(x+.18,6.4,-22.0),(x,6.2,-22.0)])
# Palace facade side arcades and gilded roof filigree.
for x in np.linspace(-6.5,6.5,19):
 tube([(x,7.8,-21.9),(x,8.25,-21.9),(x+.15,8.42,-21.9)],.045,1,6)
for x in [-7.03,7.03]:
 for z in np.linspace(-29.2,-22.8,9):
  box(x,3.8,z,.07,3.4,.45,10,.02)
  tube([(x*1.002,2.1,z),(x*1.002,5.6,z)],.075,1,7)
# Periodic multiscale material maps, generated locally from seeded noise.
size=512
freq=np.fft.fftfreq(size)*size
fy,fx=np.meshgrid(freq,freq,indexing='ij');radius=np.hypot(fx,fy)
def field(power):
 raw=np.fft.fft2(rng.normal(size=(size,size)))
 filt=np.maximum(radius,1)**(-power);filt[0,0]=0
 v=np.fft.ifft2(raw*filt).real
 return (v-v.mean())/(v.std()+1e-9)
def encoded(a):
 f=io.BytesIO();Image.fromarray(a.astype('uint8')).save(f,format='PNG');return f.getvalue()
maps=[]
for name,power,strength in [('sandstone',1.35,.20),('basalt',1.15,.42),('moss',1.0,.32),('water',1.5,.24),('metal',1.8,.08)]:
 h=field(power)+.24*field(.6)
 broad=field(1.7)
 color=np.clip(228+5*h+6*broad,185,250)
 rgb=np.stack([color,color,color],axis=2)
 dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength
 dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength
 normal=np.stack([-dx,-dy,np.ones_like(dx)],axis=2)
 normal/=np.linalg.norm(normal,axis=2,keepdims=True)
 albedo=encoded(rgb);normal=encoded(np.clip((normal*.5+.5)*255,0,255))
 (out/(name+'-albedo.png')).write_bytes(albedo);(out/(name+'-normal.png')).write_bytes(normal)
 maps.extend([albedo,normal])
blob=bytearray();views=[];acc=[]
def add(data,target=None):
 while len(blob)%4:blob.append(0)
 off=len(blob);blob.extend(data);v={'buffer':0,'byteOffset':off,'byteLength':len(data)}
 if target:v['target']=target
 views.append(v);return len(views)-1
def accessor(a,typ,ct,target):
 arr=np.asarray(a,dtype='<f4' if ct==5126 else '<u4')
 view=add(arr.tobytes(),target);d={'bufferView':view,'componentType':ct,'count':len(arr),'type':typ}
 if typ=='VEC3' and ct==5126:d.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
 acc.append(d);return len(acc)-1
prim=[]
for i,p in enumerate(parts):
 if not p['p']:continue
 prim.append({'attributes':{'POSITION':accessor(p['p'],'VEC3',5126,34962),'NORMAL':accessor(p['n'],'VEC3',5126,34962),'TEXCOORD_0':accessor(p['uv'],'VEC2',5126,34962)},'indices':accessor(p['i'],'SCALAR',5125,34963),'material':i})
views_img=[add(m) for m in maps]
mats=[]
for i,(name,color,metal,rough) in enumerate(materials):
 pb={'baseColorFactor':color,'metallicFactor':metal,'roughnessFactor':rough}
 group={0:4,1:4,2:4,3:0,4:3,5:1,6:2,7:2,8:3,9:3}.get(i)
 mat={'name':name,'pbrMetallicRoughness':pb,'doubleSided':True}
 if group is not None:
  pb['baseColorTexture']={'index':group*2}
  mat['normalTexture']={'index':group*2+1,'scale':.7}
 mats.append(mat)
j={'asset':{'version':'2.0','generator':'Loreverse severed Asgard study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Asgard arrival study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'asgard-severed.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'asgard_severed_v1','file':'assets/preproduction/asgard-severed/asgard-severed.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; franchise rights unresolved','locators':{'near_break':[0,0,16.4],'far_break':[0,0,8.4]},'limitations':['No Thor action animation','No collision validation','Visual approval pending'],'source':'previs/build_asgard_severed.py','candidateEvents':['w4-9'],'compareAsset':'asgard_arrival_v2'}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
