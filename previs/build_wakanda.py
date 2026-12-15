"""Original Wakanda valley architecture study. Coordinates are glTF Y-up metres.
Run with numpy and Pillow. Source is the editable geometry and material generator.
"""
from pathlib import Path
import math, struct, json, hashlib, io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; out=R/'assets/preproduction/wakanda';out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(41)
materials=[
 ('Patinated bronze',[.43,.23,.08,1],.65,.34),('Warm limestone',[.57,.40,.23,1],.12,.68),
 ('Deep facade recess',[.055,.12,.14,1],.38,.29),('Glazed teal',[.12,.36,.32,1],.46,.3),
 ('Gold tracery',[.74,.49,.16,1],.67,.27),('Rock',[.23,.26,.20,1],.08,.86),
 ('Grass',[.19,.29,.09,1],.03,.88),('Leaves',[.22,.35,.11,1],.02,.86),
 ('River',[.13,.34,.32,1],.38,.23),('Pale stone',[.62,.56,.40,1],.06,.72)]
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
def noise2(x,z):
 return (math.sin(x*1.71+math.cos(z*1.39))*math.cos(z*1.27+math.sin(x*.92))
       +.5*math.sin(x*3.1+z*2.7)*math.cos(z*3.8-x*.8)
       +.25*math.sin(x*7.3-z*4.1)*math.cos(z*6.4+x*2.3))
def smoothstep(a,b,x):
 u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
def elevation(x,z):
 rim=max(smoothstep(24,52,abs(x)),smoothstep(27,59,-z))
 river=-8+4*math.sin(z*.075)
 cut=1-smoothstep(1.8,4.8,abs(x-river))
 return -.5+rim*(9+4*noise2(x*.19,z*.19))+rim*.7*noise2(x*.61,z*.61)-3.3*cut
def smooth_face(m,pts,normals):
 start=len(parts[m]['p']);face(m,pts)
 if len(parts[m]['p'])==start:return
 for i,n in enumerate(normals):
  n=np.array(n,float);parts[m]['n'][start+i]=(n/np.linalg.norm(n)).tolist()
def radial(x,y,z,rings,m,n=16):
 out=[]
 for h,r in rings:
  out.append([(x+r*math.cos(k*math.tau/n),y+h,z+r*math.sin(k*math.tau/n)) for k in range(n)])
 for a,b in zip(out,out[1:]):
  for k in range(n):
   q=(k+1)%n;face(m,[a[k],a[q],b[q],b[k]])
 face(m,out[-1])
def leaf_cluster(x,y,z,rx,ry,rz,m):
 # Irregular nested ellipsoids, with smoothly varying leaf normals.
 n=11;levels=6;rings=[]
 for j in range(1,levels):
  phi=math.pi*j/levels;ring=[]
  for k in range(n):
   t=k*math.tau/n;v=rng.uniform(.83,1.14)
   p=np.array([x+rx*v*math.sin(phi)*math.cos(t),y+ry*math.cos(phi),z+rz*v*math.sin(phi)*math.sin(t)])
   normal=np.array([(p[0]-x)/rx**2,(p[1]-y)/ry**2,(p[2]-z)/rz**2])
   ring.append((p,normal))
  rings.append(ring)
 for a,b in zip(rings,rings[1:]):
  for k in range(n):
   q=(k+1)%n
   for tri in [[a[k],b[k],b[q]],[a[k],b[q],a[q]]]:
    smooth_face(m,[v[0] for v in tri],[v[1] for v in tri])
 for k in range(n):
  q=(k+1)%n
  smooth_face(m,[(x,y+ry,z),rings[0][q][0],rings[0][k][0]],[(0,1,0),rings[0][q][1],rings[0][k][1]])
  smooth_face(m,[(x,y-ry,z),rings[-1][k][0],rings[-1][q][0]],[(0,-1,0),rings[-1][k][1],rings[-1][q][1]])
# Continuous valley terrain with a carved river and mountain rim.
xs=np.linspace(-60,60,181);zs=np.linspace(-70,43,171)
H=np.array([[elevation(x,z) for x in xs] for z in zs]);dz,dx=np.gradient(H,zs,xs)
def vert(j,k):return (xs[k],H[j,k],zs[j]),(-dx[j,k],1,-dz[j,k])
for j in range(len(zs)-1):
 for k in range(len(xs)-1):
  for ids in [[(j,k),(j+1,k),(j+1,k+1)],[(j,k),(j+1,k+1),(j,k+1)]]:
   v,n=zip(*(vert(a,b) for a,b in ids));m=5 if H[j,k]>3.4 else 6
   smooth_face(m,v,n)
# River follows the valley, with shallow ripple normals.
for z in np.arange(-68,42,.65):
 x=-8+4*math.sin(z*.075)
 for k in range(8):
  a=x-3+k*.75;b=a+.75
  y=lambda xx,zz:-2.1+.035*math.sin(xx*3+zz*1.3)
  pts=[(a,y(a,z),z),(a,y(a,z+.65),z+.65),(b,y(b,z+.65),z+.65),(b,y(b,z),z)]
  face(8,pts)
