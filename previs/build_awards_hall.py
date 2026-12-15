"""Original press room study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/awards-hall';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Dark steel',[.17,.19,.19,1],.75,.34),('Timber',[.30,.16,.065,1],.08,.76),
 ('Shadow',[.06,.07,.07,1],.10,.8),('Steel',[.37,.40,.41,1],.7,.31),
 ('Copper',[.62,.28,.09,1],.7,.29),('Cave rock',[.25,.24,.21,1],.03,.88),
 ('Canvas',[.30,.26,.16,1],.02,.87),('Earth',[.19,.16,.12,1],.02,.9),
 ('Water',[.15,.21,.22,1],.3,.3),('Lantern and forge light',[.9,.43,.12,1],.1,.35)]
materials.extend([
 ('Warm skin',[.54,.31,.19,1],.02,.65),('Deep skin',[.30,.15,.085,1],.02,.65),
 ('Dark workwear',[.10,.15,.17,1],.02,.82),('Khaki workwear',[.43,.36,.22,1],.02,.82),
 ('Hair and leather',[.055,.043,.033,1],.03,.76),
 ('Eye whites',[.70,.64,.53,1],.01,.35),('Lips',[.27,.11,.08,1],.01,.7)])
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
def radial(x,y,z,rings,m,n=16):
 out=[]
 for h,r in rings:
  out.append([(x+r*math.cos(k*math.tau/n),y+h,z+r*math.sin(k*math.tau/n)) for k in range(n)])
 for a,b in zip(out,out[1:]):
  for k in range(n):
   q=(k+1)%n;face(m,[a[k],a[q],b[q],b[k]])
 face(m,out[-1])
def radial(x,y,z,rings,m,n=16):
 out=[]
 for h,r in rings:
  out.append([(x+r*math.cos(k*math.tau/n),y+h,z+r*math.sin(k*math.tau/n)) for k in range(n)])
 for a,b in zip(out,out[1:]):
  for k in range(n):
   q=(k+1)%n;face(m,[a[k],a[q],b[q],b[k]])
 face(m,out[-1])
# Interpretive casino awards hall. Venue identity remains unverified.
box(0,-.25,0,18,.4,23,6,.06)
box(0,3.5,-11.3,18,7,.3,1,.05)
box(0,7.05,0,18,.2,23,1,.04)
for x in [-8.9,8.9]:
 box(x,3.5,0,.25,7,23,1)
 for z in np.arange(-10.5,11,2.5):
  box(x*.98,3.2,z,.34,6.4,.5,4)
  box(x*.965,3.3,z+.9,.14,4.8,1.3,12)
# Repeated carpet medallions and thin brass inlay.
for x in np.arange(-7.5,8,1.5):
 for z in np.arange(-9,11,1.5):
  pts=[(x+.52*math.cos(t),.001,z+.52*math.sin(t)) for t in np.linspace(0,math.tau,9)]
  # Flush woven pattern, with no raised piping.
  for a,b in zip(pts,pts[1:]):
   a=np.array(a);b=np.array(b);v=b-a;perp=np.array([-v[2],0,v[0]]);perp*=.012/(np.linalg.norm(perp)+1e-9)
   face(6,[a-perp,b-perp,b+perp,a+perp])
# Curved ribs and tiered pendant lighting.
for z in [-8,-3,2,7]:
 pts=[(8.7*math.cos(t),5.5+1.4*math.sin(t),z) for t in np.linspace(0,math.pi,41)]
 tube(pts,.09,4,9)
 for x in [-5,0,5]:
  tube([(x,6.7,z),(x,5.15,z)],.028,0,7)
  radial(x,4.8,z,[(0,.46),(.12,.52),(.34,.30),(.4,.13)],9,24)
  for y,r in [(4.8,.46),(4.98,.43)]:
   tube([(x+r*math.cos(t),y,z+r*math.sin(t)) for t in np.linspace(0,math.tau,33)],.022,4,6)
# Wall-mounted fluted pilasters and inset illuminated glass sconces.
for side in [-1,1]:
 x=side*8.67
 for z in np.arange(-9.6,10,2.5):
  box(x,3.35,z,.22,5.8,.34,4,.035)
  for dz in [-.11,0,.11]:
   tube([(x-side*.13,.6,z+dz),(x-side*.13,6.1,z+dz)],.016,1,6)
  box(x-side*.14,3.45,z+1.15,.18,1.0,.25,9,.035)
  box(x-side*.23,2.96,z+1.15,.22,.10,.38,4,.02)
# Layered proscenium and inset decorative fan behind the podium.
for side in [-1,1]:
 for k in range(3):
  x=side*(5.1+k*.18)
  box(x,3.15,-10.65,.11,5.9,.25,4,.025)
for k in range(3):
 pts=[((5.1+k*.18)*math.cos(t),4.6+(1.65+k*.16)*math.sin(t),-10.59) for t in np.linspace(0,math.pi,65)]
 tube(pts,.045,4,8)
# Ribbed backdrop and stepped awards platform.
for x in np.arange(-8.4,8.5,.32):
 box(x,3.25,-11.05,.19,6.4,.17,4 if int((x+9)*3)%4==0 else 1,.035)
for y,w,d in [(.10,12,5),(.28,11.2,4.5),(.46,10.4,4)]:
 box(0,y,-8,w,.18,d,1,.04)
box(0,.66,-8.1,1.3,.23,.85,0)
box(0,1.15,-8.1,1.0,.84,.65,1,.06)
box(0,1.59,-8.1,1.3,.12,.8,4)
# Award sculpture on plinth, layered curved metal ribbons.
radial(.35,1.65,-8.1,[(0,.16),(.08,.16),(.11,.10)],0,24)
for off in [-.04,.04]:
 pts=[(.35+.12*math.sin(t),1.77+.32*t/math.pi,-8.1+off+.04*math.cos(t)) for t in np.linspace(0,math.pi,25)]
 tube(pts,.025,4,8)
from character_mesh_sculpt import figure
figure(face,tube,[-.65,.55,-8.15],np.eye(3),11,12,14)
# Round tables, upholstered chairs and guests in the foreground.
for x,z in [(-4,-1),(4,-1),(-4,4),(4,4),(-4,9),(4,9)]:
 radial(x,0,z,[(0,.42),(.07,.42),(.10,.12),(.72,.12),(.76,1.02),(.85,1.02)],1,32)
 tube([(x+1.02*math.cos(t),.83,z+1.02*math.sin(t)) for t in np.linspace(0,math.tau,49)],.025,4,6)
 for t in [0,math.pi/2,math.pi,math.pi*1.5]:
  xx=x+1.45*math.sin(t);zz=z+1.45*math.cos(t)
  box(xx,.48,zz,.64,.13,.65,12,.04)
  box(xx,.85,zz+.27,.64,.66,.12,12,.04)
  for dx in [-.22,.22]:tube([(xx+dx,.02,zz),(xx+dx,.43,zz)],.032,0,6)
turn=np.array([[-1,0,0],[0,1,0],[0,0,-1]])
for x,z in [(-4,.45),(4,.45),(-4,5.45),(4,5.45)]:
 figure(face,tube,[x,-.31,z],turn,10,12,14,pose='seated')
# Weld only figure surface normals across coincident vertices for smoother anatomy.
for mi in range(10,17):
 part=parts[mi];sums={}
 for p,n in zip(part['p'],part['n']):
  key=tuple(round(v,5) for v in p)
  sums[key]=sums.get(key,np.zeros(3))+np.array(n)
 for j,p in enumerate(part['p']):
  n=sums[tuple(round(v,5) for v in p)];length=np.linalg.norm(n)
  if length>1e-8:part['n'][j]=(n/length).tolist()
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
 group={0:4,1:0,3:4,4:4,5:1,6:2,7:1}.get(i)
 mat={'name':name,'pbrMetallicRoughness':pb,'doubleSided':True}
 if i==9:mat['emissiveFactor']=[1,.45,.12]
 if group is not None:
  pb['baseColorTexture']={'index':group*2}
  mat['normalTexture']={'index':group*2+1,'scale':.7}
 mats.append(mat)
j={'asset':{'version':'2.0','generator':'Loreverse original awards hall study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Awards hall study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'awards-hall.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'stark_awards_hall_v1','file':'assets/preproduction/awards-hall/awards-hall.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; underlying franchise rights unresolved','locators':{'award':[.35,1.95,-8.1]},'limitations':['Casino venue and figure interpretive','No speech animation','Visual approval pending'],'source':'previs/build_awards_hall.py','candidateEvents':['w1-s1']}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
