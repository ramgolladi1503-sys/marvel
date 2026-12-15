"""Original factory observation study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/bar-observation';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Dark steel',[.17,.19,.19,1],.55,.43),('Timber',[.30,.16,.065,1],.08,.76),
 ('Shadow',[.06,.07,.07,1],.10,.8),('Steel',[.37,.40,.41,1],.7,.31),
 ('Copper',[.62,.28,.09,1],.7,.29),('Warm wall finish',[.30,.19,.11,1],.02,.88),
 ('Foliage',[.16,.30,.10,1],.02,.87),('Concrete',[.29,.30,.28,1],.02,.84),
 ('Bottle glass',[.12,.22,.16,1],.3,.28),('Practical light',[.9,.75,.49,1],.1,.35)]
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
# Interpretive bar interior. No specific venue or character likeness asserted.
box(0,-.18,0,10,.32,13,1,.03)
for x in np.arange(-4.8,5,.4):
 box(x+.19,-.008,0,.38,.045,12.8,1,.008)
for x in [-4.92,4.92]:
 box(x,1.85,0,.18,3.7,13,5,.02)
box(0,1.85,-6.4,10,3.7,.2,5,.02)
box(0,1.85,6.4,10,3.7,.2,5,.02)
box(0,3.75,0,10,.18,13,0,.02)
for x in [-4.78,4.78]:
 box(x,.18,0,.12,.35,12.8,0,.02)
 for z in np.arange(-6,6,1.2):
  box(x,1.2,z,.12,2.1,.10,1,.012)
 box(x,2.25,0,.17,.15,12.8,1,.02)
# Panelled back bar with inset shelving and warm practical lighting.
box(0,1.65,-6.15,9.3,3.2,.28,1,.03)
for x in [-3.6,-1.2,1.2,3.6]:
 box(x,1.75,-5.96,2.1,2.55,.13,2,.015)
 for y in [.60,1.38,2.16,2.95]:
  box(x,y,-5.65,2.18,.10,.70,1,.025)
  box(x,y+.055,-5.86,1.95,.025,.09,9,.007)
 for y in [.66,1.44,2.22]:
  for k in range(6):
   xx=x-.82+k*.32
   h=.31+.06*(k%3)
   radial(xx,y,-5.56,[(0,.085),(.025,.10),(h*.68,.10),(h*.82,.055),(h,.045),(h+.035,.05)],8 if k%2 else 4,24)
# Counter, brass foot rail, paneled front and stools.
box(0,.52,-2.8,7.9,1.04,1.05,1,.045)
box(0,1.09,-2.8,8.15,.16,1.26,0,.045)
for x in np.arange(-3.6,3.7,.8):
 box(x,.54,-2.245,.70,.76,.055,5,.015)
 box(x,.55,-2.20,.61,.65,.035,1,.012)
tube([(-3.9,.23,-1.96),(3.9,.23,-1.96)],.04,4,12)
for x in [-3.4,-1.7,0,1.7,3.4]:
 tube([(x,.23,-1.96),(x,.23,-2.28)],.035,4,8)
 radial(x,0,-1.25,[(0,.29),(.06,.29),(.09,.12),(.70,.065),(.74,.26)],0,28)
 radial(x,.74,-1.25,[(0,.27),(.10,.27),(.13,.24)],6,28)
# Booths and small tables along the side wall.
for z in [1.0,4.0]:
 box(-4.0,.47,z,1.1,.18,2.0,6,.04)
 box(-4.48,.88,z,.18,.85,2.0,6,.04)
 box(-2.8,.75,z,1.25,.12,1.65,1,.035)
 radial(-2.8,0,z,[(0,.36),(.07,.36),(.11,.11),(.70,.11)],0,20)
# Pendant shades and suspended fixtures.
for z in [-4,0,4]:
 for x in [-2.2,2.2]:
  tube([(x,3.65,z),(x,2.95,z)],.022,0,8)
  radial(x,2.64,z,[(0,.32),(.07,.34),(.24,.16),(.31,.08)],4,28)
  radial(x,2.63,z,[(0,.27),(.015,.27)],9,28)
from character_mesh_sculpt import figure
def yaw(dx,dz):
 t=math.atan2(dx,dz);return np.array([[math.cos(t),0,math.sin(t)],[0,1,0],[-math.sin(t),0,math.cos(t)]])
figure(face,tube,[.2,0,1.0],yaw(2.35,-1.1),10,12,14)
figure(face,tube,[2.55,0,-.1],yaw(-2.35,1.1),11,13,14,hair_style='short')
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
# Longitudinal grain for the walnut counter, flooring and paneling.
yy,xx=np.mgrid[0:size,0:size]
u=xx*math.tau/size;v=yy*math.tau/size
warp=.7*np.sin(v*2)+.25*np.sin(v*5+u*2)
grain=np.sin(u*42+warp*4)+.35*np.sin(u*103+warp*7)+.18*field(.8)
col=np.clip(230+grain*17,185,253)
albedo=encoded(np.stack([col,col,col],axis=2))
dx=(np.roll(grain,-1,1)-np.roll(grain,1,1))*.035
dy=(np.roll(grain,-1,0)-np.roll(grain,1,0))*.035
normal=np.stack([-dx,-dy,np.ones_like(dx)],axis=2)
normal/=np.linalg.norm(normal,axis=2,keepdims=True)
normal=encoded(np.clip((normal*.5+.5)*255,0,255))
(out/'walnut-albedo.png').write_bytes(albedo);(out/'walnut-normal.png').write_bytes(normal)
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
 group={0:4,1:5,3:4,4:4,5:1,6:2,7:1}.get(i)
 mat={'name':name,'pbrMetallicRoughness':pb,'doubleSided':True}
 if i==9:mat['emissiveFactor']=[1,.45,.12]
 if group is not None:
  pb['baseColorTexture']={'index':group*2}
  mat['normalTexture']={'index':group*2+1,'scale':.7}
 mats.append(mat)
j={'asset':{'version':'2.0','generator':'Loreverse original bar study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Bar study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'bar-observation.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'bar_observation_v1','file':'assets/preproduction/bar-observation/bar-observation.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; underlying franchise rights unresolved','locators':{'conversation':[1.0,1.5,-.2]},'limitations':['Bar and figures interpretive','Performance is static','Venue and likeness unverified'],'source':'previs/build_bar_observation.py','candidateEvents':['w2-s7']}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