# City platforms and elevated pedestrian connections.
for x in [-.5,7,15]:
 for z in [-22,-13,-4]:
  box(x,-.12,z,6,.7,7,1,.12)
  box(x,.28,z,5.7,.14,6.7,9,.06)
def building(x,z,h,r,twist):
 # Tapered, twisting radial structure with facade panels and structural ribs.
 levels=12;count=20
 rings=[]
 for j in range(levels+1):
  u=j/levels;rr=r*(.64+.36*(1-u)**2+.13*math.sin(u*math.pi))
  rings.append([(x+rr*math.cos(k*math.tau/count+twist*u),.4+h*u,z+rr*math.sin(k*math.tau/count+twist*u)) for k in range(count)])
 for j,(a,b) in enumerate(zip(rings,rings[1:])):
  for k in range(count):
   q=(k+1)%count;face(3 if (k+j)%4 else 2,[a[k],a[q],b[q],b[k]])
 for k in range(count):
  tube([ring[k] for ring in rings],.052,4,6)
  if k%2==0:
   tube([rings[j][(k+j//2)%count] for j in range(levels+1)],.029,0,5)
 for j in range(1,levels,2):
  tube(rings[j]+[rings[j][0]],.065,1,6)
 top=.4+h
 radial(x,top,z,[(0,r*.73),(.18,r*.83),(.38,r*.81),(.60,r*.56)],1,24)
 # Flared roof gardens and overhanging canopy.
 radial(x,top+.55,z,[(0,r*.58),(.25,r*.9),(.44,r*.94),(.6,r*.55)],7,24)
 radial(x,top+.9,z,[(0,r*.25),(.7,r*.2),(1.3,.04)],0,16)
for x,z,h,r,t in [(-.5,-22,13,2.35,.35),(7,-22,9,2.1,-.3),(15,-22,11,2.1,.45),(-.5,-13,7,2.2,-.35),(7,-13,15,2.4,.4),(15,-13,8,2.2,-.3),(-.5,-4,5,2.0,.2),(7,-4,8,2.1,.35),(15,-4,5.7,2.0,-.4)]:
 building(x,z,h,r,t)
# Bridges connect the raised precincts without crossing the river.
for z,y in [(-22,6),(-13,4.5),(-4,3.2)]:
 for x in [3.25,11]:
  box(x,y,z,3.4,.22,1.05,0,.04)
  for dz in [-.5,.5]:
   tube([(x-1.7,y+.65,z+dz),(x+1.7,y+.65,z+dz)],.035,4,6)
   for xx in np.linspace(x-1.6,x+1.6,7):tube([(xx,y,z+dz),(xx,y+.65,z+dz)],.024,0,5)
# Curved walking path and small shade structures.
for z in np.arange(-28,15,.65):
 x=19+1.3*math.sin(z*.17)
 box(x,-.32,z,1.2,.13,.62,9,.03)
for k in range(360):
 x=rng.uniform(-34,32);z=rng.uniform(-42,27)
 if -4<x<19 and -27<z<0:continue
 y=elevation(x,z)
 if y<-1.2:continue
 h=rng.uniform(1,3.4);lean=rng.uniform(-.3,.3)
 tube([(x,y-.1,z),(x+lean,y+h*.68,z)],.07,0,6)
 for j in range(3):
  t=j*math.tau/3
  leaf_cluster(x+math.cos(t)*h*.18,y+h*(.7+j*.06),z+math.sin(t)*h*.18,h*.32,h*.16,h*.29,7 if j%2 else 6)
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
 group={0:4,1:0,2:4,3:3,4:4,5:1,6:2,7:2,8:3,9:0}.get(i)
 mat={'name':name,'pbrMetallicRoughness':pb,'doubleSided':True}
 if group is not None:
  pb['baseColorTexture']={'index':group*2}
  mat['normalTexture']={'index':group*2+1,'scale':.7}
 mats.append(mat)
j={'asset':{'version':'2.0','generator':'Loreverse original Wakanda study'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Wakanda valley study'}],'meshes':[{'primitives':prim}],'materials':mats,'images':[{'bufferView':v,'mimeType':'image/png'} for v in views_img],'textures':[{'source':k} for k in range(len(views_img))],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':acc}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
(out/'wakanda-valley.glb').write_bytes(glb)
allp=np.array([v for p in parts for v in p['p']])
meta={'id':'wakanda_valley_v2','file':'assets/preproduction/wakanda/wakanda-valley.glb','sha256':hashlib.sha256(glb).hexdigest(),'bounds':[allp.min(axis=0).tolist(),allp.max(axis=0).tolist()],'up_axis':'Y','approach_axis':'+Z','units':'study metres, non-canonical','status':'ORIGINAL_ENVIRONMENT_STUDY_REVIEW_REQUIRED','provenance':'Original procedural geometry and textures; underlying franchise rights unresolved','locators':{'valley_entry':[18,1,12],'city_center':[7,4,-13]},'limitations':['No collision mesh','Visual approval pending'],'source':'previs/build_wakanda.py'}
(out/'manifest.json').write_text(json.dumps(meta,indent=2))
print('Wrote',len(glb),'bytes')
