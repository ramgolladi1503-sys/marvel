"""Original framed reactor study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/framed-reactor';out.mkdir(parents=True,exist_ok=True)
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
 ('Hair and leather',[.055,.043,.033,1],.03,.76)])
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
# A workshop display study for the separate companion observation.
box(0,-.19,0,9,.36,11,6,.05)
box(0,2.2,-5.3,9,4.5,.22,5,.035)
for x in [-4.4,4.4]:box(x,2.2,0,.2,4.5,10.5,5,.035)
for x in np.arange(-4,4.1,.7):
 box(x,2.2,-5.12,.07,4.3,.14,0,.015)
for y in [.2,2.8,4.3]:box(0,y,-5.08,8.7,.12,.18,0,.02)
# Bench, timber top and metal edging.
for x in [-2.8,2.8]:
 for z in [-2.2,.2]:box(x,.48,z,.17,.96,.17,0,.025)
box(0,.98,-1,6.4,.20,2.9,1,.04)
for z in np.arange(-2.25,.4,.27):box(0,1.1,z,6.1,.06,.25,1,.01)
box(0,.22,-1,5.8,.12,2.5,0,.02)
# Frame with a deep backing, bevelled mouldings, and brass corner plates.
box(0,1.92,-1.8,2.0,1.55,.17,0,.04)
box(0,1.92,-1.69,1.72,1.27,.05,2,.015)
for x in [-.94,.94]:
 box(x,1.92,-1.59,.14,1.6,.20,1,.025)
 box(x,1.92,-1.475,.025,1.48,.025,4,.006)
for y in [1.15,2.69]:
 box(0,y,-1.59,1.92,.14,.20,1,.025)
 box(0,y,-1.475,1.88,.025,.025,4,.006)
for x in [-.94,.94]:
 for y in [1.17,2.67]:box(x,y,-1.465,.14,.14,.05,4,.012)
for x in [-.65,.65]:
 tube([(x,1.14,-1.75),(x,1.12,-2.1),(x,1.65,-1.85)],.04,0,7)
# Inert circular device, layered concentric rings and exposed windings.
cx=0;cy=1.92;cz=-1.54
def circle(r,z):
 return [(cx+r*math.cos(t),cy+r*math.sin(t),z) for t in np.linspace(0,math.tau,65)]
for r,th,m in [(.52,.05,3),(.43,.032,4),(.31,.038,0),(.22,.025,3),(.12,.02,4)]:
 tube(circle(r,cz+.025),th,m,8)
for k in range(12):
 t=k*math.tau/12
 for j in range(5):
  u=t+(j-2)*.018
  tube([(cx+.32*math.cos(u),cy+.32*math.sin(u),cz+.02),
        (cx+.42*math.cos(u),cy+.42*math.sin(u),cz+.06)],.012,4,5)
 box(.48*math.cos(t),cy+.48*math.sin(t),cz+.07,.038,.038,.025,0,.006)
box(0,1.3,-1.50,.46,.11,.05,4,.01)
# Small instruments and folded work cloth on the bench.
box(2,1.18,-1.3,1.05,.08,.88,6,.025)
for k in range(5):
 x=1.65+k*.16
 tube([(x,1.25,-1.62),(x,1.25,-.98)],.024,3,7)
 box(x,1.25,-1.50,.07,.06,.21,0,.012)
box(-2,1.19,-1.4,.86,.12,.74,0,.03)
for k in range(4):box(-2,1.27,-1.66+k*.17,.72,.045,.05,4,.008)
# Suspended task light.
tube([(0,4.3,-2.8),(0,3.45,-2.8)],.035,0,6)
box(0,3.39,-2.8,1.3,.22,.65,0,.04)
box(0,3.27,-2.8,1.12,.04,.51,9,.01)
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
j={'asset':{'version':'2.0','generator':'Loreverse original framed reactor study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Framed reactor study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'framed-reactor.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'framed_reactor_v1','file':'assets/preproduction/framed-reactor/framed-reactor.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; underlying franchise rights unresolved','locators':{'frame':[0,1.92,-1.5]},'limitations':['No Pepper figure or framing action','Workshop layout interpretive','Visual approval pending'],'source':'previs/build_framed_reactor.py','candidateEvents':['w1-s7']}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
