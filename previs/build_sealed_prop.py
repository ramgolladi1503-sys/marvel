"""Original press room study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/sealed-prop';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Walnut work surface',[.24,.13,.065,1],.04,.68),
 ('Brushed dark metal',[.13,.17,.20,1],.7,.34),
 ('Pale blue sealed lens',[.13,.42,.58,1],.12,.19),
 ('Ivory paper',[.78,.72,.59,1],0,.87),
 ('Manila folder',[.56,.37,.16,1],0,.83),
 ('Graphite',[.035,.045,.05,1],.1,.73),
 ('Brass',[.55,.33,.10,1],.72,.33),
 ('Neutral backing',[.17,.19,.20,1],.02,.85)]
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
# Sealed fictional display prop, isolated against the studio background.
# The surface is decorative and contains no functional mechanism.
def disc(radius,z,depth,mat,segments=96):
 for i in range(segments):
  a=i*math.tau/segments;b=(i+1)*math.tau/segments
  def p(t,zz):return (radius*math.cos(t),radius*math.sin(t),zz)
  face(mat,[(0,0,z+depth),p(a,z+depth),p(b,z+depth)])
  face(mat,[p(a,z),p(b,z),p(b,z+depth),p(a,z+depth)])
def rim(r,z,th,mat):
 tube([(r*math.cos(t),r*math.sin(t),z) for t in np.linspace(0,math.tau,129)],th,mat,10)
disc(.55,-.06,.10,1)
disc(.51,.04,.035,6)
disc(.475,.075,.025,5)
disc(.37,.10,.014,2)
for r,z,th,m in [(.53,.04,.018,6),(.49,.09,.016,1),(.40,.11,.012,6),(.32,.12,.012,1),(.19,.12,.014,6)]:
 rim(r,z,th,m)
# Engraved ornamental radial facets and a sealed central glass-like inset.
for i in range(24):
 t=i*math.tau/24
 a=(.42*math.cos(t),.42*math.sin(t),.108)
 b=(.46*math.cos(t),.46*math.sin(t),.108)
 tube([a,b],.007,6,6)
disc(.17,.115,.025,2)
for j in range(5):
 r0=.17*(1-j/5);r1=.17*(1-(j+1)/5)
 z0=.14+.035*(1-(r0/.17)**2);z1=.14+.035*(1-(r1/.17)**2)
 for i in range(64):
  a=i*math.tau/64;b=(i+1)*math.tau/64
  face(2,[(r0*math.cos(a),r0*math.sin(a),z0),(r0*math.cos(b),r0*math.sin(b),z0),(r1*math.cos(b),r1*math.sin(b),z1),(r1*math.cos(a),r1*math.sin(a),z1)])
# Smooth the curved lens while preserving the separate metal edges.
part=parts[2];sums={}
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
# Directional walnut grain and fine paper fibres use seamless periodic fields.
yy,xx=np.mgrid[0:size,0:size]
u=xx*math.tau/size;v=yy*math.tau/size
warp=.7*np.sin(v*2)+.25*np.sin(v*5+u*2)
wood=np.sin(u*42+warp*4)+.35*np.sin(u*103+warp*7)+.18*field(.8)
paper=field(.55)*.5+field(1.1)*.25
for name,height,contrast,bump in [('walnut',wood,17,.035),('paper-fibre',paper,5,.03)]:
 col=np.clip(230+height*contrast,185,253)
 albedo=encoded(np.stack([col,col,col],axis=2))
 dx=(np.roll(height,-1,1)-np.roll(height,1,1))*bump
 dy=(np.roll(height,-1,0)-np.roll(height,1,0))*bump
 normal=np.stack([-dx,-dy,np.ones_like(dx)],axis=2)
 normal/=np.linalg.norm(normal,axis=2,keepdims=True)
 normal=encoded(np.clip((normal*.5+.5)*255,0,255))
 (out/(name+'-albedo.png')).write_bytes(albedo)
 (out/(name+'-normal.png')).write_bytes(normal)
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
 group={0:5,1:4,2:4,3:6,4:6,5:4,6:4,7:6}.get(i)
 mat={'name':name,'pbrMetallicRoughness':pb,'doubleSided':True}
 if i==2:mat['emissiveFactor']=[.035,.13,.20]
 
 if group is not None:
  pb['baseColorTexture']={'index':group*2}
  mat['normalTexture']={'index':group*2+1,'scale':.7}
 mats.append(mat)
j={'asset':{'version':'2.0','generator':'Loreverse sealed prop study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Awards hall study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'sealed-prop.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'stark_sealed_prop_v1','file':'assets/preproduction/sealed-prop/sealed-prop.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'SOURCE_LINKED_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; underlying franchise rights unresolved','locators':{'artifact':[0,0,.175]},'limitations':['Sealed prop interpretation only; variant and setting unverified','No speech animation','Visual approval pending'],'source':'previs/build_sealed_prop.py','candidateEvents':['w1-9']}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
