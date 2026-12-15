"""Original Manhattan 2012 street study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/manhattan';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Limestone',[.56,.43,.29,1],.12,.67),('Brick',[.31,.15,.09,1],.08,.81),
 ('Dark glazing',[.08,.16,.20,1],.54,.25),('Blue glazing',[.17,.31,.39,1],.52,.26),
 ('Steel',[.27,.32,.34,1],.68,.34),('Asphalt',[.09,.10,.11,1],.03,.86),
 ('Pavement',[.32,.33,.31,1],.05,.82),('Road paint',[.66,.61,.41,1],.03,.74),
 ('Copper',[.18,.32,.28,1],.5,.47),('Foliage',[.13,.25,.09,1],.03,.85)]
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
# Street grid and adjoining masonry blocks. The origin is the central intersection.
box(0,-.35,0,83,.6,86,5,.08)
for x in [-29,-10,10,29]:
 for z in [-32,-14,5,24]:
  box(x,-.02,z,14,.35,14,6,.08)
  box(x,.16,z,12.9,.12,12.9,6,.05)
# Crosswalk stripes and dashed lane markings.
for z in [-23,-4,15]:
 for x in np.arange(-39,40,1.5):
  box(x,-.035,z,.65,.035,.10,7,.005)
for x in [-19,0,19]:
 for z in np.arange(-41,42,1.7):
  box(x,-.035,z,.10,.035,.75,7,.005)
 for z in [-23,-4,15]:
  for dx in np.arange(-1.9,2,.48):
   box(x+dx,-.025,z,.24,.035,2.5,7,.004)
def facade(x,z,w,d,h,mat):
 box(x,h/2+.2,z,w,h,d,mat,.055)
 # Floor ledges, recessed windows, and regularly spaced pilasters.
 floors=max(2,int(h/1.65))
 for floor in range(floors):
  y=.45+(floor+.5)*(h-.6)/floors
  if floor%3==0:
   box(x,y-.65,z,w+.16,.12,d+.16,0,.025)
  for side in [-1,1]:
   for xx in np.arange(-w/2+.7,w/2-.35,1.05):
    c=3 if rng.random()<.35 else 2
    box(x+xx,y,z+side*(d/2+.018),.58,1.03,.045,c,.015)
    if floor%3==0:box(x+xx,y-.55,z+side*(d/2+.08),.73,.10,.16,0,.02)
   for zz in np.arange(-d/2+.7,d/2-.35,1.05):
    box(x+side*(w/2+.018),y,z+zz,.045,1.03,.58,2 if rng.random()<.7 else 3,.015)
 box(x,h+.27,z,w+.38,.28,d+.38,0,.04)
 box(x,h+.5,z,w+.16,.18,d+.16,4,.035)
 return h+.6
for x in [-29,-10,10,29]:
 for z in [-32,-14,5,24]:
  if x==10 and z==-14:continue
  w=rng.uniform(8,11.8);d=rng.uniform(8,11.8);h=rng.uniform(10,27)
  mat=int(rng.choice([0,0,1]))
  roof=facade(x,z,w,d,h,mat)
  # Setbacks and roof mechanical equipment.
  box(x,roof+.85,z,w*.64,1.7,d*.65,mat,.08)
  box(x,roof+1.75,z,w*.68,.2,d*.68,0,.03)
  for k in range(3):
   box(x-w*.22+k*w*.22,roof+2.05,z,.65,.5,1.2,4,.05)
  if mat==1:
   # Rooftop water tower with steel legs and a conical cap.
   xx=x+w*.21;zz=z-d*.22
   for dx in [-.46,.46]:
    for dz in [-.46,.46]:
     tube([(xx+dx,roof+1.9,zz+dz),(xx+dx*.7,roof+3.1,zz+dz*.7)],.07,4,6)
   radial(xx,roof+3,zz,[(0,.68),(1.25,.68),(1.6,.1)],1,16)
# Distinctive tower with a curved cantilevered crown.
x=10;z=-14
facade(x,z,11.6,11.6,8,0)
for j in range(20):
 u=j/20;v=(j+1)/20
 def ring(t):
  rx=4.8-1.5*t;rz=4.7-1.4*t
  return [(x+rx*math.cos(k*math.tau/24),8.6+23*t,z+rz*math.sin(k*math.tau/24)) for k in range(24)]
 a=ring(u);b=ring(v)
 for k in range(24):
  q=(k+1)%24;face(3 if (k+j)%5 else 2,[a[k],a[q],b[q],b[k]])
for k in range(24):
 t=k*math.tau/24
 tube([(x+(4.8-1.5*u)*math.cos(t),8.6+23*u,z+(4.7-1.4*u)*math.sin(t)) for u in np.linspace(0,1,21)],.07,4,6)
# Asymmetric elevated observation deck.
for h,rx,rz,mat in [(0,5.7,4.1,4),(.18,5.6,4,3),(.7,4.9,3.5,4)]:
 ring1=[(x+1.8+rx*math.cos(k*math.tau/32),31.6+h,z+rz*math.sin(k*math.tau/32)) for k in range(32)]
 ring2=[(a,b+.15,c) for a,b,c in ring1]
 for k in range(32):q=(k+1)%32;face(mat,[ring1[k],ring1[q],ring2[q],ring2[k]])
 face(mat,ring2)
tube([(x,32.2,z),(x,36,z)],.10,4,8)
# Street fixtures, lamps and planted curb trees.
for x in [-35,-23,-16,-4,4,16,23,35]:
 for z in [-37,-19,0,19,34]:
  tube([(x,.1,z),(x,4.2,z),(x+.6,4.6,z)],.07,4,7)
  box(x+.7,4.57,z,.65,.16,.28,7,.025)
for x in [-34,-15,5,25]:
 for z in [-30,-10,10,30]:
  box(x,.23,z,.9,.18,.9,0,.03)
  tube([(x,.3,z),(x,1.5,z)],.07,1,6)
  radial(x,1.1,z,[(0,.25),(.45,.72),(1,.65),(1.35,.12)],9,12)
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
 group={0:0,1:0,2:4,3:4,4:4,5:1,6:0,7:0,8:4,9:2}.get(i)
 mat={'name':name,'pbrMetallicRoughness':pb,'doubleSided':True}
 if group is not None:
  pb['baseColorTexture']={'index':group*2}
  mat['normalTexture']={'index':group*2+1,'scale':.7}
 mats.append(mat)
j={'asset':{'version':'2.0','generator':'Loreverse original Manhattan study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Manhattan 2012 study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'manhattan-2012.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'manhattan_2012_v2','file':'assets/preproduction/manhattan/manhattan-2012.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'ORIGINAL_ENVIRONMENT_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; underlying franchise rights unresolved','locators':{'street_entry':[0,1.7,25],'tower':[10,25,-14]},'limitations':['No collision mesh','No portal-on variant','Visual approval pending'],'source':'previs/build_manhattan.py'}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
