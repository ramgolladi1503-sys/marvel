"""Original factory observation study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/factory-observation';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Dark steel',[.17,.19,.19,1],.55,.43),('Timber',[.30,.16,.065,1],.08,.76),
 ('Shadow',[.06,.07,.07,1],.10,.8),('Steel',[.37,.40,.41,1],.7,.31),
 ('Copper',[.62,.28,.09,1],.7,.29),('Painted concrete',[.36,.38,.36,1],.02,.88),
 ('Canvas',[.30,.26,.16,1],.02,.87),('Concrete',[.29,.30,.28,1],.02,.84),
 ('Water',[.15,.21,.22,1],.3,.3),('Practical light',[.9,.75,.49,1],.1,.35)]
materials.extend([
 ('Warm skin',[.54,.31,.19,1],.02,.65),('Deep skin',[.30,.15,.085,1],.02,.65),
 ('Dark workwear',[.10,.15,.17,1],.02,.82),('Khaki workwear',[.43,.36,.22,1],.02,.82),
 ('Hair and leather',[.055,.043,.033,1],.03,.76),
 ('Eye whites',[.70,.64,.53,1],.01,.35),('Lips',[.27,.11,.08,1],.01,.7)])
materials.extend([('Notice paper',[.73,.70,.61,1],0,.9),('Bottle glass study',[.15,.30,.28,1],.35,.24),('Safety paint',[.63,.40,.08,1],.06,.75)])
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
# Interpretive factory interior. The exact venue and count are unverified.
box(0,-.22,0,20,.4,28,7,.05)
for x in np.arange(-9.8,10,2.0):
 for z in np.arange(-13.8,14,2.0):
  box(x+.97,-.003,z+.97,1.94,.025,1.94,7,.012)
# High industrial shell with clerestory openings.
for x in [-9.9,9.9]:
 box(x,1.65,0,.22,3.3,28,5,.03)
 box(x,7.0,0,.22,1.2,28,5,.03)
 for z in np.arange(-13.5,14,2.7):
  box(x,4.9,z,.27,3.2,.18,0,.02)
  for yy in [4.1,5.7]:
   for zz in [z+.65,z+1.95]:box(x,yy,zz,.065,1.45,1.19,8,.01)
  for y in [3.35,4.9,6.35]:box(x,y,z+1.3,.18,.07,2.6,1,.01)
box(0,3.7,-13.9,20,7.4,.22,5)
box(0,3.7,13.9,20,7.4,.22,5)
# Roof bays, exposed triangular steel trusses and suspended luminaires.
box(0,7.65,0,20,.22,28,0)
for z in np.arange(-12,13,4):
 tube([(-9.7,6.85,z),(9.7,6.85,z)],.10,0,10)
 tube([(-9.7,7.48,z),(0,7.6,z),(9.7,7.48,z)],.09,0,10)
 for x in np.arange(-9.6,9.5,2.4):
  tube([(x,6.85,z),(x+1.2,7.48,z),(x+2.4,6.85,z)],.055,1,8)
 for x in [-6,0,6]:
  tube([(x,6.85,z),(x,6.05,z)],.025,0,6)
  box(x,6.0,z,1.7,.16,.5,0,.035)
  box(x,5.90,z,1.52,.035,.39,9,.01)
for x in [-9.65,9.65]:
 for z in np.arange(-12,13,4):
  box(x,3.7,z,.22,7.4,.30,0,.025)
  box(x,.18,z,.55,.32,.65,1,.04)
# Longitudinal bracing and repeated mullions connect the roof bays.
for x in [-9.5,9.5]:
 for z in np.arange(-12,12,4):
  tube([(x,3.1,z),(x,6.7,z+4)],.065,1,8)
for x in [-6,0,6]:
 tube([(x,6.92,-13.5),(x,6.92,13.5)],.07,0,8)
# Exterior structures visible through the glazed clerestory bays.
for side in [-1,1]:
 box(side*15.8,2.8,0,.3,5.6,28,5,.03)
 for z in np.arange(-12,13,3):
  box(side*15.57,3.7,z,.12,1.25,1.8,0,.015)
  for zz in [z-.55,z,z+.55]:box(side*15.48,3.7,zz,.08,1.2,.05,1,.005)
# Nonfunctional static set dressing: a work bench, shelving and closed cartons.
box(-5,1.0,-7.5,5,.18,1.6,1,.04)
for x in [-7.2,-2.8]:
 for z in [-8.15,-6.85]:box(x,.47,z,.15,.94,.15,0,.02)
for x in [-8,-5,-2,1,4,7]:
 box(x,2.5,-13.48,2.6,4.8,.28,0,.025)
 for y in [.35,1.5,2.65,3.8]:
  box(x,y,-12.95,2.6,.10,1.15,1,.02)
  for dx in [-.8,0,.8]:
   box(x+dx,y+.37,-12.93,.68,.65,.86,6,.025)
# Closed, non-operating display cabinets and empty containers in a distinct bay.
# This is set dressing only and does not depict a production procedure.
for z in [-7.8,-4.0,-.2]:
 box(5.1,.62,z,2.15,1.2,3.55,0,.06)
 box(5.1,1.26,z,2.27,.13,3.65,3,.04)
 for zz in [z-1.45,z+1.45]:
  box(5.1,1.42,zz,2.16,.18,.12,1,.015)
 for x in [4.1,6.1]:
  box(x,1.45,z,.09,.22,3.0,3,.012)
 for zz in np.arange(z-1.1,z+1.15,.42):
  for x in [4.65,5.1,5.55]:
   radial(x,1.33,zz,[(0,.105),(.02,.13),(.05,.14),(.27,.14),(.32,.135),(.37,.11),(.40,.078),(.46,.06),(.50,.06),(.51,.07),(.53,.07)],18,32)
 for zz in [z-.95,z+.95]:
  box(3.99,.70,zz,.08,.7,1.25,3,.02)
# Painted aisle borders are flush to the floor.
for x in [2.9,7.3]:
 box(x,.014,-4,.055,.008,12,19,.002)
# A neutral wall notice board. No day count or writing is invented.
box(-4,2.1,-13.65,3.1,1.8,.12,0,.025)
box(-4,2.1,-13.55,2.88,1.58,.06,6,.015)
for x in [-4.85,-4,-3.15]:
 box(x,2.1,-13.49,.69,1.15,.025,17,.008)
# A freestanding notice board near the subject anchors the shot.
for x in [-1.6,-.1]:
 box(x,.07,-1.8,.55,.12,.6,0,.025)
 box(x,1.15,-1.8,.075,2.2,.075,0,.012)
box(-.85,1.8,-1.8,2.05,1.15,.12,0,.025)
box(-.85,1.8,-1.72,1.88,.98,.045,6,.012)
box(-.85,1.8,-1.685,1.62,.78,.018,3,.006)
# Blank bound calendar leaves. No number or date is invented.
for x in [-1.34,-.85,-.36]:
 box(x,1.84,-1.65,.43,.67,.035,17,.008)
 for j in range(4):
  box(x,1.53+j*.007,-1.625,.42,.005,.012,17,.001)
 for dx in [-.13,.13]:
  tube([(x+dx,2.12+.035*math.sin(t),-1.62+.028*math.cos(t)) for t in np.linspace(0,math.tau,25)],.006,1,6)

from character_mesh_sculpt import figure
figure(face,tube,[-.9,0,-.65],np.diag([-1,1,-1]),10,12,14)
# Weld only figure surface normals across coincident vertices for smoother anatomy.
for mi in range(10,17):
 part=parts[mi];sums={}
 for p,n in zip(part['p'],part['n']):
  key=tuple(round(v,5) for v in p)
  sums[key]=sums.get(key,np.zeros(3))+np.array(n)
 for j,p in enumerate(part['p']):
  n=sums[tuple(round(v,5) for v in p)];length=np.linalg.norm(n)
  if length>1e-8:part['n'][j]=(n/length).tolist()
# Smooth the small curved container surfaces only.
part=parts[18];sums={}
for p,n in zip(part['p'],part['n']):
 key=tuple(round(v,5) for v in p);sums[key]=sums.get(key,np.zeros(3))+np.array(n)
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
j={'asset':{'version':'2.0','generator':'Loreverse original factory study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Awards hall study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'factory-observation.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'bruce_factory_v1','file':'assets/preproduction/factory-observation/factory-observation.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; underlying franchise rights unresolved','locators':{'notice':[-.85,1.8,-1.68]},'limitations':['Apartment and figure interpretive; breathing displacement is interpretive','No speech animation','Visual approval pending'],'source':'previs/build_factory_observation.py','candidateEvents':['w2-s1']}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
