"""Original Stark cave armour study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/cave-armor';out.mkdir(parents=True,exist_ok=True)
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
# Excavated cavern, with continuous irregular rock walls and a flattened work floor.
def noise(x,y,z):
 return (math.sin(x*1.7+y*.8+z*.6)*math.cos(z*1.3-y*.9)
       +.42*math.sin(x*3.8-z*2.1+y*2.9)+.19*math.cos(x*7.3+y*5.6-z*4.2))
rings=[]
for z in np.linspace(-13,13,81):
 ring=[]
 for k in range(65):
  t=k*math.tau/64
  x=5.5*math.cos(t);y=1.4+4.1*math.sin(t)
  n=noise(x,y,z)*.26 + .32*math.sin(z*.72+t*3)
  ring.append((x*(1+n*.10),y+n*(.7+abs(math.sin(t))*.5),z+n*.14))
 rings.append(ring)
for j,(a,b) in enumerate(zip(rings,rings[1:])):
 for k in range(64):
  m=5
  face(m,[a[k],a[k+1],b[k+1]]);face(m,[a[k],b[k+1],b[k]])
# Close the rear of the cavern with a rough, recessed rock face.
rear=rings[0];center=np.array([0,1.4,-13.4])
for k in range(64):
 a=np.array(rear[k]);b=np.array(rear[k+1])
 aa=a*.48+center*.52;bb=b*.48+center*.52
 aa[2]-=.3*math.sin(k*1.7);bb[2]-=.3*math.sin((k+1)*1.7)
 face(5,[a,b,bb]);face(5,[a,bb,aa]);face(5,[aa,bb,center])
box(0,-.25,0,10,.5,26,6,.09)
for k in range(230):
 x=rng.uniform(-5.1,5.1);z=rng.uniform(-12.5,12.5)
 if abs(x)<3.8 and -7<z<4:continue
 r=rng.uniform(.05,.26)
 shard(x,0,z,r,r*rng.uniform(.4,1.5),5 if k%3 else 1)
# Rough timber supports and planked work surfaces.
for z in [-9,-3,4,10]:
 for x in [-4.5,4.5]:
  box(x,1.8,z,.24,3.6,.25,1,.04)
  tube([(x,2.7,z),(x*.7,4.1,z)],.11,1,8)
 tube([(-4.5,3.65,z),(0,4.8,z),(4.5,3.65,z)],.14,1,8)
# Medical workbench with bolted frame, worn planks, instrument tray.
for x in [-1.6,1.6]:
 for z in [-5.8,-3.9]:box(x,.49,z,.17,.98,.17,1,.025)
box(0,.98,-4.85,3.8,.16,2.4,1,.04)
for x in np.arange(-1.7,1.8,.31):
 box(x,1.075,-4.85,.29,.05,2.26,1,.014)
box(0,.25,-4.85,3.4,.12,2.0,4,.02)
box(1.18,1.18,-4.8,.7,.16,1.45,4,.035)
for z in np.arange(-5.4,-4.2,.22):
 tube([(.96,1.29,z),(1.4,1.29,z+.10)],.028,0,6)
# Early electromagnet: laminated core, copper windings, terminals and bolts.
box(-.35,1.19,-4.8,1.28,.16,1.20,4,.04)
radial(-.35,1.27,-4.8,[(0,.53),(.12,.53),(.17,.45),(.40,.45),(.45,.53),(.55,.53)],0,32)
for y in np.linspace(1.45,1.65,13):
 tube([(-.35+.455*math.cos(t),y,-4.8+.455*math.sin(t)) for t in np.linspace(0,math.tau,41)],.026,4,7)
radial(-.35,1.82,-4.8,[(0,.45),(.05,.45),(.08,.24),(.12,.24)],4,24)
for k in range(6):
 t=k*math.tau/6
 radial(-.35+.47*math.cos(t),1.82,-4.8+.47*math.sin(t),[(0,.055),(.055,.055)],0,6)
for x in [-.8,.12]:
 tube([(x,1.47,-4.4),(x,1.18,-4.0),(x+.4,1.12,-3.5)],.028,4,7)
# Cot and fabric bedding, tied to the cave supports.
for x in [-3.5,-2.1]:
 for z in [-1.8,1.4]:tube([(x,0,z),(x,.55,z)],.055,0,7)
box(-2.8,.55,-.2,1.65,.18,3.5,0,.04)
box(-2.8,.70,-.2,1.51,.20,3.3,9,.05)
box(-2.8,.85,-1.4,1.3,.19,.65,6,.045)
# Early armour assembly, made from individually shaped metal plates.
def plate_loft(x,y,z,rings,m,n=16):
 rows=[]
 for h,rx,rz,off in rings:
  rows.append([(x+rx*math.cos(k*math.tau/n),y+h,z+off+rz*math.sin(k*math.tau/n)) for k in range(n)])
 for a,b in zip(rows,rows[1:]):
  for k in range(n):q=(k+1)%n;face(m,[a[k],a[q],b[q],b[k]])
 face(m,rows[-1]);return rows
from character_mesh import figure
figure(face,tube,[-.65,0,-6.8],np.array([[0,0,-1],[0,1,0],[1,0,0]]),10,12,14,pose="reaching")
x=-2.9;z=-7.0
box(x,.09,z,1.45,.18,1.15,0,.05)
tube([(x,.15,z-.3),(x,1.4,z-.3)],.075,0)
plate_loft(x,.82,z,[(0,.32,.19,0),(.17,.34,.21,0),(.40,.42,.24,0),(.58,.46,.23,0),(.67,.25,.16,0)],3)
# Overlapping segmented chest plates and riveted seams.
for k in range(5):
 y=.98+k*.095
 box(x,y,z+.21,.50+.025*k,.067,.045,4 if k==4 else 3,.012)
 for side in [-1,1]:
  radial(x+side*(.22+.015*k),y,z+.24,[(0,.027),(.018,.027)],0,8)
plate_loft(x,1.5,z,[(0,.15,.14,0),(.08,.22,.20,0),(.23,.23,.21,0),(.33,.18,.17,0),(.37,.08,.08,0)],3,20)
box(x,1.71,z+.194,.32,.07,.045,0,.015)
for side in [-1,1]:
 xx=x+side*.49
 plate_loft(xx,1.16,z,[(0,.14,.15,0),(.11,.23,.23,0),(.25,.21,.22,0),(.33,.13,.15,0)],3)
 tube([(xx,1.24,z),(xx+side*.09,.91,z),(xx+side*.12,.66,z+.04)],.105,0,12)
 plate_loft(xx+side*.10,.66,z+.04,[(0,.14,.16,0),(.16,.17,.18,0),(.33,.13,.14,0)],3,12)
 xx=x+side*.19
 tube([(xx,.90,z),(xx+side*.05,.52,z),(xx+side*.07,.23,z)],.135,0,12)
 plate_loft(xx+side*.06,.28,z,[(0,.15,.17,0),(.17,.17,.18,0),(.35,.14,.15,0)],3,12)
 box(xx+side*.07,.22,z+.09,.27,.23,.48,3,.05)
# Practical lanterns and warm furnace, with visible emissive interiors.
for x,z in [(-3.9,-7),(3.9,-3),(3.9,5)]:
 tube([(x,3.6,z),(x,2.5,z)],.035,0,6)
 radial(x,2.0,z,[(0,.23),(.08,.25),(.12,.18),(.43,.18),(.50,.26),(.58,.08)],9,16)
 for k in range(6):
  t=k*math.tau/6
  tube([(x+.21*math.cos(t),2.05,z+.21*math.sin(t)),(x+.21*math.cos(t),2.48,z+.21*math.sin(t))],.018,0,5)
box(3.3,.65,-8,1.6,1.3,1.4,5,.08)
box(3.3,.8,-7.28,1.12,.55,.06,9,.03)
for x in np.arange(2.85,3.8,.18):box(x,.8,-7.22,.05,.6,.08,0,.01)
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
j={'asset':{'version':'2.0','generator':'Loreverse original cave armour study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Cave armour study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'cave-armor.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'stark_cave_armor_v1','file':'assets/preproduction/cave-armor/cave-armor.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; franchise rights unresolved','locators':{'armor':[-2.9,1.4,-7]},'limitations':['Static original non-likeness figure','Assembly action and fidelity unreviewed','No collision validation'],'source':'previs/build_cave_armor.py','candidateEvents':['w1-4']}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
