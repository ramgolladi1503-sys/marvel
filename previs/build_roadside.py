"""Original roadside aftermath study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/roadside';out.mkdir(parents=True,exist_ok=True)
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
# Interpretive Afghanistan road environment. No specific road is asserted.
def noise(x,z):
 return math.sin(x*.71+math.cos(z*.63))*math.cos(z*.81+x*.21)+.45*math.sin(x*1.8+z*1.3)+.22*math.cos(x*3.6-z*2.7)
def smooth(m,pts,norms):
 start=len(parts[m]['p']);face(m,pts)
 if len(parts[m]['p'])==start:return
 for i,n in enumerate(norms):
  n=np.array(n,float);parts[m]['n'][start+i]=(n/np.linalg.norm(n)).tolist()
def height(x,z):
 rim=max(0,min(1,(abs(x)-8)/21))
 rim=rim*rim*(3-2*rim)
 return -.13+rim*(5+3*noise(x*.15,z*.15))+.12*noise(x*.7,z*.7)*(rim+.18)
xs=np.linspace(-45,45,121);zs=np.linspace(-54,45,133)
H=np.array([[height(x,z) for x in xs] for z in zs]);dz,dx=np.gradient(H,zs,xs)
def vert(j,k):return (xs[k],H[j,k],zs[j]),(-dx[j,k],1,-dz[j,k])
for j in range(len(zs)-1):
 for k in range(len(xs)-1):
  for ij in [[(j,k),(j+1,k),(j+1,k+1)],[(j,k),(j+1,k+1),(j,k+1)]]:
   v,n=zip(*(vert(y,x) for y,x in ij));smooth(5 if H[j,k]>2 else 7,v,n)
# Winding tarmac and gravel shoulders.
def roadx(z):return 2.4*math.sin(z*.055)
for z in np.arange(-52,44,.7):
 for l,r,m in [(-3.5,-2.9,7),(-2.9,2.9,6),(2.9,3.5,7)]:
  face(m,[(roadx(zz)+x,.035,zz) for x,zz in [(l,z),(l,z+.7),(r,z+.7),(r,z)]])
 if int((z+52)/.7)%5==0:
  face(9,[(roadx(zz)+x,.042,zz) for x,zz in [(-.04,z),(-.04,z+.55),(.04,z+.55),(.04,z)]])
for k in range(650):
 x=rng.uniform(-32,32);z=rng.uniform(-49,40)
 if abs(x-roadx(z))<3.4:continue
 y=height(x,z);r=rng.uniform(.05,.37)
 shard(x,y,z,r,r*rng.uniform(.55,1.3),5 if k%3 else 1)
# Parked utility vehicles. Exterior studies with wheels, glazing and trim.
def vehicle(x,z):
 box(x,.64,z,1.9,.34,4.2,0,.08)
 box(x,1.03,z,1.94,.55,4.10,1,.10)
 box(x,1.42,z-.2,1.85,.34,3.45,1,.07)
 box(x,1.73,z-.27,1.74,.55,2.75,1,.09)
 box(x,2.05,z-.27,1.85,.12,2.86,0,.04)
 box(x,1.74,z+1.11,1.55,.40,.045,2,.018)
 box(x,1.74,z-1.66,1.55,.39,.045,2,.018)
 for side in [-1,1]:
  for zz in [-1.15,-.36,.43]:
   box(x+side*.885,1.75,z+zz,.045,.36,.66,2,.012)
   box(x+side*.92,1.42,z+zz,.045,.045,.23,0,.01)
  for zz in [-1.35,1.32]:
   # Tires are swept circular surfaces around the transverse axle.
   c=x+side*.98;cy=.52;cz=z+zz
   for off,rad,mat in [(-.10,.43,14),(0,.47,14),(.10,.43,14)]:
    tube([(c+off,cy+rad*math.cos(t),cz+rad*math.sin(t)) for t in np.linspace(0,math.tau,33)],.105,mat,8)
   tube([(c-.14,cy,cz),(c+.14,cy,cz)],.23,4,16)
  tube([(x+side*.88,1.63,z+.86),(x+side*1.12,1.68,z+.90)],.032,0,6)
  box(x+side*1.15,1.69,z+.9,.12,.18,.29,0,.035)
 for side in [-1,1]:
  box(x+side*.65,1.12,z+2.08,.37,.20,.07,9,.02)
 box(x,.72,z+2.12,1.99,.16,.18,0,.04)
 for zz in np.arange(-1.45,1.05,.4):tube([(x-.72,2.15,z+zz),(x+.72,2.15,z+zz)],.035,0,6)
vehicle(-.8,5);vehicle(.8,-5.5);vehicle(-.5,-16)
from character_mesh import figure
box(2.95,.22,1.7,.65,.44,.72,7,.07)
figure(face,tube,[2.8,-.30,1.7],np.array([[0,0,-1],[0,1,0],[1,0,0]]),10,12,14,pose='seated')
# A clean cloth bandage, no graphic injury.
box(2.67,.94,1.7,.08,.16,.36,9,.025)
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
j={'asset':{'version':'2.0','generator':'Loreverse original roadside study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Roadside study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'roadside.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'stark_roadside_v1','file':'assets/preproduction/roadside/roadside.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; location and vehicles interpretive','locators':{'roadside':[2.8,1.2,1.7]},'limitations':['No exact road or vehicle identity verified','Non-graphic aftermath interpretation','Visual approval pending'],'source':'previs/build_roadside.py','candidateEvents':['w1-1']}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
