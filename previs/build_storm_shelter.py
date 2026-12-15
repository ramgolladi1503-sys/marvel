"""Original factory observation study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/storm-shelter';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Dark steel',[.17,.19,.19,1],.55,.43),('Timber',[.30,.16,.065,1],.08,.76),
 ('Shadow',[.06,.07,.07,1],.10,.8),('Steel',[.37,.40,.41,1],.7,.31),
 ('Copper',[.62,.28,.09,1],.7,.29),('Weathered rock',[.25,.24,.21,1],.02,.88),
 ('Purple cloth',[.20,.13,.27,1],.02,.85),('Concrete',[.29,.30,.28,1],.02,.84),
 ('Rain streaks',[.46,.59,.66,1],.1,.35),('Practical light',[.9,.75,.49,1],.1,.35)]
materials.extend([
 ('Warm skin',[.54,.31,.19,1],.02,.65),('Deep skin',[.30,.15,.085,1],.02,.65),
 ('Dark workwear',[.10,.15,.17,1],.02,.82),('Khaki workwear',[.43,.36,.22,1],.02,.82),
 ('Hair and leather',[.055,.043,.033,1],.03,.76),
 ('Eye whites',[.70,.64,.53,1],.01,.35),('Lips',[.27,.11,.08,1],.01,.7)])
materials.extend([('Green skin study',[.15,.34,.11,1],.02,.65),('Bottle glass study',[.15,.30,.28,1],.35,.24),('Safety paint',[.63,.40,.08,1],.06,.75)])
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
# Interpretive natural shelter. No specific cave or likeness is asserted.
def noise(x,y,z):
 return (.55*math.sin(x*.83+y*.64+z*.73)*math.cos(z*.91-y*.7)
       +.26*math.sin(x*2.1-z*1.5+y*2.2)+.12*math.cos(x*4.7+y*3.6-z*4.2))
rings=[]
for z in np.linspace(-10,10,101):
 row=[]
 for k in range(81):
  t=math.tau*k/80
  x=5.6*math.cos(t);y=1.6+4.4*math.sin(t)
  n=noise(x,y,z)
  row.append((x*(1+.13*n),y+n*.78,z+.16*n))
 rings.append(row)
for a,b in zip(rings,rings[1:]):
 for k in range(80):
  face(5,[a[k],a[k+1],b[k+1]])
  face(5,[a[k],b[k+1],b[k]])
center=np.array([0,1.5,-10.3]);rear=rings[0]
for k in range(80):
 a=np.array(rear[k]);b=np.array(rear[k+1])
 aa=a*.45+center*.55;bb=b*.45+center*.55
 aa[2]+=.2*math.sin(k*1.7);bb[2]+=.2*math.sin((k+1)*1.7)
 face(5,[a,b,bb]);face(5,[a,bb,aa]);face(5,[aa,bb,center])
# Irregular wet floor, raised dry ledge and scattered weathered stones.
for x in np.arange(-6,6,.25):
 for z in np.arange(-10,13,.25):
  def floor(xx,zz):
   return (xx,-.11+.10*noise(xx,0,zz)+.08*math.exp(-((zz-1)/3)**2),zz)
  a=floor(x,z);b=floor(x+.25,z);c=floor(x+.25,z+.25);d=floor(x,z+.25)
  face(7,[a,b,c]);face(7,[a,c,d])
def rock(x,y,z,sx,sy,sz,seed):
 rr=np.random.default_rng(seed);rows=[]
 for j in range(1,9):
  ph=math.pi*j/9;row=[]
  for k in range(15):
   t=math.tau*k/15;v=1+rr.uniform(-.13,.13)
   row.append((x+sx*v*math.sin(ph)*math.cos(t),y+sy*v*math.cos(ph),z+sz*v*math.sin(ph)*math.sin(t)))
  rows.append(row)
 for a,b in zip(rows,rows[1:]):
  for k in range(15):
   q=(k+1)%15;face(5,[a[k],a[q],b[q]]);face(5,[a[k],b[q],b[k]])
 for k in range(15):
  q=(k+1)%15;face(5,[(x,y+sy,z),rows[0][k],rows[0][q]])
  face(5,[(x,y-sy,z),rows[-1][q],rows[-1][k]])
rock(.65,.49,.65,1.15,.82,.72,11)
rock(-1.6,.17,.12,.46,.42,.46,12)
for j in range(115):
 x=rng.uniform(-5.4,5.4);z=rng.uniform(-9.5,10)
 if -2.6<x<2.5 and -2<z<4:continue
 r=rng.uniform(.06,.48)
 rock(x,-.04,z,r,r*rng.uniform(.35,.8),r*rng.uniform(.6,1.4),j+20)
# Exterior rainfall is confined to the exposed mouth.
for j in range(250):
 x=rng.uniform(-7,7);z=rng.uniform(10.5,14);y=rng.uniform(.15,5.5)
 tube([(x,y,z),(x+.014,y-.14,z+.01)],.004,8,5)
# Distant irregular ridge beyond the cave mouth, visible through the opening.
for x in np.arange(-28,28,.5):
 for z in np.arange(15,26,.5):
  def ridge(xx,zz):
   h=1.4+2.2*math.sin(xx*.31+zz*.12)+1.3*noise(xx*.4,0,zz*.4)
   return (xx,h,zz)
  face(5,[ridge(x,z),ridge(x+.5,z),ridge(x+.5,z+.5),ridge(x,z+.5)])
# The larger figure sits on the ledge between the visitor and the storm.
from character_mesh_sculpt import figure
ang=-.36
rot=np.array([[math.cos(ang),0,math.sin(ang)],[0,1,0],[-math.sin(ang),0,math.cos(ang)]])
def bigpoint(v):return rot@np.asarray(v)*2.12+np.array([.6,-.45,1.0])
def bigface(m,pts):face(m,[bigpoint(v) for v in pts])
def bigtube(pts,r,m,n=7):tube([bigpoint(v) for v in pts],r*2.12,m,n)
figure(bigface,bigtube,[0,0,0],np.eye(3),17,6,14,pose='seated',muscular=True)
t=math.atan2(2.1,.6)
turn=np.array([[math.cos(t),0,math.sin(t)],[0,1,0],[-math.sin(t),0,math.cos(t)]])
figure(face,tube,[-1.6,-.32,.25],turn,10,12,14,pose='seated',hair_style='shoulder_length')
# Smooth shared rock and figure vertices while retaining separate materials.
for mi in [5,7,10,12,13,14,15,16,17]:
 part=parts[mi];sums={}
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
j={'asset':{'version':'2.0','generator':'Loreverse original storm shelter study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Storm shelter study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'storm-shelter.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'storm_shelter_v1','file':'assets/preproduction/storm-shelter/storm-shelter.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; underlying franchise rights unresolved','locators':{'shelter':[-.5,1.4,1.0]},'limitations':['Cave and figures interpretive','Storm and performance are static','Venue and likeness unverified'],'source':'previs/build_storm_shelter.py','candidateEvents':['w2-s4']}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
