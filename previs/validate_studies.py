"""Validate the exported GLB buffers and embedded image decoding for new studies."""
from pathlib import Path
import json,struct,hashlib,io
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction';rows=[]
for mp in sorted((R/'assets/preproduction').glob('*/manifest.json')):
 a=json.loads(mp.read_text());raw=(R/a['file']).read_bytes()
 magic,v,total=struct.unpack_from('<4sII',raw);assert (magic,v,total)==(b'glTF',2,len(raw))
 assert hashlib.sha256(raw).hexdigest()==a['sha256']
 n,tag=struct.unpack_from('<I4s',raw,12);assert tag==b'JSON'
 j=json.loads(raw[20:20+n]);sz,tag=struct.unpack_from('<I4s',raw,20+n);assert tag==b'BIN\0'
 buf=raw[28+n:28+n+sz];assert len(buf)==sz
 for view in j['bufferViews']:
  assert view.get('byteOffset',0)+view['byteLength']<=len(buf)
 def arr(i):
  ac=j['accessors'][i];bv=j['bufferViews'][ac['bufferView']]
  typ={5126:'<f4',5125:'<u4',5123:'<u2'}[ac['componentType']]
  dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[ac['type']]
  return np.frombuffer(buf,dtype=typ,count=ac['count']*dim,offset=bv.get('byteOffset',0)+ac.get('byteOffset',0)).reshape(-1,dim)
 tris=0
 for mesh in j['meshes']:
  for p in mesh['primitives']:
   pos=arr(p['attributes']['POSITION']);norm=arr(p['attributes']['NORMAL']);ind=arr(p['indices']).ravel()
   assert np.isfinite(pos).all() and np.isfinite(norm).all() and len(pos)==len(norm)
   assert len(ind)%3==0 and ind.max()<len(pos)
   assert np.all(np.linalg.norm(norm,axis=1)>.5)
   tris+=len(ind)//3
 for image in j.get('images',[]):
  v=j['bufferViews'][image['bufferView']];off=v.get('byteOffset',0)
  with Image.open(io.BytesIO(buf[off:off+v['byteLength']])) as im:im.load()
 rows.append({'id':a['id'],'sha256':a['sha256'],'triangles':tris,'embeddedImages':len(j.get('images',[])),'status':'BUFFER_AND_IMAGE_PASS','visualApproval':'PENDING'})
(O/'qa/STUDY_GLBS.json').write_text(json.dumps(rows,indent=2));print('Validated',len(rows),'study GLBs')
