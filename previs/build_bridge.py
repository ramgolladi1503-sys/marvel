"""Original severed causeway architectural study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/bridge';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Aged gold',[.64,.34,.075,1],.78,.29),
 ('Pale engraved alloy',[.85,.64,.28,1],.68,.25),
 ('Deep bronze',[.16,.075,.024,1],.7,.39),
 ('Prismatic stone',[.24,.48,.61,1],.26,.31),
 ('Rose crystal',[.54,.19,.29,1],.3,.27),
 ('Basalt fracture',[.13,.17,.21,1],.15,.8)]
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
for lo,hi in [(-22,-1.3),(10,27)]:
 length=hi-lo;mid=(lo+hi)/2
 box(0,-.42,mid,7.2,.72,length,2,.08)
 for x in [-3.52,3.52]:
  box(x,-.02,mid,.18,.24,length,0)
  box(x,-.76,mid,.22,.16,length,1)
  tube([(x,-1.0,lo),(x,-1.0,hi)],.12,0)
 # Inlaid individual paving, alternating mineral bands.
 n=int(length/.72); step=length/n
 for k in range(n):
  z=lo+(k+.5)*step
  for col in range(8):
   x=(col-3.5)*.84
   m=3 if (k+col)%7 else 4
   box(x,.01,z,.815,.12,step-.025,m,.018)
   if col in (0,7):
    tube([(x-.19,.08,z-.2),(x,.08,z),(x+.19,.08,z+.2)],.012,1,5)
 for x in [-3.42,3.42]:
  count=int(length/1.75)
  for k in range(count+1):
   z=lo+k*length/count
   box(x,.16,z,.38,.24,.38,0);box(x,.72,z,.13,.95,.13,0)
   box(x,1.19,z,.26,.12,.26,1)
   shard(x,1.25,z,.1,.24,1)
   if k<count:
    z2=lo+(k+1)*length/count
    tube([(x,1.18,z),(x,1.18,z2)],.067,0)
    tube([(x,.35,z),(x,.35,z2)],.048,1)
    # Curved interlaced tracery.
    for sign in [-1,1]:
     pts=[(x,.75+sign*.29*math.sin(t*math.tau),z+(z2-z)*t) for t in np.linspace(0,1,17)]
     tube(pts,.028,1,6)
# Broken ends have exposed fractured cores and suspended splinters.
for end,sgn in [(-1.3,1),(10,-1)]:
 for k in range(30):
  x=rng.uniform(-3.5,3.5);z=end+sgn*rng.uniform(-.3,.7)
  shard(x,rng.uniform(-.65,-.08),z,rng.uniform(.06,.24),rng.uniform(.14,.48),int(rng.choice([0,3,4,5])))
 for k in range(19):
  x=rng.uniform(-3.8,3.8);z=end+sgn*rng.uniform(1.1,4.3);y=rng.uniform(-2.8,.4)
  shard(x,y,z,rng.uniform(.04,.2),rng.uniform(.12,.5),int(rng.choice([0,3,4,5])))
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
j={'asset':{'version':'2.0','generator':'Loreverse original bridge study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Severed causeway study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':iv,'mimeType':'image/png'}],'textures':[{'source':0}],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'severed-causeway.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'severed_causeway_v1','file':'assets/preproduction/bridge/severed-causeway.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'ORIGINAL_ARCHITECTURE_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and mineral texture; franchise rights unresolved','locators':{'entry':[0,0,24],'near_break':[0,0,10],'far_break':[0,0,-1.3]},'limitations':['No navigation collider','No approved location fidelity','No animated destruction'],'source':'previs/build_bridge.py'}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
