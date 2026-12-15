"""Original press room study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/breathing-apartment';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Dark steel',[.17,.19,.19,1],.55,.43),('Timber',[.30,.16,.065,1],.08,.76),
 ('Shadow',[.06,.07,.07,1],.10,.8),('Steel',[.37,.40,.41,1],.7,.31),
 ('Copper',[.62,.28,.09,1],.7,.29),('Plaster',[.52,.41,.28,1],.02,.88),
 ('Canvas',[.30,.26,.16,1],.02,.87),('Tile',[.32,.27,.21,1],.03,.75),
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
# Interpretive apartment interior. No specific address or canonical layout asserted.
box(0,-.19,0,7,.34,6.4,7,.03)
for x in np.arange(-3.35,3.4,.46):
 for z in np.arange(-3.05,3.1,.46):
  box(x+.22,-.004,z+.22,.445,.025,.445,3 if int((x+4)*9)%2 else 7,.006)
# Back wall with a genuine window opening.
box(0,.38,-3.12,7,.76,.18,4)
box(0,2.9,-3.12,7,.3,.18,4)
for x,w in [(-2.5,2),(2.5,2)]:box(x,1.75,-3.12,w,2.1,.18,4)
box(-3.43,1.5,0,.16,3.1,6.3,4)
box(3.43,1.5,0,.16,3.1,6.3,4)
box(0,1.5,3.12,7,3.1,.18,4)
box(0,3.12,0,7,.17,6.3,4)
for x in [-3.32,3.32]:
 box(x,.10,0,.08,.18,6.2,1)
box(0,.10,-2.99,6.7,.18,.07,1)
# Window frame and adjustable slats, inset into opening.
for x in [-1.5,0,1.5]:box(x,1.75,-3.04,.075,2.12,.17,1,.012)
for y in [.75,2.75]:box(0,y,-3.04,3.12,.09,.2,1,.015)
box(0,.72,-2.93,3.25,.07,.38,1,.015)
for y in np.arange(.85,2.71,.14):
 for x in [-.76,.76]:
  box(x,y,-3.15,1.38,.035,.15,3,.008)
# Exterior courtyard surfaces beyond the window, with no photographic planes.
box(0,.1,-6.8,10,.2,7,7)
box(0,2.1,-8.8,10,4.3,.25,4)
for x in np.arange(-4.5,4.6,1.5):
 box(x,2.2,-8.62,.95,1.4,.13,1,.02)
 for y in np.arange(1.65,2.8,.15):
  box(x,y,-8.52,.84,.035,.10,3,.005)
# Bed and layered textiles along the left wall.
for x in [-3.1,-1.9]:
 for z in [-1.9,.35]:box(x,.19,z,.1,.38,.1,1,.018)
box(-2.5,.39,-.8,1.48,.15,2.65,1,.025)
box(-2.5,.55,-.8,1.42,.19,2.58,3,.06)
box(-2.5,.67,-.48,1.43,.075,1.8,6,.025)
box(-2.5,.72,-1.75,1.12,.19,.48,3,.06)
for z in np.arange(-1.25,.4,.17):
 box(-2.5,.712,z,1.38,.012,.022,6,.003)
# Desk, drawers, books and task lamp near window.
for x in [.85,2.75]:
 for z in [-2.65,-1.75]:box(x,.36,z,.10,.72,.10,1,.015)
box(1.8,.75,-2.2,2.15,.12,1.2,0,.025)
box(2.55,.5,-2.2,.54,.44,1.05,0,.02)
for y in [.37,.57]:
 box(2.55,y,-1.66,.47,.16,.08,1,.01)
 tube([(2.42,y,-1.60),(2.68,y,-1.60)],.016,5,7)
for k in range(7):
 x=1.1+k*.12
 box(x,.98,-2.58,.095,.33+(k%3)*.04,.35,6 if k%2 else 3,.009)
radial(2.55,.82,-2.5,[(0,.19),(.04,.19),(.06,.12)],1,28)
tube([(2.55,.88,-2.5),(2.55,1.42,-2.5),(2.23,1.65,-2.3)],.024,1,9)
radial(2.23,1.51,-2.3,[(0,.21),(.10,.12),(.15,.06)],1,28)
# Soft pleated curtains at the window, formed from continuous geometry.
for side in [-1,1]:
 rows=[]
 for j in range(25):
  v=j/24;y=.72+v*2.05
  row=[]
  for k in range(37):
   u=k/36
   x=side*(1.03+u*.56)
   z=-2.85+.065*math.sin(u*math.tau*5)*(0.8+.2*(1-v))
   row.append((x,y+.012*(1-v)*math.cos(u*math.tau*5),z))
  rows.append(row)
 for a,b in zip(rows,rows[1:]):
  for k in range(36):face(6,[a[k],a[k+1],b[k+1],b[k]])
tube([(-1.7,2.81,-2.85),(1.7,2.81,-2.85)],.025,1,10)
# Bed linen has a continuous folded surface and a draped edge.
for j in range(34):
 for k in range(24):
  def cloth(u,v):
   x=-2.5+(u-.5)*1.52;z=-.47+(v-.5)*1.84
   edge=max(0,abs(u-.5)-.45)*.75
   y=.725+.013*math.sin(v*math.tau*3+u*5)*math.sin(math.pi*u)-edge
   return (x,y,z)
  u=k/24;v=j/34;du=1/24;dv=1/34
  face(6,[cloth(u,v),cloth(u+du,v),cloth(u+du,v+dv),cloth(u,v+dv)])
# Wall shelf and simple personal objects provide scale without invented text.
box(-3.25,1.9,.9,.36,.075,1.6,0,.015)
for k in range(8):
 z=.22+k*.17
 box(-3.23,2.12,z,.25,.36+(k%3)*.05,.12,6 if k%2 else 1,.009)
# Ceiling fan and suspended fitting.
radial(.4,2.93,.15,[(0,.15),(.06,.17),(.13,.08)],1,24)
tube([(.4,3.03,.15),(.4,3.10,.15)],.035,1,8)
for k in range(3):
 t=k*math.tau/3
 a=np.array([math.cos(t),0,math.sin(t)]);b=np.array([-math.sin(t),0,math.cos(t)])
 c=np.array([.4,2.96,.15])
 face(0,[c+a*.1-b*.04,c+a*.73-b*.09,c+a*.79+b*.07,c+a*.15+b*.045])
# A ceramic cup on the desk, with an open rim.
radial(1.18,.82,-1.94,[(0,.065),(.015,.075),(.15,.083),(.16,.08)],3,32)
tube([(1.18+.09*math.cos(t),.91+.07*math.sin(t),-1.94) for t in np.linspace(0,math.tau,33)],.012,3,7)
# Chair with a padded seat, curved back and tubular supports.
for x in [-1.05,-.35]:
 for z in [-.38,.32]:tube([(x,0,z),(x,.47,z)],.035,1,8)
box(-.7,.46,-.03,.79,.14,.82,6,.045)
for x in [-1.05,-.35]:
 tube([(x,.42,-.4),(x,1.04,-.43)],.028,1,8)
box(-.7,.88,-.42,.78,.37,.12,6,.04)
from character_mesh_sculpt import figure
figure(face,tube,[-.7,-.31,-.03],np.eye(3),10,12,14,pose='seated',eyes_closed=True)
# Woven rug with narrow border strips.
box(.15,.015,.48,2.8,.025,2.1,6,.008)
for x in [-1.18,1.48]:box(x,.031,.48,.035,.008,2.04,3,.002)
for z in [-.5,1.46]:box(.15,.031,z,2.66,.008,.035,3,.002)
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
 primitive={'attributes':{'POSITION':accessor(p['p'],'VEC3',5126,34962),'NORMAL':accessor(p['n'],'VEC3',5126,34962),'TEXCOORD_0':accessor(p['uv'],'VEC2',5126,34962)},'indices':accessor(p['i'],'SCALAR',5125,34963),'material':i}
 if i in (10,12,14,15,16):
  delta=[]
  for x,y,z in p['p']:
   # Smooth displacement above the seated pelvis, with a small chest expansion.
   t=max(0,min(1,(y-.52)/.47));t=t*t*(3-2*t)
   chest=math.exp(-((y-.92)/.18)**2)
   delta.append([.012*(x+.7)*chest,.010*t,.018*chest])
  primitive['targets']=[{'POSITION':accessor(delta,'VEC3',5126,34962)}]
 else:
  primitive['targets']=[{'POSITION':accessor(np.zeros((len(p['p']),3)),'VEC3',5126,34962)}]
 prim.append(primitive)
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
j={'asset':{'version':'2.0','generator':'Loreverse original apartment study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Awards hall study'}],'meshes':[{'primitives':prim,'weights':[0]}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'breathing-apartment.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'bruce_apartment_v1','file':'assets/preproduction/breathing-apartment/breathing-apartment.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; underlying franchise rights unresolved','locators':{'subject':[-.7,.95,.0]},'limitations':['Apartment and figure interpretive; breathing displacement is interpretive','No speech animation','Visual approval pending'],'source':'previs/build_breathing_apartment.py','candidateEvents':['w2-s2']}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
