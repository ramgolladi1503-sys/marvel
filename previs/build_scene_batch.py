"""Original factory observation study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]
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
parts=[]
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

from character_mesh_sculpt import figure
def yaw(dx,dz):
 t=math.atan2(dx,dz);return np.array([[math.cos(t),0,math.sin(t)],[0,1,0],[-math.sin(t),0,math.cos(t)]])
def shell(w,d,h):
 box(0,-.16,0,w,.3,d,1,.035)
 box(0,h+.08,0,w,.16,d,0,.025)
 for x in [-w/2,w/2]:box(x,h/2,0,.18,h,d,5,.02)
 for z in [-d/2,d/2]:box(0,h/2,z,w,h,.18,5,.02)
def kitchen():
 shell(8,9,3.2)
 # Cabinetry, inset panels and brushed counter.
 for x in np.arange(-3.3,3.4,.75):
  box(x,.48,-3.6,.72,.94,1.1,1,.02)
  box(x,.53,-3.02,.64,.76,.06,5,.012)
  tube([(x-.14,.77,-2.97),(x+.14,.77,-2.97)],.018,4,7)
  box(x,2.57,-3.87,.72,1.10,.65,1,.02)
  box(x,2.57,-3.51,.63,1.0,.06,5,.012)
 box(0,.99,-3.55,7.5,.13,1.22,3,.025)
 box(0,.48,-.7,3.7,.96,1.8,1,.04)
 box(0,1.01,-.7,3.95,.16,2.0,3,.035)
 for x in [-1.4,1.4]:box(x,.48,.23,.08,.92,.08,4,.01)
 # Architectural exhibition model on a recessed plinth.
 box(-.2,1.14,-.7,2.05,.10,1.42,0,.025)
 box(-.2,1.20,-.7,1.95,.04,1.32,5,.01)
 for x,z in [(-.85,-1.0),(-.2,-1.02),(.42,-1.0),(-.8,-.45),(.4,-.45)]:
  radial(x,1.22,z,[(0,.21),(.035,.21),(.05,.16),(.27,.14),(.31,.19),(.35,.04)],3,24)
 for r in [.18,.25,.32]:
  tube([(-.2+r*math.cos(t),1.24,-.56+r*math.sin(t)) for t in np.linspace(0,math.tau,41)],.008,4,6)
 figure(face,tube,[-2.25,0,.15],yaw(2,-.85),10,12,14)
def diner():
 shell(9,11,3.5)
 for x in np.arange(-4.2,4.3,.45):box(x,-.004,0,.43,.035,10.7,3 if int((x+5)*4)%2 else 7,.006)
 for x in [-4.36,4.36]:
  for z in [-3.6,-.8,2.0,4.8]:
   box(x,2.15,z,.12,2.0,2.5,0,.015)
   box(x*.99,2.15,z,.10,1.8,2.3,8,.012)
   box(x*.98,2.15,z,.08,1.9,.06,3,.008)
 box(-2.6,.52,-1,1.2,1.04,7,1,.035)
 box(-2.6,1.08,-1,1.4,.13,7.2,3,.03)
 for z in [-3.6,-1.8,0,1.8]:
  radial(-1.5,0,z,[(0,.27),(.07,.27),(.1,.09),(.69,.08)],3,24)
  radial(-1.5,.7,z,[(0,.28),(.1,.28),(.14,.23)],6,24)
 for z in [-2,1.5,4]:
  box(3.9,.48,z,1,.17,2.4,6,.04)
  box(4.26,.88,z,.18,.8,2.4,6,.04)
  box(2.7,.77,z,1.35,.12,1.7,3,.03)
  radial(2.7,0,z,[(0,.4),(.07,.4),(.1,.1),(.7,.1)],0,20)
 for z in [-3,0,3]:
  tube([(0,3.4,z),(0,2.8,z)],.025,3,7)
  radial(0,2.53,z,[(0,.34),(.06,.34),(.27,.10)],3,24)
 figure(face,tube,[.1,0,.5],yaw(1.6,-1.1),10,12,14)
 figure(face,tube,[1.7,0,-.6],yaw(-1.6,1.1),11,13,14)
def bedroom():
 shell(7,8,3.1)
 for x in [-3.3,3.3]:box(x,.12,0,.10,.23,7.8,1,.01)
 box(-1.65,.35,-.8,1.9,.25,3.0,1,.035)
 box(-1.65,.57,-.8,1.83,.23,2.92,3,.05)
 box(-1.65,.72,-.36,1.88,.12,2.0,6,.045)
 box(-1.65,.78,-1.93,1.4,.22,.58,3,.07)
 box(-1.65,.87,-2.25,1.95,1.05,.18,1,.035)
 box(.0,.69,-1.9,1,.12,.9,1,.025)
 for x in [-.4,.4]:box(x,.35,-1.9,.08,.7,.7,1,.012)
 # Period tabletop radio, exterior styling only.
 box(0,.98,-1.9,.72,.46,.30,1,.07)
 box(0,1.02,-1.73,.59,.28,.04,0,.025)
 for x in np.arange(-.22,.23,.045):box(x,1.04,-1.702,.018,.18,.02,4,.004)
 box(2.0,2.0,-3.85,1.7,1.5,.12,0,.02)
 box(2.0,2.0,-3.76,1.52,1.32,.08,8,.015)
 for y in np.arange(1.4,2.7,.12):box(2,y,-3.70,1.48,.035,.10,1,.006)
 # No invented dialogue or broadcast content.
 figure(face,tube,[1.0,0,.1],yaw(-1, -2),10,12,14)

def westview_dinner():
 shell(7.5,8.5,3.15)
 # Period-inspired domestic joinery. Layout and likeness are interpretive.
 for x in np.arange(-3.5,3.51,.42):
  box(x,-.003,0,.405,.03,8.15,1 if int((x+4)*9)%3 else 5,.005)
 for y in [.12,.92,2.95]:
  box(0,y,-4.10,7.25,.075,.11,1,.012)
 for x in np.arange(-3.1,3.3,.79):
  box(x,.46,-3.67,.75,.85,.85,5,.03)
  box(x,.49,-3.22,.65,.69,.06,1,.02)
  tube([(x-.13,.72,-3.16),(x+.13,.72,-3.16)],.017,4,8)
  box(x,2.55,-3.82,.75,.95,.57,5,.03)
  box(x,2.55,-3.51,.66,.85,.05,1,.015)
 box(0,.95,-3.67,7.25,.13,.94,3,.035)
 # Window frame and pleated curtains.
 box(-3.62,1.9,-.4,.13,1.75,2.5,0,.02)
 box(-3.53,1.9,-.4,.08,1.57,2.30,8,.01)
 for z in [-1.5,-.4,.7]:box(-3.46,1.9,z,.08,1.6,.06,1,.01)
 for z in np.arange(-1.82,-1.48,.055):
  tube([(-3.40,1.08,z),(-3.39,2.72,z)],.038,6,8)
 for z in np.arange(.72,1.07,.055):
  tube([(-3.40,1.08,z),(-3.39,2.72,z)],.038,6,8)
 # Turned table legs, curved chair backs, plates and cutlery.
 box(.3,.79,.4,2.5,.13,1.6,1,.045)
 for x in [-.73,1.33]:
  for z in [-.2,1.0]:
   radial(x,0,z,[(0,.06),(.09,.06),(.15,.038),(.46,.053),(.64,.04),(.73,.07)],1,20)
 for x,z in [(-.4,.4),(1.0,.4)]:
  radial(x,.86,z,[(0,.14),(.025,.21),(.055,.22),(.065,.19)],3,32)
  tube([(x+.27,.87,z-.17),(x+.27,.87,z+.17)],.012,4,8)
 for z,sgn in [(-.86,-1),(1.66,1)]:
  box(.3,.43,z,.68,.12,.65,6,.045)
  for x in [.05,.55]:
   for dz in [-.24,.24]:tube([(x,0,z+dz),(x,.41,z+dz)],.035,1,9)
  tube([(-.02,.42,z+sgn*.25),(-.02,1.0,z+sgn*.25),(.3,1.12,z+sgn*.25),(.62,1.0,z+sgn*.25),(.62,.42,z+sgn*.25)],.036,1,12)
 figure(face,tube,[-1.9,0,-2.4],yaw(.8,1),10,12,14)

def restored_school():
 shell(10,8,3.8)
 for x in np.arange(-4.8,4.9,.40):
  box(x,-.003,0,.388,.028,7.8,1 if int((x+5)*7)%3 else 5,.005)
 # Classical library lounge with tall arched windows and carved trim.
 for x in np.arange(-4.1,4.2,1.65):
  box(x,1.95,-3.88,1.28,2.52,.13,0,.03)
  box(x,1.95,-3.77,1.13,2.35,.09,8,.02)
  for xx in [x-.54,x,x+.54]:box(xx,1.93,-3.69,.055,2.3,.06,1,.01)
  for y in [1.0,1.65,2.3,2.95]:box(x,y,-3.69,1.12,.055,.06,1,.01)
  tube([(x+.63*math.cos(t),3.03+.54*math.sin(t),-3.69) for t in np.linspace(0,math.pi,25)],.06,1,12)
 for x in [-4.75,-2.5,2.5,4.75]:
  box(x,1.88,-3.65,.22,3.7,.22,1,.035)
  box(x,.22,-3.60,.37,.43,.34,1,.035)
  box(x,3.55,-3.60,.39,.21,.35,1,.035)
 for y in [.13,.85,3.70]:box(0,y,-3.78,9.6,.11,.18,1,.025)
 # Upholstered settee and occasional table.
 box(0,.31,-.5,2.6,.33,1.0,1,.06)
 box(0,.52,-.48,2.45,.22,.92,6,.10)
 box(0,.91,-.91,2.58,.68,.24,6,.10)
 for x in [-1.27,1.27]:box(x,.70,-.48,.25,.48,.98,6,.09)
 for x in [-1.05,1.05]:
  for z in [-.85,-.1]:radial(x,0,z,[(0,.055),(.06,.07),(.17,.04),(.2,.07)],1,16)
 radial(2.1,0,-.25,[(0,.36),(.05,.36),(.10,.10),(.62,.08),(.68,.4),(.73,.4)],1,32)
 for z in np.arange(-2.5,1.9,.32):
  box(-4.78,1.3,z,.28,2.2,.30,1,.025)
  for y in [.55,1.23,1.92]:box(-4.59,y,z,.10,.56,.24,5 if int(z*10)%2 else 6,.012)
 figure(face,tube,[0,0,.78],yaw(0,1),11,12,14)

for name,asset_id,event,focus,build in [
 ('expo-kitchen','expo_kitchen_v1','w3-s5',[-.2,1.4,-.7],kitchen),
 ('diner-encounter','diner_encounter_v1','w3-s7',[.9,1.5,0],diner),
 ('radio-bedroom','radio_bedroom_v1','w5-s7',[0,1.1,-1.7],bedroom),
 ('westview-dinner','westview_dinner_v1','w39.1-4',[0,1,.4],westview_dinner),
 ('restored-school','restored_school_v1','w68-8',[0,1,-.5],restored_school)]:
 if len(__import__('sys').argv)>1 and name not in __import__('sys').argv[1:]:continue
 out=R/'assets/preproduction'/name;out.mkdir(parents=True,exist_ok=True)
 parts=[{'p':[],'n':[],'uv':[],'i':[]} for _ in materials]
 rng=np.random.default_rng(41)
 build()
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
 for texname,power,strength in [('sandstone',1.35,.20),('basalt',1.15,.42),('moss',1.0,.32),('water',1.5,.24),('metal',1.8,.08)]:
  h=field(power)+.24*field(.6)
  broad=field(1.7)
  color=np.clip(228+5*h+6*broad,185,250)
  rgb=np.stack([color,color,color],axis=2)
  dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength
  dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength
  normal=np.stack([-dx,-dy,np.ones_like(dx)],axis=2)
  normal/=np.linalg.norm(normal,axis=2,keepdims=True)
  albedo=encoded(rgb);normal=encoded(np.clip((normal*.5+.5)*255,0,255))
  (out/(texname+'-albedo.png')).write_bytes(albedo);(out/(texname+'-normal.png')).write_bytes(normal)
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
 for i,(matname,color,metal,rough) in enumerate(materials):
  pb={'baseColorFactor':color,'metallicFactor':metal,'roughnessFactor':rough}
  group={0:4,1:0,3:4,4:4,5:1,6:2,7:1}.get(i)
  mat={'name':matname,'pbrMetallicRoughness':pb,'doubleSided':True}
  if i==9:mat['emissiveFactor']=[1,.65,.32]
  if group is not None:
   pb['baseColorTexture']={'index':group*2}
   mat['normalTexture']={'index':group*2+1,'scale':.7}
  mats.append(mat)
 j={'asset':{'version':'2.0','generator':'Loreverse original scene study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':name}], 'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
 js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
 glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
 (out/(name+'.glb')).write_bytes(glb)
 allp=np.array([v for p in parts for v in p['p']])
 meta={'id':asset_id,'file':f'assets/preproduction/{name}/{name}.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; underlying franchise rights unresolved','locators':{'focus':focus},'limitations':['Set and figures interpretive','Performance static','Venue and likeness unverified'],'source':'previs/build_scene_batch.py','candidateEvents':[event]}
 (out/'manifest.json').write_text(json.dumps(meta,indent=2))
 print(name,len(glb),flush=True)
