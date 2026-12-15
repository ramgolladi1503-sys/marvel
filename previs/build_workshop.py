"""Original connected workshop interior study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/workshop';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Gunmetal',[.12,.17,.22,1],.75,.32),
 ('Brushed steel',[.51,.58,.64,1],.8,.26),
 ('Concrete',[.27,.28,.27,1],.05,.86),
 ('Blue enamel',[.10,.29,.43,1],.45,.34),
 ('Brass',[.65,.36,.10,1],.73,.3),
 ('Rubber',[.035,.043,.051,1],.04,.78)]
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
def tube(points,r,m,sides=8):
 p=np.array(points,float);rings=[]
 for i,v in enumerate(p):
  t=p[min(i+1,len(p)-1)]-p[max(i-1,0)];t/=np.linalg.norm(t)
  ref=np.array([0.,1.,0.]) if abs(t[1])<.9 else np.array([1.,0.,0.])
  u=np.cross(t,ref);u/=np.linalg.norm(u);w=np.cross(t,u)
  rings.append([v+r*(math.cos(k*math.tau/sides)*u+math.sin(k*math.tau/sides)*w) for k in range(sides)])
 for a,b in zip(rings,rings[1:]):
  for i in range(sides):j=(i+1)%sides;face(m,[a[i],a[j],b[j],b[i]])
 face(m,rings[0][::-1]);face(m,rings[-1])
def shard(x,y,z,r,h,m):
 base=[np.array([x+r*math.cos(k*math.tau/5),y,z+r*math.sin(k*math.tau/5)]) for k in range(5)]
 top=[v+np.array([.12*h,.72*h,0]) for v in base];tip=np.array([x+.2*h,y+h,z])
 for k in range(5):
  j=(k+1)%5;face(m,[base[k],base[j],top[j],top[k]]);face(m,[top[k],top[j],tip])
 face(m,base[::-1])
# Floor and structural shell. The front remains open for inspection.
box(0,-.24,0,13,.4,17,2,.05)
for x in np.arange(-6,6,.75):
 for z in np.arange(-8,8,.8):
  box(x+.36,-.012,z+.38,.72,.055,.76,2,.01)
for x in [-6.35,6.35]:
 box(x,2.2,0,.22,4.5,16.8,2)
 for z in np.arange(-7.5,8,1.8):
  box(x*.98,2.2,z,.24,4.4,.16,0)
  box(x*.965,1.15,z+.65,.1,1.5,1.1,3)
  for y in [1.0,1.2,1.4,1.6]:
   box(x*.95,y,z+.65,.12,.035,.82,1,.01)
box(0,2.2,-8.3,12.8,4.5,.22,2)
# Doorway to the adjoining residence, framed by a structural lintel.
box(-3.8,2.2,8.3,5.1,4.4,.22,2)
box(3.8,2.2,8.3,5.1,4.4,.22,2)
box(0,3.8,8.3,2.6,1.2,.22,2)
for x in [-1.25,1.25]:box(x,1.65,8.2,.15,3.3,.32,0)
box(0,3.3,8.2,2.65,.16,.32,1)
for z in np.arange(-7.5,8,2.5):
 box(0,4.48,z,12.7,.18,.18,0)
 for x in [-3.8,3.8]:
  box(x,4.35,z,.55,.15,1.5,1)
  box(x,4.26,z,.39,.04,1.3,4)
# Main fabrication bench with drawer faces, handles and slotted work surface.
for x in [-2.7,2.7]:
 for z in [-3.7,-1.5]:
  box(x,.47,z,.16,.94,.16,0)
box(0,.98,-2.6,6.2,.2,2.7,1,.04)
box(0,.25,-2.6,5.6,.1,2.15,0)
for x in np.arange(-2.8,3,.22):
 box(x,1.086,-2.6,.018,.008,2.3,0,.002)
for x in [-2.2,-.8,.6,2.0]:
 box(x,.64,-1.45,1.22,.42,.25,3)
 tube([(x-.28,.69,-1.29),(x+.28,.69,-1.29)],.035,1)
# Wall storage and individual machined instrument racks.
for x in [-4.8,-2.4,0,2.4,4.8]:
 box(x,1.7,-8.0,2.12,2.6,.35,0)
 for y in [.5,1.35,2.2,3.0]:
  box(x,y,-7.72,2.1,.08,.8,1)
  for k in range(4):
   xx=x-.75+k*.5
   box(xx,y+.22,-7.65,.32,.38,.44,3 if k%2 else 4)
# Robot arm joints use tessellated spheres and concentric machined collars.
def sphere(c,r,m):
 c=np.array(c);rings=[]
 for j in range(1,8):
  phi=math.pi*j/8
  rings.append([c+r*np.array([math.sin(phi)*math.cos(k*math.tau/12),math.cos(phi),math.sin(phi)*math.sin(k*math.tau/12)]) for k in range(12)])
 for a,b in zip(rings,rings[1:]):
  for k in range(12):q=(k+1)%12;face(m,[a[k],a[q],b[q],b[k]])
 for k in range(12):
  q=(k+1)%12;face(m,[c+[0,r,0],rings[0][q],rings[0][k]]);face(m,[c+[0,-r,0],rings[-1][k],rings[-1][q]])
for side in [-1,1]:
 x=side*4.7;z=-2.8
 box(x,.17,z,1.2,.32,1.2,0)
 chain=[(x,.4,z),(x,1.5,z),(side*3.6,2.65,z-.3),(side*1.9,2.2,z),(side*1.25,1.65,z+.3)]
 for a,b in zip(chain,chain[1:]):
  tube([a,b],.14,3,10)
  tube([np.array(a)+[0,0,.17],np.array(b)+[0,0,.17]],.035,1,8)
 for c in chain[1:]:
  sphere(c,.23,0)
  tube([np.array(c)+[0,0,-.24],np.array(c)+[0,0,.24]],.13,4,12)
 tip=np.array(chain[-1])
 for off in [-.12,.12]:
  tube([tip,tip+[off,-.2,0],tip+[off,-.32,.08]],.038,1,8)
# Reactor test fixture, concentric winding and radial fasteners.
box(0,1.18,-2.6,1.2,.18,1.2,0)
for rad,mat in [(.47,1),(.36,4),(.24,3),(.11,1)]:
 tube([(rad*math.cos(t),1.31,-2.6+rad*math.sin(t)) for t in np.linspace(0,math.tau,49)],.035,mat)
for k in range(12):
 t=k*math.tau/12
 box(.54*math.cos(t),1.31,-2.6+.54*math.sin(t),.07,.05,.07,4,.01)
# Separate computer station and cable runs.
box(4.7,.85,3.8,2.1,.16,2.7,1)
for z in [2.7,4.9]:
 for x in [3.8,5.6]:box(x,.4,z,.12,.8,.12,0)
for z in [3.1,4.4]:
 box(5.1,1.44,z,.15,.95,1.1,0)
 box(5.0,1.44,z,.06,.76,.92,3)
 for y in np.arange(1.18,1.72,.09):
  box(4.96,y,z,.02,.018,.65,4,.003)
for x in [-5.8,5.8]:
 tube([(x,.1,-7.7),(x,.1,7.7)],.065,5)
for z in [-6,-4,0,2,4,6]:
 box(-4.8,.12,z,.8,.18,.6,0)
# Generated tileable mineral grain, used as subtle albedo on stone.
size=256
noise=rng.normal(0,1,(size,size))
yy,xx=np.mgrid[:size,:size]
vein=np.sin(math.tau*(xx/size*5+yy/size*3)+1.1*np.sin(math.tau*yy/size*4))
v=np.clip(174+noise*5+vein*12,0,255).astype('uint8')
img=Image.fromarray(np.stack([v,np.minimum(v.astype(int)+13,255).astype('uint8'),np.minimum(v.astype(int)+22,255).astype('uint8')],axis=2))
f=io.BytesIO();img.save(f,format='PNG');png=f.getvalue()
(out/'mineral.png').write_bytes(png)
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
iv=add(png)
mats=[]
for i,(name,color,metal,rough) in enumerate(materials):
 pb={'baseColorFactor':color,'metallicFactor':metal,'roughnessFactor':rough}
 if i in (3,4):pb['baseColorTexture']={'index':0}
 mats.append({'name':name,'pbrMetallicRoughness':pb,'doubleSided':True})
j={'asset':{'version':'2.0','generator':'Loreverse original workshop study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Connected workshop study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':iv,'mimeType':'image/png'}],'textures':[{'source':0}],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'stark-workshop-study.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'stark_workshop_study_v1','file':'assets/preproduction/workshop/stark-workshop-study.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'ORIGINAL_INTERIOR_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and texture; franchise rights unresolved','locators':{'residence_door':[0,1.6,8.2],'reactor':[0,1.31,-2.6],'robot_left':[-4.7,1.5,-2.8]},'limitations':['Residence exterior connection not built','No animated arms','Not approved for location fidelity'],'source':'previs/build_workshop.py'}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
