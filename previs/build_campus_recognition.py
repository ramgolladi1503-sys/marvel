"""Original factory observation study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/campus-recognition';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Dark steel',[.17,.19,.19,1],.55,.43),('Timber',[.30,.16,.065,1],.08,.76),
 ('Shadow',[.06,.07,.07,1],.10,.8),('Steel',[.37,.40,.41,1],.7,.31),
 ('Copper',[.62,.28,.09,1],.7,.29),('Brick masonry',[.49,.22,.12,1],.02,.88),
 ('Foliage',[.16,.30,.10,1],.02,.87),('Concrete',[.29,.30,.28,1],.02,.84),
 ('Window glass study',[.12,.22,.28,1],.3,.28),('Practical light',[.9,.75,.49,1],.1,.35)]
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
# Interpretive campus courtyard. No exact campus or likeness is asserted.
box(0,-.23,0,32,.4,32,7,.04)
for x in np.arange(-15.6,16,1.3):
 for z in np.arange(-15.6,16,1.3):
  box(x+.63,-.003,z+.63,1.25,.025,1.25,7,.008)
# Masonry facade with recessed arched window bays.
box(0,5.5,-12,30,11,.42,5)
box(0,.34,-11.64,30,.68,1.0,3)
for y in [3.5,7.25,10.8]:
 box(0,y,-11.67,30,.18,.66,3,.025)
for x in np.arange(-13.2,13.3,2.4):
 for y in [2.05,5.35,9.0]:
  box(x,y,-11.72,1.65,2.55,.16,2,.02)
  box(x,y,-11.59,1.44,2.34,.09,8,.015)
  for xx in [x-.78,x,x+.78]:box(xx,y,-11.48,.055,2.48,.10,1,.008)
  for yy in [y-1.22,y-.42,y+.42,y+1.22]:box(x,yy,-11.48,1.6,.055,.10,1,.008)
  box(x,y-1.32,-11.4,1.9,.15,.46,3,.025)
  pts=[(x+.89*math.cos(t),y+1.18+.36*math.sin(t),-11.42) for t in np.linspace(0,math.pi,25)]
  tube(pts,.075,3,8)
# Covered arcade, stone columns and curved architraves.
for x in np.arange(-14.4,14.5,2.4):
 radial(x,.08,-9.8,[(0,.35),(.14,.35),(.21,.25),(.34,.22),(3.0,.19),(3.1,.28),(3.22,.32)],3,24)
 box(x,3.43,-9.8,.65,.23,.65,3,.025)
for x in np.arange(-13.2,13.3,2.4):
 pts=[(x+1.2*math.cos(t),3.52+.65*math.sin(t),-9.8) for t in np.linspace(0,math.pi,31)]
 tube(pts,.15,3,10)
box(0,4.38,-10.7,30,.25,2.5,3,.035)
box(0,.07,-10.4,30,.14,2.5,3,.025)
# Side wings and recessed doors establish spatial continuity.
for side in [-1,1]:
 x=side*15
 box(x,4.5,-1,.4,9,22,5,.035)
 for z in np.arange(-9,9,2.5):
  box(x-side*.24,3.0,z,.13,3.7,1.4,2,.015)
  box(x-side*.34,3.0,z,.09,3.4,1.15,8,.012)
  for zz in [z-.65,z,z+.65]:box(x-side*.41,3.0,zz,.08,3.65,.055,1,.008)
 for y in [.35,5.1,8.8]:box(x-side*.25,y,-1,.35,.17,22,3,.02)
# Planters, benches and organically branched courtyard trees.
def tree(x,z,seed):
 rand=np.random.default_rng(seed)
 box(x,.22,z,2.1,.42,2.1,3,.04)
 box(x,.43,z,1.83,.04,1.83,7,.01)
 tube([(x,.43,z),(x+.08,1.6,z),(x-.06,2.65,z+.04)],.13,1,12)
 for k in range(11):
  t=k*math.tau/11
  tip=np.array([x+math.cos(t)*(.6+rand.random()*.7),2.6+rand.random()*1.4,z+math.sin(t)*(.6+rand.random()*.7)])
  base=np.array([x,1.7+rand.random()*.6,z])
  tube([base,(base+tip)/2+[0,.25,0],tip],.045,1,7)
  for j in range(100):
   v=rand.normal(size=3);v=v/(np.linalg.norm(v)+1e-9)*rand.random()**.33
   c=tip+v*np.array([.58,.45,.58])
   a=rand.normal(size=3);a=a/(np.linalg.norm(a)+1e-9)*.095
   b=np.cross(a,[0,1,0]);b=b/(np.linalg.norm(b)+1e-9)*.037
   face(6,[c-a,c+b,c+a,c-b])
for x,z,seed in [(-4.9,-3.5,5),(7,-4,9)]:tree(x,z,seed)
for x,z in [(-6,-4),(6,5)]:
 for dx in [-.8,.8]:box(x+dx,.25,z,.14,.5,.6,0,.02)
 for dz in [-.24,-.08,.08,.24]:box(x,.51,z+dz,2.0,.09,.13,1,.015)
# Two original non-likeness figures, placed on a clear sightline.
from character_mesh_sculpt import figure
def yaw(dx,dz):
 t=math.atan2(dx,dz);return np.array([[math.cos(t),0,math.sin(t)],[0,1,0],[-math.sin(t),0,math.cos(t)]])
figure(face,tube,[-1.3,0,1.0],yaw(3.4,-2.3),10,13,14,hair_style='shoulder_length')
figure(face,tube,[2.1,0,-1.3],yaw(-3.4,2.3),11,12,14)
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
# Seamed brick and mortar texture, mapped in facade study units.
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
yy,xx=np.mgrid[0:size,0:size]
row=yy//32
u=(xx+(row%2)*32)%64;v=yy%32
mortar=(u<3)|(v<3)
grain=field(.7)
color=np.where(mortar,155,225+grain*5)
albedo=encoded(np.stack([color,color,color],axis=2))
height=np.where(mortar,0.,1.)+grain*.025
dx=(np.roll(height,-1,1)-np.roll(height,1,1))*.55
dy=(np.roll(height,-1,0)-np.roll(height,1,0))*.55
normal=np.stack([-dx,-dy,np.ones_like(dx)],axis=2)
normal/=np.linalg.norm(normal,axis=2,keepdims=True)
normal=encoded(np.clip((normal*.5+.5)*255,0,255))
(out/'brick-albedo.png').write_bytes(albedo);(out/'brick-normal.png').write_bytes(normal)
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
 group={0:4,1:0,3:4,4:4,5:5,6:2,7:1}.get(i)
 mat={'name':name,'pbrMetallicRoughness':pb,'doubleSided':True}
 if i==9:mat['emissiveFactor']=[1,.45,.12]
 if group is not None:
  pb['baseColorTexture']={'index':group*2}
  mat['normalTexture']={'index':group*2+1,'scale':.7}
 mats.append(mat)
j={'asset':{'version':'2.0','generator':'Loreverse original campus study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Campus study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'campus-recognition.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'campus_recognition_v1','file':'assets/preproduction/campus-recognition/campus-recognition.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; underlying franchise rights unresolved','locators':{'recognition':[-1.3,1.6,1.0]},'limitations':['Campus and figures interpretive','Recognition performance is static','Venue and likeness unverified'],'source':'previs/build_campus_recognition.py','candidateEvents':['w2-s3']}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
