"""Audit the actual inherited GLB buffers and source links. No visual approvals."""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMP = {5120:('b',1),5121:('B',1),5122:('h',2),5123:('H',2),
        5125:('I',4),5126:('f',4)}
WIDTH = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT2':4,'MAT3':9,'MAT4':16}

def parse_glb(raw):
    if len(raw)<20 or struct.unpack_from('<4sII',raw)!=(b'glTF',2,len(raw)):
        raise ValueError('Invalid GLB header')
    chunks=[]
    offset=12
    while offset<len(raw):
        if offset+8>len(raw): raise ValueError('Truncated chunk header')
        size,kind=struct.unpack_from('<II',raw,offset)
        offset+=8
        if size%4 or offset+size>len(raw): raise ValueError('Invalid chunk length')
        chunks.append((kind,memoryview(raw)[offset:offset+size]))
        offset+=size
    if not chunks or chunks[0][0]!=0x4e4f534a: raise ValueError('Missing JSON chunk')
    bins=[data for kind,data in chunks if kind==0x004e4942]
    if len(bins)!=1: raise ValueError('Expected one binary chunk')
    doc=json.loads(bytes(chunks[0][1]))
    if doc.get('asset',{}).get('version')!='2.0': raise ValueError('Unsupported glTF')
    return doc,bins[0]

def accessor(doc, binary, index):
    a=doc['accessors'][index]
    if a.get('sparse'): raise ValueError('Sparse accessor requires separate validation')
    v=doc['bufferViews'][a['bufferView']]
    if v.get('buffer',0)!=0: raise ValueError('External buffer')
    fmt,size=COMP[a['componentType']]
    width=WIDTH[a['type']]
    stride=v.get('byteStride',size*width)
    start=v.get('byteOffset',0)+a.get('byteOffset',0)
    count=a['count']
    end=start+(count-1)*stride+size*width if count else start
    view_end=v.get('byteOffset',0)+v['byteLength']
    if (count<0 or stride<size*width or start<v.get('byteOffset',0)
        or end>view_end or view_end>len(binary)):
        raise ValueError('Accessor outside buffer view')
    unpack=struct.Struct('<'+fmt*width).unpack_from
    return a, count, lambda i:unpack(binary,start+i*stride)

def inspect_glb(raw):
    doc, binary=parse_glb(raw)
    buffers=doc.get('buffers',[])
    if len(buffers)!=1 or buffers[0].get('uri') or buffers[0]['byteLength']>len(binary):
        raise ValueError('Expected one embedded buffer')
    triangles=vertices=primitives=0
    low=[math.inf]*3; high=[-math.inf]*3
    warnings=[]
    for mesh in doc.get('meshes',[]):
        for p in mesh['primitives']:
            primitives+=1
            pos,count,get=accessor(doc,binary,p['attributes']['POSITION'])
            if pos['type']!='VEC3' or pos['componentType']!=5126 or count==0:
                raise ValueError('Invalid position accessor')
            vertices+=count
            for i in range(count):
                xyz=get(i)
                if not all(math.isfinite(v) for v in xyz):raise ValueError('Nonfinite vertex')
                for k,v in enumerate(xyz):
                    low[k]=min(low[k],v);high[k]=max(high[k],v)
            if 'indices' in p:
                ind,n,get_index=accessor(doc,binary,p['indices'])
                if ind['type']!='SCALAR' or ind['componentType'] not in (5121,5123,5125):
                    raise ValueError('Invalid index accessor')
                for i in range(n):
                    if get_index(i)[0]>=count:raise ValueError('Index outside vertex buffer')
            else:n=count
            if p.get('mode',4)==4:
                if n%3:raise ValueError('Incomplete triangle')
                triangles+=n//3
            else:warnings.append('Non-triangle primitive')
            if 'material' in p and p['material']>=len(doc.get('materials',[])):
                raise ValueError('Invalid material reference')
    if not primitives or not triangles:raise ValueError('No triangle geometry')
    for image in doc.get('images',[]):
        if 'bufferView' in image:
            v=doc['bufferViews'][image['bufferView']]
            if v.get('buffer',0)!=0 or v.get('byteOffset',0)+v['byteLength']>len(binary):
                raise ValueError('Image outside embedded buffer')
        elif not image.get('uri','').startswith('data:'):
            warnings.append('External image reference')
    for n in doc.get('nodes',[]):
        if 'mesh' in n and n['mesh']>=len(doc.get('meshes',[])):
            raise ValueError('Invalid node mesh')
        for child in n.get('children',[]):
            if child>=len(doc.get('nodes',[])):raise ValueError('Invalid child node')
        for key in ('matrix','translation','rotation','scale'):
            if key in n and not all(math.isfinite(x) for x in n[key]):
                raise ValueError('Nonfinite transform')
    return {'meshes':len(doc.get('meshes',[])),'primitives':primitives,
            'verticesAcrossPrimitives':vertices,'triangles':triangles,
            'materials':len(doc.get('materials',[])),'images':len(doc.get('images',[])),
            'animations':len(doc.get('animations',[])),
            'positionBoundsLocal':[low,high],'warnings':sorted(set(warnings))}

def audit():
    manifest=json.loads((ROOT/'data/R7_asset_manifest.json').read_text())['assets']
    contracts=json.loads((ROOT/'data/R15_scene_contracts.json').read_text())
    links={a['id']:[] for a in manifest}
    unknown=[]
    for event,row in contracts.items():
        source=row['source']
        for aid in set(source.get('manifest_asset_associations',[])):
            if aid in links:links[aid].append(event)
            else:unknown.append({'event':event,'asset':aid})
    rows=[]
    for a in manifest:
        row={'id':a['id'],'file':a['file'],'sourceEvents':sorted(links[a['id']]),
             'visualReview':'PENDING','sourceFidelity':'UNVERIFIED','rights':'UNRESOLVED'}
        try:
            p=(ROOT/a['file']).resolve()
            if not p.is_relative_to(ROOT):raise ValueError('Unsafe asset path')
            raw=p.read_bytes()
            digest=hashlib.sha256(raw).hexdigest()
            row['sha256']=digest
            if digest!=a['sha256']:raise ValueError('Source hash mismatch')
            row.update(inspect_glb(raw))
            row['integrity']='PASS'
        except (OSError,ValueError,KeyError,IndexError,struct.error) as exc:
            row.update(integrity='FAIL',error=str(exc))
        rows.append(row)
        if len(rows)%10==0:print('Audited',len(rows),'assets',flush=True)
    return {'scope':'Embedded GLB buffer integrity and declared source links only',
            'assetCount':len(rows),'passCount':sum(r['integrity']=='PASS' for r in rows),
            'unknownLinks':unknown,'assets':rows,
            'limitations':['Bounds are mesh-local, not transformed world bounds.',
                'Visual quality, scene fidelity, rights and approval require independent review.']}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    report=audit()
    path=ROOT/'spatial/ASSET_AUDIT.json'
    content=json.dumps(report,indent=2,ensure_ascii=False)+'\n'
    if args.check:
        if not path.exists() or path.read_text()!=content:raise SystemExit('Stale asset audit')
    else:path.write_text(content)
    print('Integrity',report['passCount'],'/',report['assetCount'],
          'unknown links',len(report['unknownLinks']),flush=True)
    if report['passCount']!=report['assetCount'] or report['unknownLinks']:raise SystemExit(1)

if __name__=='__main__':main()
